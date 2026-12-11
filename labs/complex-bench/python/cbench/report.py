"""阶段 4：序列化为紧凑、键排序、UTF-8 的 JSON 并写文件。三个变体输出须逐字节相同。"""
import json


def build_report(lines, errors, tags_total, agg, ranked):
    accepted = lines - sum(v for k, v in errors.items() if k != "unknown_customer")
    errs = dict(errors)
    if agg.unknown:
        errs["unknown_customer"] = agg.unknown
    return {
        "summary": {
            "lines": lines,
            "accepted": accepted,
            "joined": agg.joined,
            "total_revenue_cents": agg.total_revenue,
            "tags_total": tags_total,
            "customers_active": len(agg.customers),
        },
        "errors": errs,
        "by_country": agg.by_country,
        "by_channel": agg.by_channel,
        "by_segment": agg.by_segment,
        "by_month": agg.by_month,
        "ranking": [
            {"rank": i + 1, "customer": c[0], "name": c[1], "segment": c[2], "region": c[3],
             "orders": c[4], "revenue_cents": c[5], "distinct_skus": c[6], "best_month": c[7],
             "score": score}
            for i, (score, c) in enumerate(ranked)
        ],
    }


def write_report(path, report):
    s = json.dumps(report, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
        f.write("\n")
    return len(s)
