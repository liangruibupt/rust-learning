"""基准工作进程：python -m cbench.worker <a|b> <data_dir> <out_file> <warmup> <repeats>

每次执行在独立进程里，stdout 输出一行 JSON：每次重复的阶段耗时（秒）。
峰值内存由父进程（bench/run_bench.py）用 os.wait4 取得，对三种变体口径一致。
"""
import json
import os
import sys

from .pipeline import run


def main():
    variant, data, out, warmup, repeats = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    here = os.path.dirname(os.path.abspath(__file__))
    cfg = os.path.join(here, "..", "..", "config.json")
    backend = "py" if variant == "a" else "ext"
    args = (os.path.join(data, "orders.jsonl"), os.path.join(data, "customers.json"), cfg, out, backend)
    for _ in range(warmup):
        run(*args)
    print(json.dumps([run(*args) for _ in range(repeats)]))


if __name__ == "__main__":
    main()
