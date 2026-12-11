//! cbcore：订单数据管道。纯 Rust 核心（变体 C），加可选的 PyO3 绑定（变体 B，feature = "python"）。
pub mod aggregate;
pub mod config;
pub mod error;
pub mod load;
pub mod pipeline;
pub mod report;
pub mod validate;

#[cfg(feature = "python")]
mod py;
