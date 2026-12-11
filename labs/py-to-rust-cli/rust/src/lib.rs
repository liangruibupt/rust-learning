//! logstat 的 Rust 重写。与 `python/logstat.py` 逐段对应，stdout 逐字节一致。

use std::collections::HashMap;
use std::ffi::OsString;
use std::io::Write;
use std::path::{Path, PathBuf};

use anyhow::Result;
use clap::{Parser, ValueEnum};
use serde::Serialize;
use thiserror::Error;

const HEADER: [&str; 4] = ["ts", "endpoint", "status", "latency_ms"];

/// Python：class LogstatError(Exception)。可预期的失败用枚举，而不是字符串异常。
#[derive(Debug, Error)]
pub enum LogstatError {
    #[error("cannot read {0}")]
    Read(String),
    #[error("{0} is not valid UTF-8")]
    NotUtf8(String),
    #[error("bad header, expected ts,endpoint,status,latency_ms")]
    BadHeader,
    #[error("row {row}: {reason}")]
    BadRow { row: usize, reason: String },
}

#[derive(Copy, Clone, Debug, PartialEq, Eq, ValueEnum)]
pub enum GroupBy {
    Endpoint,
    Status,
}

impl GroupBy {
    fn as_str(self) -> &'static str {
        match self {
            GroupBy::Endpoint => "endpoint",
            GroupBy::Status => "status",
        }
    }
}

/// Python：argparse.ArgumentParser(...)。用 derive 声明参数。
#[derive(Parser, Debug)]
#[command(name = "logstat", about = "Summarize a request-log CSV.")]
pub struct Args {
    file: PathBuf,
    #[arg(long, value_enum, default_value = "endpoint")]
    group_by: GroupBy,
    /// keep the N busiest groups (0 = all)
    #[arg(long, default_value_t = 10)]
    top: usize,
    /// ignore rows with status below this
    #[arg(long, default_value_t = 0)]
    min_status: u32,
    /// fail on the first malformed row
    #[arg(long)]
    strict: bool,
}

/// Python：dict -> 手写的 dict；这里用 struct + serde，字段顺序就是输出顺序。
#[derive(Debug, Serialize, PartialEq)]
pub struct Group {
    pub key: String,
    pub count: usize,
    pub error_count: usize,
    pub avg_ms: f64,
    pub p95_ms: u32,
    pub max_ms: u32,
}

#[derive(Debug, Serialize, PartialEq)]
pub struct Report {
    pub group_by: &'static str,
    pub rows_read: usize,
    pub filtered: usize,
    pub skipped: usize,
    pub groups: Vec<Group>,
}

/// Python：parse_uint 返回 None 表示失败；这里返回 Option。
fn parse_uint(s: &str) -> Option<u32> {
    // 先限定纯 ASCII 数字，再 parse：避免 "+200" 被接受，与 Python 版一致
    if s.is_empty() || !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    s.parse().ok() // 超过 u32 的数溢出返回 Err，对应 Python 的 > U32_MAX
}

/// Python：parse_row 抛 ValueError；这里返回 Result<_, String>。
fn parse_row(rec: &csv::StringRecord) -> Result<(String, u32, u32), String> {
    if rec.len() != 4 {
        return Err(format!("expected 4 fields, got {}", rec.len()));
    }
    let status = match parse_uint(&rec[2]) {
        Some(s) if (100..=599).contains(&s) => s,
        _ => return Err(format!("invalid status '{}'", &rec[2])),
    };
    let Some(latency) = parse_uint(&rec[3]) else {
        return Err(format!("invalid latency_ms '{}'", &rec[3]));
    };
    if rec[1].is_empty() {
        return Err("empty endpoint".to_string());
    }
    Ok((rec[1].to_string(), status, latency))
}

fn read_text(path: &Path) -> Result<String, LogstatError> {
    let name = path.display().to_string();
    let raw = std::fs::read(path).map_err(|_| LogstatError::Read(name.clone()))?;
    String::from_utf8(raw).map_err(|_| LogstatError::NotUtf8(name))
}

