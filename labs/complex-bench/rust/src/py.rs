//! PyO3 绑定：只暴露两个热点阶段。Batch 对象把解析后的订单留在 Rust 内存里，
//! 阶段之间不做 Python <-> Rust 的逐条转换；只有最后的聚合结果（客户数量级）才转成 Python 对象。
use crate::aggregate::{join_aggregate, load_customers};
use crate::config::Config;
use crate::error::PipelineError;
use crate::load::{load_file, Order};
use pyo3::exceptions::{PyIOError, PyValueError};
use pyo3::prelude::*;
use std::collections::BTreeMap;

impl From<PipelineError> for PyErr {
    fn from(e: PipelineError) -> PyErr {
        match e {
            PipelineError::Io(..) => PyIOError::new_err(e.to_string()),
            _ => PyValueError::new_err(e.to_string()),
        }
    }
}

type CustomerTuple = (String, String, String, String, i64, i64, i64, String);
type AggTuple = (
    Vec<CustomerTuple>,
    BTreeMap<String, i64>,
    BTreeMap<String, i64>,
    BTreeMap<String, i64>,
    BTreeMap<String, i64>,
    u64,
    u64,
    i64,
);

#[pyclass]
struct Batch {
    orders: Vec<Order>,
    errors: BTreeMap<String, u64>,
    lines: u64,
    tags_total: u64,
}

#[pymethods]
impl Batch {
    #[getter]
    fn errors(&self) -> BTreeMap<String, u64> {
        self.errors.clone()
    }
    #[getter]
    fn lines(&self) -> u64 {
        self.lines
    }
    #[getter]
    fn tags_total(&self) -> u64 {
        self.tags_total
    }
    fn __len__(&self) -> usize {
        self.orders.len()
    }

    /// 返回 (customers, by_country, by_channel, by_segment, by_month, unknown, joined, total_revenue)
    fn join_aggregate(&self, py: Python<'_>, customers_path: &str) -> PyResult<AggTuple> {
        let customers = load_customers(customers_path)?;
        let agg = py.detach(|| join_aggregate(&self.orders, &customers));
        let rows = agg
            .customers
            .into_iter()
            .map(|c| {
                (
                    c.id,
                    c.name,
                    c.segment,
                    c.region,
                    c.orders,
                    c.revenue,
                    c.distinct_skus,
                    c.best_month,
                )
            })
            .collect();
        Ok((
            rows,
            agg.by_country,
            agg.by_channel,
            agg.by_segment,
            agg.by_month,
            agg.unknown,
            agg.joined,
            agg.total_revenue,
        ))
    }
}

#[pymodule]
mod cbcore {
    #[pymodule_export]
    use super::Batch;
    use super::*;

    /// load(orders_path, config_json) -> Batch
    #[pyfunction]
    fn load(py: Python<'_>, path: &str, config_json: &str) -> PyResult<Batch> {
        let cfg = Config::from_json(config_json)?;
        let l = py.detach(|| load_file(path, &cfg))?;
        Ok(Batch {
            orders: l.orders,
            errors: l.errors,
            lines: l.lines,
            tags_total: l.tags_total,
        })
    }
}
