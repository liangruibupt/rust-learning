# 代码片段编译检查（01-08 页）

| 页 | 片段 | 结果 | 修复 |
|---|---|---|---|
| 01 | #1 `rustc --version` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 01 | #2 `cargo new hello-rust      # 新建二进制项目，并初始化` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 01 | #3 `hello-rust/` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 01 | #4 `[package]` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 01 | #5 `fn main() {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 01 | #6 `fn add(a: i32, b: i32) -> i32 {` | 编译通过（片段，外加空 main） | 无 |
| 01 | #7 `# Maven：新建、编译、运行、测试` | 跳过：非 Rust 代码（java） | 无 |
| 01 | #8 `# venv + pip + pytest` | 跳过：非 Rust 代码（python） | 无 |
| 01 | #9 `# 全部由 cargo 完成` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 01 | #10 `fn greet(name: &str) -> String {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #1 `import java.util.*;` | 跳过：非 Rust 代码（java） | 无 |
| 02 | #2 `a = []` | 跳过：非 Rust 代码（python） | 无 |
| 02 | #3 `fn main() {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #4 `fn main() {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #5 `fn consume(s: String) {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #6 `fn main() {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #7 `fn len(s: &str) -> usize {` | 编译通过并运行（review-A 后改为 &str，复编译确认） | 无 |
| 02 | #8 `fn main() {` | 按预期编译失败：E0502 如页面所述 | 页内加“故意无法编译”标记 |
| 02 | #9 `fn main() {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #10 `fn main() {` | 按预期编译失败：E0499 如页面所述 | 同上 |
| 02 | #11 `fn main() {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #12 `// 不标注会报 error[E0106]: missing lifetime ` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #13 `fn main() {` | 按预期编译失败：E0597 如页面所述 | 同上 |
| 02 | #14 `struct Excerpt<'a> {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #15 `fn count(v: Vec<i32>) -> usize {` | 按预期编译失败：E0502（练习题，原本就应失败） | 页内加“题目代码当前无法编译”标记 |
| 02 | #16 `fn count(v: &[i32]) -> usize {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 02 | #17 `fn first_word(s: &str) -> &str {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #1 `#[derive(Debug, Clone, PartialEq)]` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #2 `// Java 17+：sealed interface + record + ` | 跳过：非 Rust 代码（java） | 无 |
| 03 | #3 `import math` | 跳过：非 Rust 代码（python） | 无 |
| 03 | #4 `use std::f64::consts::PI;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #5 `trait Summary {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #6 `// T 必须可比较大小，且可按位复制（避免 move 出切片）` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #7 `fn find_user(id: u32) -> Option<&'static` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #8 `use std::num::ParseIntError;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #9 `// Cargo.toml: thiserror = "1"` | 编译通过 | 无 |
| 03 | #10 `// Cargo.toml: anyhow = "1"` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #11 `static int parseSum(String a, String b) ` | 跳过：非 Rust 代码（java） | 无 |
| 03 | #12 `def parse_sum(a: str, b: str) -> int:` | 跳过：非 Rust 代码（python） | 无 |
| 03 | #13 `use std::num::ParseIntError;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03 | #14 `#[derive(Debug)]` | 编译通过并运行，输出与页内注释一致 | 无 |
| 04 | #1 `import java.util.Map;` | 跳过：非 Rust 代码（java） | 无 |
| 04 | #2 `ages = {"alice": 30}` | 跳过：非 Rust 代码（python） | 无 |
| 04 | #3 `use std::collections::HashMap;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 04 | #4 `// 编译器会为 i32、char 等每个实际用到的类型各生成一份机器码` | 编译通过并运行，输出与页内注释一致 | 无 |
| 04 | #5 `import java.util.concurrent.atomic.Atomi` | 跳过：非 Rust 代码（java） | 无 |
| 04 | #6 `import threading` | 跳过：非 Rust 代码（python） | 无 |
| 04 | #7 `use std::sync::{Arc, Mutex};` | 编译通过并运行，输出与页内注释一致 | 无 |
| 04 | #8 `fn first_even(xs: &[i32]) -> Option<i32>` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #1 `use std::thread;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #2 `use std::thread;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #3 `import java.util.concurrent.locks.Reentr` | 跳过：非 Rust 代码（java） | 无 |
| 05 | #4 `import threading` | 跳过：非 Rust 代码（python） | 无 |
| 05 | #5 `use std::sync::{Arc, Mutex};` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #6 `use std::sync::mpsc;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #7 `use std::rc::Rc;` | 按预期编译失败：E0277 如页面所述 | 同上 |
| 05 | #8 `import java.util.concurrent.Executors;` | 跳过：非 Rust 代码（java） | 无 |
| 05 | #9 `import asyncio` | 跳过：非 Rust 代码（python） | 无 |
| 05 | #10 `use std::time::Duration;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #11 `[dependencies]` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 05 | #12 `async fn hello() {` | 编译通过，输出顺序与页内说明一致 | 无 |
| 05 | #13 `use std::time::Duration;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #14 `use std::time::Duration;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #15 `use std::time::Duration;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #16 `use rayon::prelude::*;` | 编译通过并运行，输出与页内注释一致 | 补 Cargo.toml 依赖注释 `rayon = "1"` |
| 05 | #17 `async fn say() { println!("A"); }` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #18 `use std::sync::mpsc;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 05 | #19 `use std::time::Duration;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #1 `import java.util.List;` | 跳过：非 Rust 代码（java） | 无 |
| 06 | #2 `import math` | 跳过：非 Rust 代码（python） | 无 |
| 06 | #3 `use std::f64::consts::PI;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #4 `trait Animal {` | 方法改名 `duplicate` 后重新编译通过并运行，输出与页内注释一致 | review-A #16 |
| 06 | #5 `use std::cell::RefCell;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #6 `import java.util.List;` | 跳过：非 Rust 代码（java） | 无 |
| 06 | #7 `from itertools import islice` | 跳过：非 Rust 代码（python） | 无 |
| 06 | #8 `fn main() {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #9 `fn main() {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #10 `struct Fib { a: Option<u64>, b: Option<u64> }` | 重写后编译通过并运行（edition 2021），输出与页内注释一致；完整迭代产出 94 项，末项 F(93)，修复原先少一项的问题 | review-A #15：改用 Option 状态 |
| 06 | #11 `use std::collections::HashMap;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #12 `// JDK 16+ 的 record 自动生成构造器、equals、hashC` | 跳过：非 Rust 代码（java） | 无 |
| 06 | #13 `from dataclasses import dataclass` | 跳过：非 Rust 代码（python） | 无 |
| 06 | #14 `#[derive(Debug, Clone, PartialEq, Eq, Ha` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #15 `/// 把可变切片从中间一分为二（标准库已有 split_at_mut，这里为了` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #16 `trait Discount {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #17 `use std::collections::HashMap;` | 编译通过并运行，输出与页内注释一致 | 无 |
| 06 | #18 `macro_rules! square_all {` | 编译通过并运行，输出与页内注释一致 | 无 |
| 07 | #1 `# textkit/Cargo.toml` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #2 `# crates/core/Cargo.toml` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #3 `// crates/core/src/lib.rs` | workspace tk（lib.rs + stats.rs，含 `--features json`）：cargo check 通过 | 无 |
| 07 | #4 `// JUnit 5：测试放在 src/test/java，与源码分离` | 跳过：非 Rust 代码（java） | 无 |
| 07 | #5 `# pytest：tests/test_stats.py` | 跳过：非 Rust 代码（python） | 无 |
| 07 | #6 `// crates/core/src/stats.rs` | 同上：2 个单元测试 + 1 个 doctest 通过 | 无 |
| 07 | #7 `// crates/core/tests/api.rs（独立 crate，只看得` | 集成测试 3 个通过（含 should_panic） | 无 |
| 07 | #8 `# 常用命令` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #9 `# .github/workflows/ci.yml` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #10 `# crates/core/Cargo.toml 追加` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #11 `// crates/core/benches/wc.rs` | criterion 0.5：`cargo bench --no-run` 通过 | 无 |
| 07 | #12 `cargo bench                             ` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #13 `use std::ffi::CString;` | 2021 写法编译通过；页内新增 2024 写法（unsafe extern / #[unsafe(no_mangle)]）已用 --edition 2024 编译并运行通过 | 无 |
| 07 | #14 `# Cargo.toml` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #15 `// src/lib.rs` | cdylib 编译通过 | 无 |
| 07 | #16 `// JDK 22+（Foreign Function & Memory API` | 跳过：非 Rust 代码（java） | 无 |
| 07 | #17 `import ctypes` | 跳过：非 Rust 代码（python） | 无 |
| 07 | #18 `use std::ffi::CString;` | 编译通过（2021，链接 libc） | 无 |
| 07 | #19 `[package]` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #20 `cargo package --list          # 看哪些文件会被打` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #21 `# 命令` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 07 | #22 `// crates/cli/src/main.rs` | cli 可编译，输入 "the cat sat" 输出 3 | 无 |
| 07 | #23 `// crates/core/src/lib.rs` | 独立 crate：doctest + 单元测试通过 | 无 |
| 07 | #24 `// lib.rs 增加` | 等价性测试通过 | 无 |
| 07 | #25 `// benches/wc.rs` | criterion：`cargo bench --no-run` 通过 | 无 |
| 08 | #1 `// src/lib.rs` | pyo3 0.23：cargo check 通过 | 无 |
| 08 | #2 `# Cargo.toml（节选）` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |
| 08 | #3 `# Python 侧的开关示例（回滚 = 改环境变量）` | 跳过：非 Rust 代码（Cargo.toml/shell/YAML/目录树） | 无 |

