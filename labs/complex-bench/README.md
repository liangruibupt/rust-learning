# complex-bench：中等复杂度项目的三变体迁移与基准

对应课程页 `13-lab-complex-benchmark.html`。同一条“订单数据管道”做三个版本，输出逐字节一致，再测端到端与分阶段的耗时、峰值内存、吞吐。

| 变体 | 内容 | 入口 |
|---|---|---|
| A | 纯 Python | `python/cbench/` |
| B | Python 编排 + Rust 扩展（PyO3），只替换 `load` 与 `join_aggregate` 两个热点阶段 | `python/cbench/` + `rust/src/py.rs` |
| C | 全 Rust | `rust/src/bin/cbench_rs.rs` |

## 管道做什么

输入：`orders.jsonl`（每行一个 JSON 订单，含自由格式 `meta`、`tags`）、`customers.json`、`config.json`（声明式 schema、权重、渠道白名单之类的配置）。

1. `load`：读文件 → 逐行解析 JSON → 按 `config.json` 的 schema 校验 → 按 id 去重。非法记录按原因计数（`type:qty`、`format:ts`、`duplicate_id` 等）。
2. `join_aggregate`：与客户表 join，按客户、国家、渠道、客户细分、月份聚合（金额一律整数“分”，避免浮点差异）。
3. `rank`：按整数得分 `营收*w1 + 订单数*w2 + 去重 SKU 数*w3` 排名，同分按客户 id 升序。
4. `serialize`：输出紧凑、键排序、UTF-8 的 JSON 报告。

## 目录

```
config.json              共享配置（schema 是数据，不是代码）
python/cbench/           变体 A 全部代码；变体 B 复用其中除 load/join_aggregate 外的部分
python/gen_data.py       确定性数据生成器（固定种子，约 4% 非法、1% 重复 id、1% 未知客户）
rust/                    cbcore crate：纯 Rust 核心（C）+ 可选 PyO3 绑定（B，feature = "python"）
tests/                   pytest 一致性测试 + 共享 fixture（edge.jsonl 覆盖语义易分歧的边角）
bench/run_bench.py       基准；bench/make_tables.py 把 results.json 渲染成表格
results/                 实测结果（results.json 原始数据，results.md 表格）
EFFORT_LOG.md            迁移工作量记录
```

## 如何运行

前置：Python 3.9+，Rust（cargo、rustc），maturin，pytest。下面用 `$LAB` 表示本目录。`CARGO_TARGET_DIR` 指到 `$LAB/.cargo-target`（已在 `.gitignore`），用完可整体删除。

```bash
export PATH="$HOME/.cargo/bin:$PATH"
cd $LAB/rust
export CARGO_TARGET_DIR=$LAB/.cargo-target

# 变体 C：纯 Rust 二进制
cargo build --release                      # -> $LAB/.cargo-target/release/cbench_rs

# 变体 B：构建 wheel 并解到 .cargo-target/ext（不污染任何 venv）
maturin build --release -o $LAB/.cargo-target/wheels
mkdir -p $LAB/.cargo-target/ext && unzip -oq $LAB/.cargo-target/wheels/*.whl -d $LAB/.cargo-target/ext

# 单次运行（三者输出文件应逐字节相同）
cd $LAB/python
python -m cbench.cli a --orders X --customers Y --config ../config.json --out out_a.json
PYTHONPATH=../.cargo-target/ext python -m cbench.cli b --orders X --customers Y --config ../config.json --out out_b.json
$LAB/.cargo-target/release/cbench_rs --orders X --customers Y --config ../config.json --out out_c.json

# 数据与基准
python gen_data.py 100000 $LAB/data/n100000
python $LAB/bench/run_bench.py            # 默认 1 万 / 10 万 / 50 万行，预热 1 次、计时 5 次
python $LAB/bench/make_tables.py          # 生成 results/results.md
```

## 测试与质量门