pub fn analyze(
    text: &str,
    group_by: GroupBy,
    min_status: u32,
    strict: bool,
) -> Result<Report, LogstatError> {
    // csv 默认跳过空行，对应 Python 的 `if r`
    let mut reader = csv::ReaderBuilder::new()
        .has_headers(false)
        .flexible(true)
        .from_reader(text.as_bytes());
    let mut records = reader.records();
    match records.next() {
        Some(Ok(h)) if h.iter().eq(HEADER) => {}
        _ => return Err(LogstatError::BadHeader),
    }

    let mut groups: HashMap<String, Vec<u32>> = HashMap::new();
    let mut errors: HashMap<String, usize> = HashMap::new();
    let (mut rows_read, mut filtered, mut skipped) = (0, 0, 0);
    for (i, rec) in records.enumerate() {
        let n = i + 1;
        let parsed = match rec {
            Ok(r) => parse_row(&r),
            Err(_) => Err("malformed CSV record".to_string()),
        };
        let (endpoint, status, latency) = match parsed {
            Ok(v) => v,
            Err(reason) if strict => return Err(LogstatError::BadRow { row: n, reason }),
            Err(_) => {
                skipped += 1;
                continue;
            }
        };
        rows_read += 1;
        if status < min_status {
            filtered += 1;
            continue;
        }
        let key = match group_by {
            GroupBy::Endpoint => endpoint,
            GroupBy::Status => status.to_string(),
        };
        if status >= 500 {
            *errors.entry(key.clone()).or_insert(0) += 1;
        }
        groups.entry(key).or_default().push(latency);
    }

    let mut out: Vec<Group> = groups
        .into_iter()
        .map(|(key, mut lat)| {
            lat.sort_unstable();
            let count = lat.len();
            let sum: u64 = lat.iter().map(|&v| u64::from(v)).sum();
            let c = count as u64;
            let avg_x100 = (sum * 200 + c) / (2 * c);
            Group {
                error_count: errors.get(&key).copied().unwrap_or(0),
                avg_ms: avg_x100 as f64 / 100.0,
                p95_ms: lat[(95 * count).div_ceil(100) - 1],
                max_ms: lat[count - 1],
                count,
                key,
            }
        })
        .collect();
    // HashMap 迭代顺序不固定，所以必须显式排序；String 比较按字节，等价于 Python 按码点
    out.sort_by(|a, b| b.count.cmp(&a.count).then_with(|| a.key.cmp(&b.key)));
    Ok(Report {
        group_by: group_by.as_str(),
        rows_read,
        filtered,
        skipped,
        groups: out,
    })
}

/// 入口：解析参数、读文件、输出 JSON。clap 自己处理 --help 与用法错误（退出码 2）。
pub fn run<I, T>(argv: I) -> anyhow::Result<()>
where
    I: IntoIterator<Item = T>,
    T: Into<OsString> + Clone,
{
    let args = Args::parse_from(argv);
    let mut report = analyze(
        &read_text(&args.file)?,
        args.group_by,
        args.min_status,
        args.strict,
    )?;
    if args.top > 0 {
        report.groups.truncate(args.top);
    }
    let mut stdout = std::io::stdout().lock();
    // serde_json 的 pretty 格式：2 空格缩进，非 ASCII 不转义，与 json.dumps(indent=2, ensure_ascii=False) 一致
    serde_json::to_writer_pretty(&mut stdout, &report)?;
    writeln!(stdout)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    const CSV: &str = "ts,endpoint,status,latency_ms\n\
        t1,/a,200,10\nt2,/a,500,30\nt3,/b,200,5\nbad line\n\nt4,/a,404,20\n";

    #[test]
    fn groups_and_sorts() {
        let r = analyze(CSV, GroupBy::Endpoint, 0, false).unwrap();
        assert_eq!((r.rows_read, r.skipped), (4, 1));
        assert_eq!(r.groups[0].key, "/a");
        assert_eq!(r.groups[0].count, 3);
        assert_eq!(r.groups[0].error_count, 1);
        assert_eq!(r.groups[0].avg_ms, 20.0);
        assert_eq!(r.groups[0].p95_ms, 30);
    }

    #[test]
    fn strict_reports_row_number() {
        let e = analyze(CSV, GroupBy::Endpoint, 0, true).unwrap_err();
        assert_eq!(e.to_string(), "row 4: expected 4 fields, got 1");
    }

    #[test]
    fn rejects_plus_sign_and_range() {
        assert_eq!(parse_uint("+200"), None);
        assert_eq!(parse_uint("99999999999"), None);
        assert_eq!(parse_uint("200"), Some(200));
    }
}
