"""配置加载：schema 是数据（list[dict]），由 schema.py 在运行时解释。"""
import json
from dataclasses import dataclass


@dataclass
class Config:
    schema: list
    max_tags: int
    channels: frozenset
    w_rev: int
    w_ord: int
    w_sku: int
    raw: str  # 原始 JSON 文本，变体 B 原样交给 Rust 解析


def load_config(path: str) -> Config:
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    d = json.loads(raw)
    w = d["weights"]
    return Config(d["schema"], d["max_tags"], frozenset(d["channels"]),
                  w["revenue"], w["orders"], w["skus"], raw)
