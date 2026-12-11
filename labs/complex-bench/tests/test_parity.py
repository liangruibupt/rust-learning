"""三个变体的一致性测试：同一输入，输出文件逐字节相同。

前置：已构建变体 C 与变体 B（见 README），默认路径 .cargo-target/；
也可用环境变量 CB_RS_BIN（cbench_rs 可执行文件）与 CB_EXT_DIR（含 cbcore 包的目录）覆盖。
缺哪个就跳过哪个，不会静默通过。
"""
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
FIX = os.path.join(HERE, "fixtures")
CONFIG = os.path.join(LAB, "config.json")
RS_BIN = os.environ.get("CB_RS_BIN", os.path.join(LAB, ".cargo-target", "release", "cbench_rs"))
EXT_DIR = os.environ.get("CB_EXT_DIR", os.path.join(LAB, ".cargo-target", "ext"))
sys.path.insert(0, os.path.join(LAB, "python"))

from cbench.pipeline import run  # noqa: E402


def run_a(orders, customers, out):
    run(orders, customers, CONFIG, out, "py")


def run_b(orders, customers, out):
    if not os.path.isdir(os.path.join(EXT_DIR, "cbcore")):
        pytest.skip("变体 B 扩展未构建")
    sys.path.insert(0, EXT_DIR)
    run(orders, customers, CONFIG, out, "ext")


def run_c(orders, customers, out):
    if not os.path.exists(RS_BIN):
        pytest.skip("变体 C 二进制未构建")
    subprocess.run([RS_BIN, "--orders", orders, "--customers", customers, "--config", CONFIG, "--out", out],
                   check=True, capture_output=True)


RUNNERS = {"a": run_a, "b": run_b, "c": run_c}


def read(p):
    with open(p, "rb") as f:
        return f.read()


@pytest.mark.parametrize("variant", ["a", "b", "c"])
def test_edge_fixture_matches_golden(variant, tmp_path):
    out = str(tmp_path / "out.json")
    RUNNERS[variant](os.path.join(FIX, "edge.jsonl"), os.path.join(FIX, "customers_edge.json"), out)
    assert read(out) == read(os.path.join(FIX, "expected_edge.json"))


def test_golden_content_is_what_we_reviewed():
    """人工核对过的关键数字，防止有人重新生成 golden 时悄悄改了语义。"""
    g = json.loads(read(os.path.join(FIX, "expected_edge.json")))
    e = g["errors"]
    assert e["type:qty"] == 4 and e["format:id"] == 3 and e["format:ts"] == 2
    assert e["duplicate_id"] == 1 and e["unknown_customer"] == 1
    assert e["parse_error"] == 2 and e["not_object"] == 2
    assert g["summary"]["lines"] == 34 and g["summary"]["accepted"] == 10
    assert [r["customer"] for r in g["ranking"]] == ["c2", "c1", "c3", "c4"]  # c3/c4 同分按 id


@pytest.mark.parametrize("n", [3000])
def test_generated_data_parity(n, tmp_path):
    sys.path.insert(0, os.path.join(LAB, "python"))
    from gen_data import gen
    d = str(tmp_path / "d")
    gen(n, d)
    o, c = os.path.join(d, "orders.jsonl"), os.path.join(d, "customers.json")
    outs = {}
    for v in "abc":
        outs[v] = str(tmp_path / f"{v}.json")
        RUNNERS[v](o, c, outs[v])
    assert read(outs["a"]) == read(outs["b"]) == read(outs["c"])
    rep = json.loads(read(outs["a"]))
    assert rep["summary"]["lines"] == n
    assert rep["errors"]["duplicate_id"] > 0 and rep["errors"]["unknown_customer"] > 0
