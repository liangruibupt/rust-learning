# 迁移工作量记录

数据来自本次实验的真实过程。**“耗时”是写这些代码的 AI 代理的墙钟时间，由文件修改时间和命令时间戳推出，不是人类工程师的工时，不能直接当作团队估算。** 人类上手 Rust 的学习成本没有被测量。

## 代码量（`wc -l`，含注释和空行，不含测试与基准）

| 变体 | 新写的代码 | 行数 | 文件数 |
|---|---|---|---|
| A 纯 Python | `python/cbench/{config,schema,loader,aggregate,rank,report,pipeline}.py` | 314 | 7 |
| C 纯 Rust | `rust/src/{config,error,load,validate,aggregate,report,pipeline,lib}.rs` + `bin/cbench_rs.rs` | 594 | 9 |
| B Python+Rust | 在 A 的基础上新增 `rust/src/py.rs`；复用 C 的 `config/error/load/validate/aggregate`（共 443 行）；改 `pipeline.py` 约 8 行 | py.rs 109 行；Rust 侧合计 552 行 | 新增 1 个文件，改 1 个，另有 `Cargo.toml`、`pyproject.toml` |

共用：`config.json`、`gen_data.py`（84 行）、基准 `run_bench.py`（约 125 行）、测试（`test_parity.py` 83 行、`parity.rs` 80 行）。

Rust 约为 Python 的 1.9 倍行数（594 / 314）。多出的部分主要是：`Config` 的手工解析（Python 里直接 `dict`）、`error.rs`、`Option`/`Result` 的显式分支、结构体定义。

## 耗时（代理墙钟）

| 步骤 | 约耗时 | 说明 |
|---|---|---|
| 变体 A（含数据生成器） | 约 1 分钟写完，约 0.5 分钟跑通 | 设计（schema 规则、输出格式、错误原因命名）先在脑中定好，后面两个变体沿用 |
| 变体 C | 约 2.5 分钟写完 + 23 s 首次 release 编译 | 首次编译零错误；输出与 A 逐字节相同（1 万行样本） |
| 变体 B | 约 1 分钟（py.rs）+ 23 s maturin 构建 | 首次编译零错误；一次通过一致性比较 |
| 边角 fixture + 测试 | 约 1.5 分钟 | 36 行 fixture，3 个变体一次全部对齐 |
| 基准 | 约 1.5 分钟（跑 + 写脚本） | |

“零编译错误”不代表 Rust 容易：写之前已经按借用规则选好了数据结构（见下）。如果先写再改，借用检查报错会出现在 `HashMap<&str, _>` 与 `Vec<Order>` 的生命周期上，那部分成本被提前到了设计阶段。clippy（`-D warnings`）也零警告，`cargo fmt` 重排了几处链式调用。

## 编译与借用检查器摩擦（事前规避的点）

1. **聚合时借用还是克隆**：`join_aggregate` 里用 `HashMap<&str, Acc<'a>>`，键和去重集合都借用 `orders` 里的 `String`，避免 50 万次克隆。代价是 `Acc<'a>` 带生命周期，且 `Agg` 返回前必须把 `&str` 转成 `String`（`cid.to_string()`）。如果直接用 `String` 作键，代码更简单，内存与耗时都更差。
2. **`Value` 的取值**：`obj.get("qty").and_then(Value::as_i64).unwrap_or(0)`。校验已保证存在，但编译器不知道；这里选了 `unwrap_or` 而不是 `unwrap`，以免留下 panic 路径。
3. **PyO3 里的所有权**：`Batch` 是 `#[pyclass]`，其中的 `Vec<Order>` 留在 Rust 内存里；`join_aggregate(&self, ..)` 只借用。`py.detach(|| ...)` 的闭包要求捕获的东西是 `Send`，`Order` 与 `PipelineError` 满足。
4. **`#[pyo3(get)]` 的陷阱**：对 `Vec` 字段的 getter 每次访问都克隆整个向量。所以改成 `join_aggregate` 一次返回元组，Python 侧 `Agg(*tuple)`。

## 哪些 Python 特性难移植

| Python 写法 | Rust 里的处理 | 难点 |
|---|---|---|
| 运行时解释的 schema（`list[dict]` + `CHECKERS` 函数表） | `enum Rule` + `match` | 配置解析要自己写；新增规则类型要改 enum 和 match（编译器会提示漏掉的分支，这是优点） |
| `type(v) is int`（刻意排除 `bool`） | `Value::as_i64()` | `bool`、浮点、超出 i64 的大整数在 Python 里分别走不同路径，要逐条对齐成同一个原因 `type:<字段>`；fixture 里专门覆盖 |
| `str.isdigit()` | `bytes().all(is_ascii_digit)` | Python 的 `isdigit` 接受全角数字和上标数字，要加 `isascii()`；Rust 的 `is_ascii_digit` 天然严格 |
| `str.splitlines()` | `split('\n')` | `splitlines` 会按 U+2028 等切行，两边都改成按 `\n` 切；fixture 里有含 U+2028 的客户名 |
| 任意精度 `int` | `i64` | 金额用整数分，范围检查保证不溢出；超 i64 的输入当 `type` 错误 |
| `dict.get(k, 0) + 1`、`setdefault`、`defaultdict` | `entry().or_insert()`；有分配代价时先 `get_mut` 再 `insert` | 写法长，但不会漏 |
| `@dataclass(slots=True)` | `struct` | 几乎一一对应 |
| `json.dumps(sort_keys=True, ensure_ascii=False)` | `serde_json::Map` 默认是 `BTreeMap`（键有序） | 不能开 `preserve_order` feature，否则键顺序变成插入顺序 |
| 异常（`json.loads` 抛 `ValueError`） | `Result` / `let Ok(..) else` | 显式但冗长；`parse_error` 的计数逻辑要在两边写一遍 |
| 鸭子类型的 `obj.get("meta")` 可能是任何东西 | `Value` 的 `as_object()` 逐层判断 | 每一层都要写出“不是对象”分支 |

## 其他观察

- 真正花时间的是**语义对齐**而不是语法：每个“看起来一样”的校验在两个语言里都有边角。先写边角 fixture 和 golden 文件，再让三个变体对齐，比事后排查差异快得多。
- 变体 B 的工程成本主要在构建与分发（maturin、wheel、模块导入路径）和“边界上不要逐条转换”的设计，不在 Rust 代码本身。
- 加速只有约 3 倍（见 README）：迁移前的收益预估要看 `Value` 解析与字符串分配，而不是只看“语言快多少倍”。
