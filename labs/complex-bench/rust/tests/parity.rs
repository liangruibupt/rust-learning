//! 集成测试：用共享 fixture 跑完整管道，输出必须与 Python 产出并人工核对过的 golden 逐字节相同。
use cbcore::config::Config;
use cbcore::load::load_text;
use cbcore::pipeline::run;

const FIX: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../tests/fixtures");
const CONFIG: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../config.json");

#[test]
fn edge_fixture_matches_golden() {
    let out = std::env::temp_dir().join("cbench_edge_test.json");
    let out = out.to_str().unwrap();
    run(
        &format!("{FIX}/edge.jsonl"),
        &format!("{FIX}/customers_edge.json"),
        CONFIG,
        out,
    )
    .unwrap();
    let got = std::fs::read(out).unwrap();
    let want = std::fs::read(format!("{FIX}/expected_edge.json")).unwrap();
    std::fs::remove_file(out).ok();
    assert_eq!(
        String::from_utf8_lossy(&got),
        String::from_utf8_lossy(&want)
    );
}

fn cfg() -> Config {
    Config::from_json(&std::fs::read_to_string(CONFIG).unwrap()).unwrap()
}

fn reason(line: &str) -> Option<String> {
    let l = load_text(line, &cfg());
    l.errors.into_iter().next().map(|(k, _)| k)
}

const OK: &str = r#"{"id":"o-000001","customer":"c1","sku":"SKU-0001","qty":2,"price_cents":5,"ts":"2026-03-04T10:00:00Z","country":"CN"}"#;

#[test]
fn valid_record_passes() {
    assert_eq!(reason(OK), None);
}

#[test]
fn bool_float_and_huge_are_type_errors() {
    for bad in ["true", "3.0", "99999999999999999999", "null"] {
        let line = OK.replace("\"qty\":2", &format!("\"qty\":{bad}"));
        assert_eq!(reason(&line).as_deref(), Some("type:qty"), "{bad}");
    }
}

#[test]
fn fullwidth_digits_in_id_rejected() {
    let line = OK.replace(
        "o-000001",
        "o-\u{ff10}\u{ff10}\u{ff10}\u{ff10}\u{ff10}\u{ff11}",
    );
    assert_eq!(reason(&line).as_deref(), Some("format:id"));
}

#[test]
fn missing_and_timestamp_range() {
    assert_eq!(
        reason(&OK.replace("\"qty\":2,", "")).as_deref(),
        Some("missing:qty")
    );
    assert_eq!(
        reason(&OK.replace("2026-03-04", "2026-13-04")).as_deref(),
        Some("format:ts")
    );
}

#[test]
fn duplicate_ids_counted_once() {
    let text = format!("{OK}\n{OK}\n");
    let l = load_text(&text, &cfg());
    assert_eq!(l.orders.len(), 1);
    assert_eq!(l.errors.get("duplicate_id"), Some(&1));
}
