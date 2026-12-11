//! 配置：schema 在 Python 里是 list[dict]（运行时解释），Rust 里变成 enum（编译期穷尽匹配）。
use crate::error::{PipelineError, Result};
use serde_json::Value;
use std::collections::HashSet;

#[derive(Debug, Clone)]
pub enum Rule {
    Prefixed { prefix: String, min_digits: usize },
    Int { min: i64, max: i64 },
    Timestamp,
    Enum(HashSet<String>),
}

#[derive(Debug, Clone)]
pub struct Field {
    pub name: String,
    pub rule: Rule,
}

#[derive(Debug, Clone)]
pub struct Config {
    pub schema: Vec<Field>,
    pub max_tags: usize,
    pub channels: HashSet<String>,
    pub w_rev: i64,
    pub w_ord: i64,
    pub w_sku: i64,
}

fn bad<T>(msg: &str) -> Result<T> {
    Err(PipelineError::Config(msg.to_string()))
}

fn get_str<'a>(v: &'a Value, key: &str) -> Result<&'a str> {
    v.get(key)
        .and_then(Value::as_str)
        .ok_or_else(|| PipelineError::Config(format!("missing string `{key}`")))
}

fn get_i64(v: &Value, key: &str) -> Result<i64> {
    v.get(key)
        .and_then(Value::as_i64)
        .ok_or_else(|| PipelineError::Config(format!("missing integer `{key}`")))
}

impl Config {
    pub fn from_json(text: &str) -> Result<Config> {
        let root: Value =
            serde_json::from_str(text).map_err(|e| PipelineError::Json("config".into(), e))?;
        let mut schema = Vec::new();
        for item in root["schema"].as_array().map_or(&[][..], |a| a.as_slice()) {
            let name = get_str(item, "field")?.to_string();
            let rule = match get_str(item, "type")? {
                "prefixed" => Rule::Prefixed {
                    prefix: get_str(item, "prefix")?.to_string(),
                    min_digits: get_i64(item, "min_digits")?.max(1) as usize,
                },
                "int" => Rule::Int {
                    min: get_i64(item, "min")?,
                    max: get_i64(item, "max")?,
                },
                "timestamp" => Rule::Timestamp,
                "enum" => Rule::Enum(
                    item["values"]
                        .as_array()
                        .ok_or_else(|| PipelineError::Config("enum needs values".into()))?
                        .iter()
                        .filter_map(|v| v.as_str().map(str::to_string))
                        .collect(),
                ),
                _ => return bad("unknown rule type"),
            };
            schema.push(Field { name, rule });
        }
        if schema.is_empty() {
            return bad("empty schema");
        }
        let channels = root["channels"]
            .as_array()
            .ok_or_else(|| PipelineError::Config("channels".into()))?
            .iter()
            .filter_map(|v| v.as_str().map(str::to_string))
            .collect();
        Ok(Config {
            schema,
            max_tags: get_i64(&root, "max_tags")? as usize,
            channels,
            w_rev: get_i64(&root["weights"], "revenue")?,
            w_ord: get_i64(&root["weights"], "orders")?,
            w_sku: get_i64(&root["weights"], "skus")?,
        })
    }
}
