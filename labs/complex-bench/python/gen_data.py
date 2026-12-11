"""确定性合成数据生成器（固定种子）。

用法：python gen_data.py <订单条数> <输出目录>
产出 orders.jsonl、customers.json。约 4% 非法记录、1% 重复 id、1% 未知客户。
"""
import json
import os
import random
import sys

COUNTRIES = ["CN", "US", "DE", "JP", "BR", "IN", "GB", "FR"]
CHANNELS = ["web", "app", "store", "partner"]
TAGS = ["gift", "promo", "new", "vip", "bulk", "return", "express", "b2b"]
SEGMENTS = ["consumer", "smb", "enterprise"]
REGIONS = ["east", "west", "north", "south"]
MONTHS = [f"{y}-{m:02d}" for y in (2025, 2026) for m in range(1, 13)][:18]


def gen(n: int, outdir: str, seed: int = 20261211) -> None:
    rng = random.Random(seed)
    os.makedirs(outdir, exist_ok=True)
    n_cust = max(200, n // 20)
    customers = []
    for i in range(n_cust):
        if i % 7 == 0:
            name = f"客户{i:05d}"
        elif i % 11 == 0:
            name = f'Acme "{i}" Ltd'
        else:
            name = f"Cust-{i:05d}"
        customers.append({"id": f"c{i:05d}", "name": name,
                          "segment": SEGMENTS[i % 3], "region": REGIONS[i % 4]})
    with open(os.path.join(outdir, "customers.json"), "w", encoding="utf-8") as f:
        json.dump(customers, f, ensure_ascii=False)
    earlier = []
    with open(os.path.join(outdir, "orders.jsonl"), "w", encoding="utf-8") as f:
        for i in range(n):
            oid = f"o-{i + 1:06d}"
            cidx = int(n_cust * rng.random() ** 2)  # 偏斜：少数客户贡献多数订单
            month = rng.choice(MONTHS)
            rec = {
                "id": oid,
                "customer": f"c{cidx:05d}",
                "sku": f"SKU-{rng.randrange(5000):04d}",
                "qty": rng.randint(1, 20),
                "price_cents": rng.randint(100, 50000),
                "ts": f"{month}-{rng.randint(1, 28):02d}T{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}Z",
                "country": rng.choice(COUNTRIES),
                "tags": rng.sample(TAGS, rng.randint(0, 3)),
                "meta": {"channel": rng.choice(CHANNELS), "session": f"s{rng.randrange(10**6)}"},
            }
            r = rng.random()
            if r < 0.01 and earlier:
                rec["id"] = rng.choice(earlier)  # 重复 id
            elif r < 0.02:
                rec["customer"] = f"c{n_cust + rng.randrange(50):05d}"  # 未知客户
            elif r < 0.06:
                kind = rng.randrange(8)
                if kind == 0:
                    del rec["qty"]
                elif kind == 1:
                    rec["qty"] = "3"
                elif kind == 2:
                    rec["qty"] = 0
                elif kind == 3:
                    rec["country"] = "ZZ"
                elif kind == 4:
                    rec["ts"] = "2026-13-01T00:00:00Z"
                elif kind == 5:
                    rec["id"] = "x-1"
                elif kind == 6:
                    rec["meta"]["channel"] = "fax"
                else:
                    rec["tags"] = TAGS * 2
            if len(earlier) < 1000 and rng.random() < 0.01:
                earlier.append(oid)
            line = json.dumps(rec, separators=(",", ":"))
            if r > 0.9995:
                line = line[:-3]  # 截断 -> parse_error
            f.write(line + "\n")


if __name__ == "__main__":
    gen(int(sys.argv[1]), sys.argv[2])
