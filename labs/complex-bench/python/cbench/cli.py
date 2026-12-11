"""命令行：python -m cbench.cli <a|b> --orders X --customers Y --config Z --out W"""
import argparse
import json

from .pipeline import run


def main():
    p = argparse.ArgumentParser()
    p.add_argument("variant", choices=["a", "b"])
    p.add_argument("--orders", required=True)
    p.add_argument("--customers", required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    t = run(a.orders, a.customers, a.config, a.out, "py" if a.variant == "a" else "ext")
    print(json.dumps(t))


if __name__ == "__main__":
    main()
