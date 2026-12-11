//! 阶段 3 排名 + 阶段 4 序列化。serde_json::Map 默认是 BTreeMap，键天然有序，
//! 因此输出与 Python 的 json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False) 逐字节一致。
use crate::aggregate::{Agg, CustomerRow};
use crate::config::Config;
use crate::load::Loaded;
use serde_json::{json, Map, Value};
use std::collections::BTreeMap;

pub fn rank<'a>(customers: &'a [CustomerRow], cfg: &Config) -> Vec<(i64, &'a CustomerRow)> {
    let mut v: Vec<(i64, &CustomerRow)> = customers
        .iter()
        .map(|c| {
            (
                c.revenue * cfg.w_rev + c.orders * cfg.w_ord + c.distinct_skus * cfg.w_sku,
                c,
            )
        })
        .collect();
    v.sort_unstable_by(|a, b| b.0.cmp(&a.0).then_with(|| a.1.id.cmp(&b.1.id)));
    v
}

fn map_value(m: &BTreeMap<String, i64>) -> Value {
    Value::Object(
        m.iter()
            .map(|(k, v)| (k.clone(), json!(v)))
            .collect::<Map<_, _>>(),
    )
}

pub fn build_report(loaded: &Loaded, agg: &Agg, ranked: &[(i64, &CustomerRow)]) -> Value {
    let rejected: u64 = loaded.errors.values().sum();
    let mut errors = loaded.errors.clone();
    if agg.unknown > 0 {
        errors.insert("unknown_customer".into(), agg.unknown);
    }
    let ranking: Vec<Value> = ranked
        .iter()
        .enumerate()
        .map(|(i, (score, c))| {
            json!({
                "rank": i + 1, "customer": c.id, "name": c.name, "segment": c.segment,
                "region": c.region, "orders": c.orders, "revenue_cents": c.revenue,
                "distinct_skus": c.distinct_skus, "best_month": c.best_month, "score": score,
            })
        })
        .collect();
    json!({
        "summary": {
            "lines": loaded.lines,
            "accepted": loaded.lines - rejected,
            "joined": agg.joined,
            "total_revenue_cents": agg.total_revenue,
            "tags_total": loaded.tags_total,
            "customers_active": agg.customers.len(),
        },
        "errors": errors,
        "by_country": map_value(&agg.by_country),
        "by_channel": map_value(&agg.by_channel),
        "by_segment": map_value(&agg.by_segment),
        "by_month": map_value(&agg.by_month),
        "ranking": ranking,
    })
}
