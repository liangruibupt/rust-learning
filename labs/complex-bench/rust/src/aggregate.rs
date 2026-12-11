//! 阶段 2：join 客户表并聚合。聚合期间用 &str 借用 orders 里的字符串，避免克隆。
use crate::error::{read_file, PipelineError, Result};
use crate::load::Order;
use serde_json::Value;
use std::collections::{BTreeMap, HashMap, HashSet};

#[derive(Debug, Clone)]
pub struct Customer {
    pub id: String,
    pub name: String,
    pub segment: String,
    pub region: String,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CustomerRow {
    pub id: String,
    pub name: String,
    pub segment: String,
    pub region: String,
    pub orders: i64,
    pub revenue: i64,
    pub distinct_skus: i64,
    pub best_month: String,
}

#[derive(Debug, Default)]
pub struct Agg {
    pub customers: Vec<CustomerRow>,
    pub by_country: BTreeMap<String, i64>,
    pub by_channel: BTreeMap<String, i64>,
    pub by_segment: BTreeMap<String, i64>,
    pub by_month: BTreeMap<String, i64>,
    pub unknown: u64,
    pub joined: u64,
    pub total_revenue: i64,
}

pub fn load_customers(path: &str) -> Result<Vec<Customer>> {
    let text = read_file(path)?;
    let v: Value = serde_json::from_str(&text).map_err(|e| PipelineError::Json(path.into(), e))?;
    let arr = v
        .as_array()
        .ok_or_else(|| PipelineError::Config("customers must be a list".into()))?;
    let field = |c: &Value, k: &str| -> Result<String> {
        c.get(k)
            .and_then(Value::as_str)
            .map(str::to_string)
            .ok_or_else(|| PipelineError::Config(format!("customer missing `{k}`")))
    };
    arr.iter()
        .map(|c| {
            Ok(Customer {
                id: field(c, "id")?,
                name: field(c, "name")?,
                segment: field(c, "segment")?,
                region: field(c, "region")?,
            })
        })
        .collect()
}

struct Acc<'a> {
    orders: i64,
    revenue: i64,
    skus: HashSet<&'a str>,
    months: HashMap<&'a str, i64>,
}

fn add(m: &mut BTreeMap<String, i64>, k: &str, v: i64) {
    if let Some(x) = m.get_mut(k) {
        *x += v;
    } else {
        m.insert(k.to_string(), v);
    }
}

pub fn join_aggregate(orders: &[Order], customers: &[Customer]) -> Agg {
    let cmap: HashMap<&str, &Customer> = customers.iter().map(|c| (c.id.as_str(), c)).collect();
    let mut acc: HashMap<&str, Acc> = HashMap::new();
    let mut agg = Agg::default();
    for o in orders {
        let Some(c) = cmap.get(o.customer.as_str()) else {
            agg.unknown += 1;
            continue;
        };
        let rev = o.qty * o.price_cents;
        let a = acc.entry(o.customer.as_str()).or_insert_with(|| Acc {
            orders: 0,
            revenue: 0,
            skus: HashSet::new(),
            months: HashMap::new(),
        });
        a.orders += 1;
        a.revenue += rev;
        a.skus.insert(o.sku.as_str());
        *a.months.entry(o.month.as_str()).or_insert(0) += rev;
        add(&mut agg.by_country, &o.country, rev);
        add(&mut agg.by_channel, &o.channel, rev);
        add(&mut agg.by_segment, &c.segment, rev);
        add(&mut agg.by_month, &o.month, rev);
        agg.joined += 1;
        agg.total_revenue += rev;
    }
    for (cid, a) in acc {
        let best = a
            .months
            .iter()
            .min_by(|x, y| y.1.cmp(x.1).then(x.0.cmp(y.0)))
            .map(|(m, _)| (*m).to_string())
            .unwrap_or_default();
        let c = cmap[cid];
        agg.customers.push(CustomerRow {
            id: cid.to_string(),
            name: c.name.clone(),
            segment: c.segment.clone(),
            region: c.region.clone(),
            orders: a.orders,
            revenue: a.revenue,
            distinct_skus: a.skus.len() as i64,
            best_month: best,
        });
    }
    agg
}
