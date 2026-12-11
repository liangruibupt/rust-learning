"""阶段 2：与客户表 join，并按客户/国家/渠道/细分/月份聚合（整数分，避免浮点）。

返回统一结构 Agg（变体 B 的 Rust 扩展返回同形状的对象）：
  customers: list[(id, name, segment, region, orders, revenue, distinct_skus, best_month)]
  by_country / by_channel / by_segment / by_month: dict[str, int]
  unknown: 客户表里查不到的订单数；joined: join 成功数；total_revenue: 总营收（分）
"""
import json
from dataclasses import dataclass, field


@dataclass
class Agg:
    customers: list = field(default_factory=list)
    by_country: dict = field(default_factory=dict)
    by_channel: dict = field(default_factory=dict)
    by_segment: dict = field(default_factory=dict)
    by_month: dict = field(default_factory=dict)
    unknown: int = 0
    joined: int = 0
    total_revenue: int = 0


def load_customers(path):
    with open(path, encoding="utf-8") as f:
        return {c["id"]: (c["name"], c["segment"], c["region"]) for c in json.load(f)}


def join_aggregate(orders, customers_path):
    cmap = load_customers(customers_path)
    acc = {}  # customer id -> [orders, revenue, set(sku), {month: revenue}]
    agg = Agg()
    bc, bch, bs, bm = agg.by_country, agg.by_channel, agg.by_segment, agg.by_month
    for o in orders:
        c = cmap.get(o.customer)
        if c is None:
            agg.unknown += 1
            continue
        rev = o.qty * o.price_cents
        a = acc.get(o.customer)
        if a is None:
            a = acc[o.customer] = [0, 0, set(), {}]
        a[0] += 1
        a[1] += rev
        a[2].add(o.sku)
        a[3][o.month] = a[3].get(o.month, 0) + rev
        bc[o.country] = bc.get(o.country, 0) + rev
        bch[o.channel] = bch.get(o.channel, 0) + rev
        bs[c[1]] = bs.get(c[1], 0) + rev
        bm[o.month] = bm.get(o.month, 0) + rev
        agg.joined += 1
        agg.total_revenue += rev
    for cid, (n, rev, skus, months) in acc.items():
        best = min(months.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        name, seg, region = cmap[cid]
        agg.customers.append((cid, name, seg, region, n, rev, len(skus), best))
    return agg
