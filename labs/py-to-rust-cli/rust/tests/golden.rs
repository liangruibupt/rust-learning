//! 与 tests/test_parity.py 共用同一份 cases.json 和 golden 文件。

use std::path::PathBuf;
use std::process::Command;

use serde_json::Value;

#[test]
fn matches_golden_files() {
    let tests_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../tests");
    let cases: Value =
        serde_json::from_slice(&std::fs::read(tests_dir.join("cases.json")).unwrap()).unwrap();
    let cases = cases.as_array().unwrap();
    assert!(!cases.is_empty());

    for c in cases {
        let name = c["name"].as_str().unwrap();
        let args: Vec<&str> = c["args"]
            .as_array()
            .unwrap()
            .iter()
            .map(|a| a.as_str().unwrap())
            .collect();
        let out = Command::new(env!("CARGO_BIN_EXE_logstat"))
            .args(&args)
            .current_dir(&tests_dir)
            .output()
            .unwrap();
        let golden =
            |ext: &str| std::fs::read(tests_dir.join(format!("golden/{name}.{ext}"))).unwrap();
        assert_eq!(
            out.status.code(),
            Some(c["exit"].as_i64().unwrap() as i32),
            "{name}: exit code"
        );
        assert_eq!(out.stdout, golden("stdout"), "{name}: stdout");
        assert_eq!(out.stderr, golden("stderr"), "{name}: stderr");
    }
}
