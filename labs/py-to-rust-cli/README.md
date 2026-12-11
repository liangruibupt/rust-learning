# 实验 10：把 Python CLI `logstat` 重写成 Rust

目标：先有一个小而真实的 Python 命令行工具，再用 clap + serde + anyhow/thiserror 重写，并证明两个版本在同一组样例上 **stdout、stderr、退出码逐字节一致**。最后用脚本测量启动时间、吞吐和分发体积。

`logstat` 读取请求日志 CSV（表头 `ts,endpoint,status,latency_ms`），按 `endpoint` 或 `status` 分组，输出每组的次数、5xx 错误数、平均延迟、p95、最大值（JSON）。

## 目录

| 路径 | 内容 |
|---|---|
| `python/logstat.py` | Python 基线，仅标准库（无需 `requirements.txt` 依赖） |
| `rust/` | Rust 版：`src/lib.rs`（逻辑 + 单元测试）、`src/main.rs`（入口）、`tests/golden.rs`（金标准测试） |
| `tests/cases.json` | 两个版本共用的用例（参数 + 期望退出码） |
| `tests/fixtures/`、`tests/golden/` | 输入样例与期望输出（由 Python 版生成并提交） |
| `tests/test_parity.py` | Python 一致性测试：同时跑 Python 版和 Rust 二进制 |
| `bench/bench.py` | 计时脚本，打印版本与实测数字 |

## 前置条件

- Python 3.9+（实测 3.13.5），Rust 工具链（实测 cargo/rustc 1.100.1，edition 2021）
- 首次 `cargo build` 需要联网下载 crates

## 如何运行（逐条命令，在本目录下执行）

```bash
# 1. 运行 Python 版
python python/logstat.py tests/fixtures/requests.csv
python python/logstat.py tests/fixtures/requests.csv --group-by status --top 3

# 2. 构建并测试 Rust 版
cd rust
cargo build --release
cargo test
cargo fmt --check
cargo clippy --all-targets -- -D warnings
./target/release/logstat ../tests/fixtures/requests.csv
cd ..

# 3. 一致性测试（先 cargo build，找不到 Rust 二进制时 Rust 部分会被跳过并提示）
python tests/test_parity.py

# 4. 计时（需要 release 构建；首次会在 bench/data/ 生成约 49 MB 的数据，已被 .gitignore 忽略）
python bench/bench.py
```

想把构建产物放到别处：`export CARGO_TARGET_DIR=/some/dir`，`test_parity.py` 与 `bench.py` 都会读取它。做完实验可删除 `rust/target/` 与 `bench/data/`。

> **跑 `bench.py` 前的两个前提**
>
> 1. 先构建 release 二进制：`cd rust && cargo build --release`。否则脚本退出并提示 `missing ...: run `cargo build --release` in rust/ first`。
> 2. `rustc` 必须在 `PATH` 中（脚本会把工具链版本写进报告）。否则退出并提示 `rustc not found in PATH; add ~/.cargo/bin to PATH`，修复：`export PATH="$HOME/.cargo/bin:$PATH"`。常见于 rustup 没有改写 shell 配置的新开 shell。
>
> 说明：rustc 缺失这条路径是通过阅读代码，以及对同一段 try/except 的隔离测试确认的，没有在没有 rustc 的环境里完整跑过一次 bench。

## 命令行接口

```
logstat FILE [--group-by endpoint|status] [--top N] [--min-status CODE] [--strict]
```

- `--top N`：只保留最繁忙的 N 组，`0` 表示全部，默认 10
- `--min-status CODE`：丢弃 status 小于 CODE 的行（计入 `filtered`）
- `--strict`：遇到第一行格式错误就失败；默认跳过并计入 `skipped`
- 失败时 stderr 输出 `error: ...`，退出码 2

## 预期输出（节选）

`python python/logstat.py tests/fixtures/requests.csv --top 1`：

```json
{
  "group_by": "endpoint",
  "rows_read": 20,
  "filtered": 0,
  "skipped": 0,
  "groups": [
    {
      "key": "/api/users",
      "count": 6,
      "error_count": 1,
      "avg_ms": 47.83,
      "p95_ms": 230,
      "max_ms": 230
    }
  ]
}
```

## 实测数字（一次真实运行，非承诺值）

由 `python bench/bench.py` 于 2026-12-11 在 Apple Silicon Mac（Darwin arm64，10 逻辑核）上得到，Python 3.13.5，rustc 1.100.1，数据为 1,000,000 行 / 48.9 MB，机器当时并非空闲，数字仅供参考，请在你的机器上重跑。

| 场景 | Python 最小 / 中位（秒） | Rust 最小 / 中位（秒） | 中位数倍率 |
|---|---|---|---|
| 启动，20 行文件，50 次 | 0.0731 / 0.0816 | 0.0105 / 0.0112 | 7.3x |
| 吞吐，100 万行，7 次 | 1.6561 / 1.7066 | 0.2470 / 0.2509 | 6.8x |

分发：Rust release 二进制 0.68 MB（lto + strip），无需运行时；Python 脚本 4.5 KB，需要目标机器有解释器。

## 已知限制

- 两个版本只保证**合法用法**下输出一致。参数用法错误（如 `--top abc`）时，argparse 与 clap 的提示文字不同，退出码同为 2，不在一致性测试范围内。
- CSV 方言只覆盖 RFC 4180 常见写法（逗号、双引号、引号内换行）。引号不规范的行在两个解析器里可能表现不同，未做测试。
- 整个文件读入内存后再解析，是为了让“非 UTF-8”报错与 Python 版完全一致；超大文件需要改为流式读取。
- 计时只测整进程墙钟时间（含解释器启动和 JSON 输出），没有做 CPU 绑定、预热多轮或统计显著性检验。
