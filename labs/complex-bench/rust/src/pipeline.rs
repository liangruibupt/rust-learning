//! 编排四个阶段并计时，变体 C 的入口。
use crate::aggregate::{join_aggregate, load_customers};
use crate::config::Config;
use crate::error::{read_file, PipelineError, Result};
use crate::load::load_file;
use crate::report::{build_report, rank};
use std::time::Instant;

pub const STAGES: [&str; 4] = ["load", "join_aggregate", "rank", "serialize"];

/// 返回四个阶段的耗时（秒）。
pub fn run(orders: &str, customers: &str, config: &str, out: &str) -> Result<[f64; 4]> {
    let cfg = Config::from_json(&read_file(config)?)?;
    let t0 = Instant::now();
    let loaded = load_file(orders, &cfg)?;
    let t1 = Instant::now();
    let agg = join_aggregate(&loaded.orders, &load_customers(customers)?);
    let t2 = Instant::now();
    let ranked = rank(&agg.customers, &cfg);
    let t3 = Instant::now();
    let report = build_report(&loaded, &agg, &ranked);
    let mut s = serde_json::to_string(&report).map_err(|e| PipelineError::Json(out.into(), e))?;
    s.push('\n');
    std::fs::write(out, s).map_err(|e| PipelineError::Io(out.into(), e))?;
    let t4 = Instant::now();
    let d = |a: Instant, b: Instant| b.duration_since(a).as_secs_f64();
    Ok([d(t0, t1), d(t1, t2), d(t2, t3), d(t3, t4)])
}
