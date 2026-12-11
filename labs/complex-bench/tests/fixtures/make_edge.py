"""生成 edge.jsonl / customers_edge.json：覆盖 Python 与 Rust 语义容易分歧的边角。运行一次后提交结果。"""
import json

base = {"id": "o-000001", "customer": "c1", "sku": "SKU-0001", "qty": 2, "price_cents": 500,
        "ts": "2026-03-04T10:00:00Z", "country": "CN", "tags": ["a"], "meta": {"channel": "web"}}


def rec(**kw):
    r = json.loads(json.dumps(base))
    for k, v in kw.items():
        if v is ...:
            del r[k]
        else:
            r[k] = v
    return json.dumps(r, separators=(",", ":"), ensure_ascii=False)


n = iter(range(2, 1000))


def oid():
    return f"o-{next(n):06d}"


lines = [
    rec(),                                              # 合法
    rec(id=oid(), qty=True),                            # bool 不是 int -> type:qty
    rec(id=oid(), qty=3.0),                             # float -> type:qty
    rec(id=oid(), qty=99999999999999999999),            # 超出 i64 -> type:qty
    rec(id=oid(), qty=None),                            # null -> type:qty
    rec(id=oid(), qty=...),                             # missing:qty
    rec(id=oid(), qty=1001),                            # range:qty
    rec(id="o-\uff10\uff10\uff10\uff10\uff10\uff11"),   # 全角数字 -> format:id
    rec(id="o-²²²²²²"),                                 # 上标数字，isdigit 为真 -> format:id
    rec(id="o-12345"),                                  # 位数不足 -> format:id
    rec(id=oid(), ts="2026-03-04T10:00:00+08:00"),      # format:ts
    rec(id=oid(), ts="２０２６-03-04T10:00:00Z"),       # 非 ASCII 数字 -> format:ts
    rec(id=oid(), ts="2026-02-31T10:00:00Z"),           # 不做日历检查，合法
    rec(id=oid(), tags="a"),                            # type:tags
    rec(id=oid(), tags=["a", 1]),                       # type:tags
    rec(id=oid(), tags=list("abcdefghi")),              # range:tags
    rec(id=oid(), meta="x"),                            # type:meta
    rec(id=oid(), meta={"channel": 5}),                 # type:meta.channel
    rec(id=oid(), meta={"channel": "fax"}),             # enum:meta.channel
    rec(id=oid(), meta=...),                            # 无 meta -> channel=unknown
    rec(id=oid(), meta={}),                             # 空 meta -> unknown
    rec(id=oid(), country="cn"),                        # enum:country（大小写敏感）
    rec(id=oid(), customer="c999"),                     # unknown_customer
    rec(id=oid(), customer="c2", sku="SKU-0002", qty=4),
    rec(id=oid(), customer="c3", qty=1, price_cents=2000, ts="2026-04-01T00:00:00Z"),
    rec(id=oid(), customer="c4", qty=1, price_cents=2000, ts="2026-05-01T00:00:00Z"),  # 与 c3 同分，按 id 排
    rec(id=oid(), customer="c4", qty=0, price_cents=2000),                              # range:qty
    "",                                                  # 空行
    "   \t ",                                            # 只有空白的行
    "[1,2]",                                             # not_object
    '"text"',                                            # not_object
    "{not json",                                         # parse_error
    rec(id=oid())[:-4],                                  # 截断 -> parse_error
    rec(id=oid(), customer="c2", sku="SKU-0003", price_cents=700) + "\r",   # CRLF 行
    rec(),                                               # duplicate_id
    '{"id":"o-000001","id":"o-000900","customer":"c1","sku":"SKU-0001","qty":1,"price_cents":100,"ts":"2026-03-04T10:00:00Z","country":"US"}',  # 重复键，后者生效
]
with open("edge.jsonl", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

customers = [
    {"id": "c1", "name": "Alice \"A\" 公司", "segment": "smb", "region": "east"},
    {"id": "c2", "name": "Bob\\n", "segment": "consumer", "region": "west"},
    {"id": "c3", "name": "Carol\u2028", "segment": "enterprise", "region": "north"},
    {"id": "c4", "name": "Dan", "segment": "smb", "region": "south"},
    {"id": "c5", "name": "NoOrders", "segment": "smb", "region": "south"},
]
with open("customers_edge.json", "w", encoding="utf-8") as f:
    json.dump(customers, f, ensure_ascii=False)
