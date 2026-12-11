#!/usr/bin/env python3
"""计时脚本：比较 Python 版与 Rust 版 logstat 的启动时间、吞吐和分发体积。

测量条件（脚本运行时会打印实际值，不要手抄别人的数字）：
  - 墙钟时间（time.perf_counter），每个场景重复若干次，报告最小值与中位数
  - 每次都是新进程（subprocess），stdout 丢弃；先做 1 次预热，不计入统计
  - 数据由固定种子的线性同余生成器产生，每次运行内容相同
  - 先校验两个版本在大文件上输出逐字节一致，不一致就不计时
  - Rust 必须是 release 构建：cd rust && cargo build --release
用法：python bench/bench.py [--rows 1000000] [--runs 7] [--startup-runs 50]
"""
import argparse
import os
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
PY_CLI = LAB / "python" / "logstat.py"
SMALL = LAB / "tests" / "fixtures" / "requests.csv"
DATA = LAB / "bench" / "data"


def rust_bin():
    target = Path(os.environ.get("CARGO_TARGET_DIR", LAB / "rust" / "target"))
    p = Path(os.environ.get("LOGSTAT_BIN", target / "release" / "logstat"))
    if not p.exists():
        sys.exit(f"missing {p}: run `cargo build --release` in rust/ first")
    return p


def make_data(rows):
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / f"requests_{rows}.csv"
    if path.exists():
        return path
    endpoints = [f"/api/v1/resource{i}" for i in range(200)]
    statuses = [200] * 90 + [201] * 3 + [302] * 2 + [404] * 3 + [500, 503]
    x = 12345
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("ts,endpoint,status,latency_ms\n")
        for i in range(rows):
            x = (x * 1103515245 + 12345) % 2147483648
            f.write(f"2026-01-01T00:00:{i % 60:02d}Z,{endpoints[x % 200]},{statuses[(x >> 8) % 100]},{(x >> 16) % 2000}\n")
    return path


def timed(cmd, runs):
    subprocess.run(cmd, stdout=subprocess.DEVNULL, check=True)  # 预热
    ts = []
    for _ in range(runs):
        t = time.perf_counter()
        subprocess.run(cmd, stdout=subprocess.DEVNULL, check=True)
        ts.append(time.perf_counter() - t)
    return min(ts), statistics.median(ts)


def out(cmd):
    return subprocess.run(cmd, capture_output=True, check=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=1_000_000)
    ap.add_argument("--runs", type=int, default=7)
    ap.add_argument("--startup-runs", type=int, default=50)
    a = ap.parse_args()

    rust = rust_bin()
    py = [sys.executable, str(PY_CLI)]
    big = make_data(a.rows)
    try:
        rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        sys.exit("rustc not found in PATH; add ~/.cargo/bin to PATH (export PATH=\"$HOME/.cargo/bin:$PATH\")")
    print(f"python  : {platform.python_version()} ({sys.executable})")
    print(f"rustc   : {rustc or 'unknown'}")
    print(f"machine : {platform.system()} {platform.machine()}, {os.cpu_count()} logical CPUs")
    print(f"data    : {big.name}, {big.stat().st_size / 1e6:.1f} MB, {a.rows} rows")

    for label, extra in (("endpoint", []), ("status", ["--group-by", "status"])):
        if out(py + [str(big)] + extra) != out([str(rust), str(big)] + extra):
            sys.exit(f"MISMATCH on big file ({label}); fix parity before timing")
    print("parity  : byte-identical on the big file (both group-by modes)\n")

    print(f"{'scenario':<34}{'python min/med (s)':>22}{'rust min/med (s)':>20}{'speedup(med)':>14}")
    for label, path, runs in (
        (f"startup, 20-row file x{a.startup_runs}", SMALL, a.startup_runs),
        (f"throughput, {a.rows} rows x{a.runs}", big, a.runs),
    ):
        pmin, pmed = timed(py + [str(path)], runs)
        rmin, rmed = timed([str(rust), str(path)], runs)
        print(f"{label:<34}{pmin:>12.4f}/{pmed:<9.4f}{rmin:>10.4f}/{rmed:<9.4f}{pmed / rmed:>13.1f}x")
    print(f"\nrust release binary: {rust.stat().st_size / 1e6:.2f} MB (lto, strip), no runtime needed")
    print(f"python script      : {PY_CLI.stat().st_size / 1e3:.1f} KB, needs a Python interpreter")


if __name__ == "__main__":
    main()