```bash
cd $LAB/rust
cargo test                                 # 单元 + 集成（含 golden 对比）
cargo clippy --all-targets -- -D warnings
cargo clippy --all-targets --features python -- -D warnings
cargo fmt --check
cd $LAB && python -m pytest tests -q       # 三变体一致性；缺哪个变体就跳过哪个
```

## 实测结果（本机一次运行，原始数据见 `results/results.json`）

环境：Apple M1 Pro（10 核）、macOS（Darwin 26.7.3）、Python 3.13.5、rustc 1.100.1、release 构建（opt-level 3、lto、codegen-units 1）。预热 1 次、计时 5 次，取中位数。

| 规模（行） | A 纯 Python | B Python+Rust | C 纯 Rust | B / C 相对 A |
|---|---|---|---|---|
| 10,000 | 0.082 s | 0.024 s | 0.023 s | 3.45x / 3.61x |
| 100,000 | 0.871 s | 0.250 s | 0.245 s | 3.48x / 3.56x |
| 500,000 | 5.104 s | 1.636 s | 1.605 s | 3.12x / 3.18x |

峰值 RSS（含解释器；空 Python 进程基线 14.9 MB）：50 万行时 A 621 MB、B 517 MB、C 554 MB。10 万行时 145 / 150 / 132 MB。完整的分阶段表见 `results/results.md`。

> 注意：`run_bench.py` 默认把结果写进 `results/`，会覆盖已提交的 `results.json` 和 `results.md`。自己复测请加 `--out /tmp/cbench-out`。脚本读取 `CARGO_TARGET_DIR`（未设置时用 `.cargo-target`）来找二进制和扩展。

**怎么读这些数字**

- 加速只有约 3 倍，不是常见宣传的几十倍。原因：Rust 版为了和 Python 语义逐条对齐，用 `serde_json::Value` 动态解析（每个节点一次堆分配），没有改成按结构体的类型化反序列化；聚合里也大量用 `String` 作键。这是故意不做的调优，见页面的“还能怎么快”。
- B 与 C 几乎一样快：热点两个阶段已在 Rust，剩下的 `rank`、`serialize` 在 Python 里只占端到端的约 5%。这是“只迁热点”的收益上限的直接体现。
- 内存没有同比下降：Rust 的 `Order` 里有 5 个 `String`，每个有堆分配和 24 字节头；50 万行时 C 的 RSS 只比 B 略高、比 A 低约 11%。
- 10 万行的 RSS 差异（145 / 150 / 132 MB）在 ±20% 噪声内；独立复测里 B 曾低于 A，所以只对 50 万行的 C 比 A 低约 11% 下结论，不对 B 与 A 的方向下结论。
- 峰值 RSS 是整个子进程（预热 + 重复）的最大值，不是单次运行的增量。

**噪声说明**

- 开跑时机器 load average 是 51.5 / 80.4 / 56.9（10 核，别的任务在并行跑）。绝对耗时受影响，各变体同样受影响但程度不一定相同。每个变体内部 5 次重复的最小–最大跨度很窄（见 `results.md`），但这不代表换一台安静的机器会得到同样的比值。
- 只跑了一轮；没有做统计显著性检验，没有固定 CPU 频率，也没有隔离核。
- 同一台机器、同一份固定种子数据；换数据分布（客户数、重复率）结果会变。

## 已知限制

- 日期校验只检查字段范围（月 1–12、日 1–31），不做日历检查（如 2 月 31 日），两个版本一致即可。
- JSON 解析边角（`NaN`、超深嵌套）未对齐：Python 接受 `NaN`，serde_json 拒绝。fixture 里没有这类输入。
- 变体 B 没有在 Python 线程间并行：`load` 与 `join_aggregate` 虽然用 `py.detach` 释放了 GIL，基准只用单线程。
- 变体 C 没有多线程；用 rayon 并行解析是练习，不在本实验范围。
