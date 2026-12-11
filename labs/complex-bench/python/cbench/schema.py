"""按配置动态校验一条记录。返回 None 表示通过，否则返回原因字符串。

原因格式：missing:<字段> / type:<字段> / format:<字段> / range:<字段> / enum:<字段>。
注意与 Rust 版逐条对齐的几个陷阱：bool 是 int 的子类、str.isdigit 接受全角/上标数字、
超出 i64 的大整数。
"""

I64_MIN, I64_MAX = -(2**63), 2**63 - 1
DIGITS = "0123456789"


def _prefixed(v, r):
    if type(v) is not str:
        return "type"
    p = r["prefix"]
    if not v.startswith(p):
        return "format"
    d = v[len(p):]
    if not (d.isascii() and d.isdigit() and len(d) >= r["min_digits"]):
        return "format"
    return None


def _int(v, r):
    if type(v) is not int or not (I64_MIN <= v <= I64_MAX):  # 排除 bool
        return "type"
    if v < r["min"] or v > r["max"]:
        return "range"
    return None


_TS_SEP = {4: "-", 7: "-", 10: "T", 13: ":", 16: ":", 19: "Z"}


def _timestamp(v, r):
    if type(v) is not str:
        return "type"
    if len(v) != 20:
        return "format"
    for i, ch in enumerate(v):
        want = _TS_SEP.get(i)
        if want is not None:
            if ch != want:
                return "format"
        elif ch not in DIGITS:
            return "format"
    mo, d, h, mi, s = int(v[5:7]), int(v[8:10]), int(v[11:13]), int(v[14:16]), int(v[17:19])
    if not (1 <= mo <= 12 and 1 <= d <= 31 and h < 24 and mi < 60 and s < 60):
        return "format"
    return None


def _enum(v, r):
    if type(v) is not str:
        return "type"
    return None if v in r["_set"] else "enum"


CHECKERS = {"prefixed": _prefixed, "int": _int, "timestamp": _timestamp, "enum": _enum}


def prepare(schema):
    """预处理 schema：enum 的值列表转 set，避免每条记录重建。"""
    out = []
    for r in schema:
        r = dict(r)
        if r["type"] == "enum":
            r["_set"] = frozenset(r["values"])
        out.append((r["field"], CHECKERS[r["type"]], r))
    return out


def validate(obj, rules, cfg):
    for field, fn, r in rules:
        if field not in obj:
            return f"missing:{field}"
        why = fn(obj[field], r)
        if why:
            return f"{why}:{field}"
    tags = obj.get("tags")
    if "tags" in obj:
        if type(tags) is not list or any(type(t) is not str for t in tags):
            return "type:tags"
        if len(tags) > cfg.max_tags:
            return "range:tags"
    if "meta" in obj:
        meta = obj["meta"]
        if type(meta) is not dict:
            return "type:meta"
        ch = meta.get("channel")
        if "channel" in meta:
            if type(ch) is not str:
                return "type:meta.channel"
            if ch not in cfg.channels:
                return "enum:meta.channel"
    return None
