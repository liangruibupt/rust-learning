"""编排：四个阶段 load / join_aggregate / rank / serialize，逐段计时。

backend="py"  -> 变体 A，全部 Python
backend="ext" -> 变体 B，load 与 join_aggregate 走 Rust 扩展 cbcore，rank/serialize 仍是 Python
"""
import time

from .config import load_config
from .rank import rank
from .report import build_report, write_report

STAGES = ("load", "join_aggregate", "rank", "serialize")


def run(orders_path, customers_path, config_path, out_path, backend="py"):
    cfg = load_config(config_path)
    t = {}
    t0 = time.perf_counter()
    if backend == "py":
        from .loader import load_orders
        from .aggregate import join_aggregate
        orders, errors, lines, tags_total = load_orders(orders_path, cfg)
        t1 = time.perf_counter()
        agg = join_aggregate(orders, customers_path)
    else:
        import cbcore
        batch = cbcore.load(orders_path, cfg.raw)  # Batch 留在 Rust 内存里，不转成 Python 对象
        errors, lines, tags_total = batch.errors, batch.lines, batch.tags_total
        t1 = time.perf_counter()
        from .aggregate import Agg
        agg = Agg(*batch.join_aggregate(customers_path))  # 一次性取回元组，避免重复跨边界拷贝
    t2 = time.perf_counter()
    ranked = rank(agg.customers, cfg)
    t3 = time.perf_counter()
    rep = build_report(lines, errors, tags_total, agg, ranked)
    write_report(out_path, rep)
    t4 = time.perf_counter()
    t["load"], t["join_aggregate"], t["rank"], t["serialize"] = t1 - t0, t2 - t1, t3 - t2, t4 - t3
    return t