## 额外验证的“注释掉的错误”与页内断言

在 /tmp 单独编译去掉注释的版本，错误码均与页面一致：E0382（02 页 move 后使用 a / s1 / s，05 页 `data` 被 move 进线程）、E0106（缺生命周期）、E0384（01 页 `x = 2`）、E0004（03 页缺变体）、E0277（03 页 `largest` 传入没有 PartialOrd 的类型）。`square_all!(1 + 1)` 得 4 的说明成立。

## 总结

- 70 个疑似 Rust 块全部处理：65 个按预期通过，5 个按预期失败，均为页面故意展示的反例/练习。
- 没有发现错误的 Rust 代码或错误的编译器输出描述。
- 修改：给 5 个失败示例加了醒目标记，给 rayon 示例补依赖注释。
- 工具链：cargo 1.100.1，edition 2021；依赖 tokio 1、thiserror 1、anyhow 1、rayon 1、serde_json 1、criterion 0.5、pyo3 0.23。
- 未验证：maturin 打包与 Python 调用 `sum_squares`（页内写 14，手算 1+4+9 一致）；criterion 只验证能编译，未实际跑基准；Java/Python 对照块不在范围内。

## 补充：03B 页（Rust Playground，stable，edition 2021）

| 页 | 片段 | 结果 | 修复 |
|---|---|---|---|
| 03B | #1 `first_word` 与字符串切片 | 编译通过并运行，输出 `hello hello` / `6 5` | 无 |
| 03B | #2 `Vec` 与 `HashMap` entry | 编译通过并运行，输出与页内注释一致 | 无 |
| 03B | #3 闭包 `Fn` / `FnMut` / `FnOnce` | 编译通过并运行，输出 `30 / 6 / 3 / rust` | 无 |
| 03B | #4 `mod` 与 `pub(crate)` | 编译通过并运行，输出 `12.57 7` | 无 |
| 03B | #5 `From` / `Display` / `Default` / `AsRef` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03B | #6 `Drop` 顺序 | 编译通过并运行，输出顺序与页内注释一致 | 无 |
| 03B | #7 模式匹配（守卫、`let else`、`@`） | 编译通过并运行，输出与页内注释一致 | 无 |
| 03B | #8 练习参考答案 `word_freq` | 编译通过并运行，输出与页内注释一致 | 无 |
| 03B | 三语对照中的 Java / Python / Rust 片段 | 未验证（Rust 片段无 `main`，是 #2 的子集；Java / Python 不在范围内） | 无 |
