//! 阶段 1：读文件 + 解析 + 校验 + 去重。
use crate::config::Config;
use crate::error::{read_file, Result};
use crate::validate::validate;
use serde_json::Value;
use std::collections::{BTreeMap, HashSet};

#[derive(Debug, Clone)]
pub struct Order {
    pub customer: String,
    pub sku: String,
    pub qty: i64,
    pub price_cents: i64,
    pub month: String,
    pub country: String,
    pub channel: String,
}

#[derive(Debug, Default)]
pub struct Loaded {
    pub orders: Vec<Order>,
    pub errors: BTreeMap<String, u64>,
    pub lines: u64,
    pub tags_total: u64,
}

fn bump(errors: &mut BTreeMap<String, u64>, why: &str) {
    if let Some(c) = errors.get_mut(why) {
        *c += 1;
    } else {
        errors.insert(why.to_string(), 1);
    }
}

pub fn load_text(text: &str, cfg: &Config) -> Loaded {
    let mut out = Loaded::default();
    let mut seen: HashSet<String> = HashSet::new();
    for line in text.split('\n') {
        if line
            .trim_matches(|c| c == ' ' || c == '\t' || c == '\r')
            .is_empty()
        {
            continue;
        }
        out.lines += 1;
        let Ok(value) = serde_json::from_str::<Value>(line) else {
            bump(&mut out.errors, "parse_error");
            continue;
        };
        let Value::Object(obj) = value else {
            bump(&mut out.errors, "not_object");
            continue;
        };
        if let Some(why) = validate(&obj, cfg) {
            bump(&mut out.errors, &why);
            continue;
        }
        // validate 已保证这些字段存在且类型正确，用 as_* + unwrap_or 避免 panic 路径
        let s = |k: &str| obj.get(k).and_then(Value::as_str).unwrap_or("").to_string();
        let id = s("id");
        if seen.contains(&id) {
            bump(&mut out.errors, "duplicate_id");
            continue;
        }
        seen.insert(id);
        let channel = obj
            .get("meta")
            .and_then(|m| m.get("channel"))
            .and_then(Value::as_str)
            .unwrap_or("unknown")
            .to_string();
        out.tags_total += obj
            .get("tags")
            .and_then(Value::as_array)
            .map_or(0, |a| a.len() as u64);
        out.orders.push(Order {
            customer: s("customer"),
            sku: s("sku"),
            qty: obj.get("qty").and_then(Value::as_i64).unwrap_or(0),
            price_cents: obj.get("price_cents").and_then(Value::as_i64).unwrap_or(0),
            month: s("ts")[..7].to_string(),
            country: s("country"),
            channel,
        });
    }
    out
}

pub fn load_file(path: &str, cfg: &Config) -> Result<Loaded> {
    Ok(load_text(&read_file(path)?, cfg))
}
