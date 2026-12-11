"""阶段 1：读文件 + 逐行解析 JSON + schema 校验 + id 去重。"""
import json
from dataclasses import dataclass

from .schema import prepare, validate


@dataclass(slots=True)
class Order:
    customer: str
    sku: str
    qty: int
    price_cents: int
    month: str
    country: str
    channel: str


def load_orders(path, cfg):
    """返回 (orders, errors, lines, tags_total)。"""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    rules = prepare(cfg.schema)
    errors = {}
    seen = set()
    orders = []
    lines = 0
    tags_total = 0
    loads = json.loads
    for line in text.split("\n"):
        if not line.strip(" \t\r"):
            continue
        lines += 1
        try:
            obj = loads(line)
        except ValueError:
            errors["parse_error"] = errors.get("parse_error", 0) + 1
            continue
        if type(obj) is not dict:
            errors["not_object"] = errors.get("not_object", 0) + 1
            continue
        why = validate(obj, rules, cfg)
        if why is None and obj["id"] in seen:
            why = "duplicate_id"
        if why is not None:
            errors[why] = errors.get(why, 0) + 1
            continue
        seen.add(obj["id"])
        meta = obj.get("meta")
        channel = meta["channel"] if meta and "channel" in meta else "unknown"
        tags_total += len(obj.get("tags", ()))
        orders.append(Order(obj["customer"], obj["sku"], obj["qty"], obj["price_cents"],
                            obj["ts"][:7], obj["country"], channel))
    return orders, errors, lines, tags_total
