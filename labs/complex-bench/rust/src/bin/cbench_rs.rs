//! 变体 C 命令行。
//! 用法：cbench_rs --orders X --customers Y --config Z --out W [--warmup N] [--repeats N]
//! stdout 输出一行 JSON：每次重复的 {阶段: 秒}，与 Python 工作进程同形。
use cbcore::pipeline::{run, STAGES};
use std::collections::HashMap;
use std::process::ExitCode;

fn main() -> ExitCode {
    let mut opts: HashMap<String, String> = HashMap::new();
    let mut args = std::env::args().skip(1);
    while let Some(k) = args.next() {
        let Some(v) = args.next() else {
            eprintln!("missing value for {k}");
            return ExitCode::from(2);
        };
        opts.insert(k.trim_start_matches("--").to_string(), v);
    }
    let get = |k: &str| opts.get(k).map(String::as_str);
    let (Some(o), Some(c), Some(cfg), Some(out)) =
        (get("orders"), get("customers"), get("config"), get("out"))
    else {
        eprintln!("usage: cbench_rs --orders X --customers Y --config Z --out W [--warmup N] [--repeats N]");
        return ExitCode::from(2);
    };
    let num = |k: &str, d: usize| get(k).and_then(|s| s.parse().ok()).unwrap_or(d);
    let (warmup, repeats) = (num("warmup", 0), num("repeats", 1));
    let mut runs = Vec::new();
    for i in 0..warmup + repeats {
        match run(o, c, cfg, out) {
            Ok(t) => {
                if i >= warmup {
                    let kv: Vec<String> = STAGES
                        .iter()
                        .zip(t)
                        .map(|(s, x)| format!("\"{s}\": {x}"))
                        .collect();
                    runs.push(format!("{{{}}}", kv.join(", ")));
                }
            }
            Err(e) => {
                eprintln!("error: {e}");
                return ExitCode::FAILURE;
            }
        }
    }
    println!("[{}]", runs.join(", "));
    ExitCode::SUCCESS
}
