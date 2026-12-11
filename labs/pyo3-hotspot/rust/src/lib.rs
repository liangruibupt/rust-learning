//! fastwords：与 python/wordfreq_py.py 语义一致的词频统计。
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use std::collections::HashMap;

/// 纯 Rust 核心，不依赖 Python，可直接 `cargo test`。
pub fn word_freq_core(text: &str, top_n: usize) -> Vec<(String, u64)> {
    let bytes = text.as_bytes();
    let mut counts: HashMap<Vec<u8>, u64> = HashMap::new();
    let mut buf: Vec<u8> = Vec::with_capacity(32); // 复用缓冲，避免每个词都分配
    let mut flush = |buf: &mut Vec<u8>| {
        if buf.is_empty() {
            return;
        }
        if let Some(c) = counts.get_mut(buf.as_slice()) {
            *c += 1;
        } else {
            counts.insert(buf.clone(), 1);
        }
        buf.clear();
    };
    // 非 ASCII 字符的 UTF-8 字节都 >= 0x80，不会误判为字母数字，等同于分隔符
    for &b in bytes {
        if b.is_ascii_alphanumeric() {
            buf.push(b.to_ascii_lowercase());
        } else {
            flush(&mut buf);
        }
    }
    flush(&mut buf);

    let mut items: Vec<(String, u64)> = counts
        .into_iter()
        // 只含 ASCII，from_utf8 一定成功
        .map(|(k, v)| (String::from_utf8(k).unwrap(), v))
        .collect();
    items.sort_unstable_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    items.truncate(top_n);
    items
}

#[pymodule]
mod fastwords {
    use super::*;

    /// word_freq(text, top_n) -> list[tuple[str, int]]
    #[pyfunction]
    fn word_freq(py: Python<'_>, text: &str, top_n: i64) -> PyResult<Vec<(String, u64)>> {
        if top_n < 0 {
            return Err(PyValueError::new_err("top_n must be >= 0"));
        }
        // 计算阶段不碰 Python 对象，释放 GIL，别的线程可以同时跑
        Ok(py.detach(|| word_freq_core(text, top_n as usize)))
    }
}

#[cfg(test)]
mod tests {
    use super::word_freq_core as wf;

    fn v(items: &[(&str, u64)]) -> Vec<(String, u64)> {
        items.iter().map(|(w, c)| (w.to_string(), *c)).collect()
    }

    #[test]
    fn basic_and_case() {
        assert_eq!(wf("The the THE cat", 10), v(&[("the", 3), ("cat", 1)]));
    }

    #[test]
    fn tie_break_by_word() {
        assert_eq!(wf("b a c a b", 10), v(&[("a", 2), ("b", 2), ("c", 1)]));
    }

    #[test]
    fn empty_and_zero_top() {
        assert!(wf("", 5).is_empty());
        assert!(wf("!!! ,,,", 5).is_empty());
        assert!(wf("a b", 0).is_empty());
    }

    #[test]
    fn non_ascii_is_separator() {
        assert_eq!(wf("café naïve 你好abc", 10), v(&[("abc", 1), ("caf", 1), ("na", 1), ("ve", 1)]));
    }

    #[test]
    fn digits_and_truncate() {
        assert_eq!(wf("x1 x1 y2 z3 z3 z3", 2), v(&[("z3", 3), ("x1", 2)]));
    }
}
