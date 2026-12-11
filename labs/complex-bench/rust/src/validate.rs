//! 逐条校验。返回 None 表示通过，否则返回与 Python 版逐字符一致的原因字符串。
use crate::config::{Config, Rule};
use serde_json::{Map, Value};

fn check(v: &Value, rule: &Rule) -> Option<&'static str> {
    match rule {
        Rule::Prefixed { prefix, min_digits } => {
            let Some(s) = v.as_str() else {
                return Some("type");
            };
            let Some(d) = s.strip_prefix(prefix.as_str()) else {
                return Some("format");
            };
            if d.len() >= *min_digits && d.bytes().all(|b| b.is_ascii_digit()) {
                None
            } else {
                Some("format")
            }
        }
        // as_i64 对 bool、浮点、超出 i64 的数都返回 None：与 Python 版 type(v) is int 的判断等价
        Rule::Int { min, max } => match v.as_i64() {
            None => Some("type"),
            Some(n) if n < *min || n > *max => Some("range"),
            Some(_) => None,
        },
        Rule::Timestamp => {
            let Some(s) = v.as_str() else {
                return Some("type");
            };
            valid_timestamp(s.as_bytes())
        }
        Rule::Enum(set) => match v.as_str() {
            None => Some("type"),
            Some(s) if set.contains(s) => None,
            Some(_) => Some("enum"),
        },
    }
}

fn num(b: &[u8]) -> u32 {
    b.iter().fold(0, |acc, d| acc * 10 + u32::from(d - b'0'))
}

/// "YYYY-MM-DDTHH:MM:SSZ"，只做字段范围检查，不做日历检查（两个版本一致即可）。
fn valid_timestamp(b: &[u8]) -> Option<&'static str> {
    if b.len() != 20 {
        return Some("format");
    }
    for (i, &c) in b.iter().enumerate() {
        let ok = match i {
            4 | 7 => c == b'-',
            10 => c == b'T',
            13 | 16 => c == b':',
            19 => c == b'Z',
            _ => c.is_ascii_digit(),
        };
        if !ok {
            return Some("format");
        }
    }
    let (mo, d, h, mi, s) = (
        num(&b[5..7]),
        num(&b[8..10]),
        num(&b[11..13]),
        num(&b[14..16]),
        num(&b[17..19]),
    );
    if (1..=12).contains(&mo) && (1..=31).contains(&d) && h < 24 && mi < 60 && s < 60 {
        None
    } else {
        Some("format")
    }
}

pub fn validate(obj: &Map<String, Value>, cfg: &Config) -> Option<String> {
    for f in &cfg.schema {
        let Some(v) = obj.get(&f.name) else {
            return Some(format!("missing:{}", f.name));
        };
        if let Some(why) = check(v, &f.rule) {
            return Some(format!("{why}:{}", f.name));
        }
    }
    if let Some(tags) = obj.get("tags") {
        match tags.as_array() {
            Some(a) if a.iter().all(Value::is_string) => {
                if a.len() > cfg.max_tags {
                    return Some("range:tags".into());
                }
            }
            _ => return Some("type:tags".into()),
        }
    }
    if let Some(meta) = obj.get("meta") {
        let Some(m) = meta.as_object() else {
            return Some("type:meta".into());
        };
        if let Some(ch) = m.get("channel") {
            match ch.as_str() {
                None => return Some("type:meta.channel".into()),
                Some(s) if !cfg.channels.contains(s) => return Some("enum:meta.channel".into()),
                Some(_) => {}
            }
        }
    }
    None
}
