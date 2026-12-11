"""端到端 + 分阶段基准：变体 A（纯 Python）/ B（Python+Rust 扩展）/ C（纯 Rust）。

测量条件
- 每个 (变体, 规模) 在一个独立子进程里执行：先预热 WARMUP 次，再计时 REPEATS 次；
  计时在进程内用 perf_counter（Python）/ Instant（Rust），包含读文件、解析、校验、聚合、排名、写输出，不含进程启动与 import。
- 峰值内存 = 子进程的 ru_maxrss（父进程用 os.wait4 取得，macOS 单位为字节），覆盖预热+重复的整个进程生命周期；
  同时给出“空 Python 进程”的基线 RSS，便于扣除解释器本身。
- 吞吐 = 输入行数 / 端到端中位数耗时。
- 每个规模结束后比较三个变体的输出文件，必须逐字节相同，否则整个基准失败。
- 数据由 python/gen_data.py 以固定种子生成。结果只在本机本次有效，噪声见 README。

用法：python bench/run_bench.py [--sizes 10000,100000,500000] [--warmup 1] [--repeats 5] [--out results]
前置：变体 B 的扩展解到 $CARGO_TARGET_DIR/ext，变体 C 的二进制在 $CARGO_TARGET_DIR/release（未设置时为 .cargo-target，见 README）。
注意：默认 --out 是 results/，会覆盖已提交的结果；复测请另指目录。
"""
import argparse
import json
import os
import platform
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LAB, "python"))
from gen_data import gen  # noqa: E402

STAGES = ["load", "join_aggregate", "rank", "serialize"]
TARGET = os.environ.get("CARGO_TARGET_DIR") or os.path.join(LAB, ".cargo-target")
RS_BIN = os.path.join(TARGET, "release", "cbench_rs")
EXT_DIR = os.path.join(TARGET, "ext")
CONFIG = os.path.join(LAB, "config.json")


def spawn(cmd, env=None):
    """运行子进程，返回 (stdout, 峰值 RSS 字节)。"""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, text=True)
    out = p.stdout.read()
    err = p.stderr.read()
    _, status, ru = os.wait4(p.pid, 0)
    p.returncode = 0  # 已被 wait4 回收
    if status != 0:
        raise RuntimeError(f"{cmd} failed: status={status} {err[-500:]}")
    return out, ru.ru_maxrss


def command(variant, data, out, warmup, repeats):
    if variant == "c":
        return ([RS_BIN, "--orders", f"{data}/orders.jsonl", "--customers", f"{data}/customers.json",
                 "--config", CONFIG, "--out", out, "--warmup", str(warmup), "--repeats", str(repeats)], None)
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.join(LAB, "python")] + ([EXT_DIR] if variant == "b" else [])))
    return ([sys.executable, "-m", "cbench.worker", variant, data, out, str(warmup), str(repeats)], env)


def summarize(runs, lines, rss):
    tot = [sum(r[s] for s in STAGES) for r in runs]
    med = statistics.median(tot)
    return {
        "total_median_s": med,
        "total_min_s": min(tot),
        "total_max_s": max(tot),
        "stage_median_s": {s: statistics.median(r[s] for r in runs) for s in STAGES},
        "throughput_lines_per_s": lines / med,
        "peak_rss_mb": rss / 1e6,
        "repeats": len(runs),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="10000,100000,500000")
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--out", default=os.path.join(LAB, "results"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    datadir = os.path.join(LAB, "data")
    _, base_rss = spawn([sys.executable, "-c", "pass"])
    rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True).stdout.strip()
    cpu = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
    result = {
        "meta": {
            "date": time.strftime("%Y-%m-%d %H:%M:%S %z"),
            "machine": f"{cpu}, {platform.machine()}, {os.cpu_count()} cores",
            "os": f"{platform.system()} {platform.mac_ver()[0]}",
            "python": platform.python_version(),
            "rustc": rustc,
            "build": "cargo build --release / maturin build --release; opt-level=3, lto=true, codegen-units=1",
            "warmup": a.warmup, "repeats": a.repeats,
            "python_baseline_rss_mb": base_rss / 1e6,
            "loadavg_at_start": os.getloadavg(),  # 机器忙时数字偏慢、方差大
        },
        "sizes": [],
    }
    for n in [int(x) for x in a.sizes.split(",")]:
        d = os.path.join(datadir, f"n{n}")
        if not os.path.exists(os.path.join(d, "orders.jsonl")):
            gen(n, d)
        entry = {"n": n, "input_mb": os.path.getsize(os.path.join(d, "orders.jsonl")) / 1e6, "variants": {}}
        outs = {}
        for v in "abc":
            out = os.path.join(datadir, f"out_{v}_{n}.json")
            cmd, env = command(v, d, out, a.warmup, a.repeats)
            stdout, rss = spawn(cmd, env)
            runs = json.loads(stdout)
            with open(out, "rb") as f:
                outs[v] = f.read()
            lines = json.loads(outs["a"])["summary"]["lines"] if v != "a" else json.loads(outs[v])["summary"]["lines"]
            entry["variants"][v] = summarize(runs, lines, rss)
            entry["lines"] = lines
            entry["output_mb"] = len(outs[v]) / 1e6
            os.remove(out)
            print(f"n={n} {v}: median {entry['variants'][v]['total_median_s']:.3f}s rss {rss / 1e6:.0f}MB", flush=True)
        entry["outputs_identical"] = outs["a"] == outs["b"] == outs["c"]
        if not entry["outputs_identical"]:
            raise SystemExit(f"输出不一致：n={n}")
        result["sizes"].append(entry)
    with open(os.path.join(a.out, "results.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    print("written", os.path.join(a.out, "results.json"))


if __name__ == "__main__":
    main()
