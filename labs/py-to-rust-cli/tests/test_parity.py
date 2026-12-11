#!/usr/bin/env python3
"""金标准（golden file）一致性测试。

对 cases.json 里的每个用例，分别运行 Python 版和 Rust 版，要求
stdout、stderr、退出码都与 tests/golden/<name>.{stdout,stderr} 逐字节相同。

用法（在 labs/py-to-rust-cli 目录下）：
    python tests/test_parity.py            # 运行测试
    python tests/test_parity.py --update   # 用 Python 版重新生成 golden（只在有意改行为时用）
Rust 二进制位置：环境变量 LOGSTAT_BIN，否则 $CARGO_TARGET_DIR 或 rust/target 下的 release/debug。
找不到二进制时 Rust 部分会被跳过并明确提示（不会静默通过）。
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
TESTS = LAB / "tests"
GOLDEN = TESTS / "golden"
PY_CLI = LAB / "python" / "logstat.py"
CASES = json.loads((TESTS / "cases.json").read_text(encoding="utf-8"))


def find_rust_bin():
    if os.environ.get("LOGSTAT_BIN"):
        return Path(os.environ["LOGSTAT_BIN"])
    target = Path(os.environ.get("CARGO_TARGET_DIR", LAB / "rust" / "target"))
    for profile in ("release", "debug"):
        p = target / profile / "logstat"
        if p.exists():
            return p
    return None


def run(cmd, args):
    # cwd 固定为 tests/，让 stderr 里的相对路径与 golden 一致
    return subprocess.run([*map(str, cmd), *args], cwd=TESTS, capture_output=True)


def update():
    GOLDEN.mkdir(exist_ok=True)
    for c in CASES:
        r = run([sys.executable, PY_CLI], c["args"])
        assert r.returncode == c["exit"], (c["name"], r.returncode, r.stderr)
        (GOLDEN / f"{c['name']}.stdout").write_bytes(r.stdout)
        (GOLDEN / f"{c['name']}.stderr").write_bytes(r.stderr)
    print(f"updated {len(CASES)} golden cases")


class Parity(unittest.TestCase):
    def check(self, cmd):
        for c in CASES:
            with self.subTest(case=c["name"]):
                r = run(cmd, c["args"])
                self.assertEqual(r.returncode, c["exit"])
                self.assertEqual(r.stdout, (GOLDEN / f"{c['name']}.stdout").read_bytes())
                self.assertEqual(r.stderr, (GOLDEN / f"{c['name']}.stderr").read_bytes())

    def test_python(self):
        self.check([sys.executable, PY_CLI])

    def test_rust(self):
        rust = find_rust_bin()
        if rust is None:
            self.skipTest("Rust binary not found: run `cargo build` in rust/ or set LOGSTAT_BIN")
        self.check([rust])


if __name__ == "__main__":
    if "--update" in sys.argv:
        update()
    else:
        unittest.main(verbosity=2)
