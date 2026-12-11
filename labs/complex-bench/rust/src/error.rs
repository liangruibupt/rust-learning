//! 管道错误类型。手写 Display，不引入 thiserror（教学上对照页面 03）。
use std::fmt;

#[derive(Debug)]
pub enum PipelineError {
    Io(String, std::io::Error),
    Json(String, serde_json::Error),
    Config(String),
}

impl fmt::Display for PipelineError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            PipelineError::Io(p, e) => write!(f, "io error on {p}: {e}"),
            PipelineError::Json(p, e) => write!(f, "json error in {p}: {e}"),
            PipelineError::Config(m) => write!(f, "bad config: {m}"),
        }
    }
}

impl std::error::Error for PipelineError {}

pub type Result<T> = std::result::Result<T, PipelineError>;

pub fn read_file(path: &str) -> Result<String> {
    std::fs::read_to_string(path).map_err(|e| PipelineError::Io(path.to_string(), e))
}
