# 实验 09：PyO3 加速 Python 热点（词频统计）

目标：把一个 Python 热点（词频统计）用 PyO3 + maturin 改写为 Rust 扩展，API 不变，用测试证明结果一致，再用基准脚本如实测量加速比。

## 目录

| 路径 | 内容 |
|---|---|
| `python/wordfreq_py.py` | Python 基线：`word_freq_loop`（逐字符循环）、`word_freq_re`（`re` + `Counter`，更公平的对手） |
| `rust/` | maturin 项目 `fastwords`：`word_freq(text, top_n)`；纯 Rust 核心 `word_freq_core` 带 `cargo test` |
| `tests/test_parity.py` | 三个实现的一致性测试（含边界与随机语料） |
| `bench/bench.py` | 基准：预热 + 重复，输出中位数、最小值与加速比 |
| `bench/bench_threads.py` | GIL 释放实验：串行 vs 4 线程 |

## 语义约定（三个实现必须一致）

- 词 = 连续的 ASCII 字母或数字 `[A-Za-z0-9]`；其他字符（含所有非 ASCII）都是分隔符
- 词转 ASCII 小写；按（次数降序，词升序）排序，取前 `top_n`
- `top_n == 0` 返回 `[]`；`top_n < 0` 抛 `ValueError`；`text` 不是 `str` 抛 `TypeError`
- 返回 `list[tuple[str, int]]`

## 前置条件

- Python ≥ 3.9、pytest、maturin ≥ 1.16；Rust（cargo，本次用 1.100.1）
- 建议用虚拟环境；下面以已激活的 venv 为例

## 如何运行

```bash
cd labs/pyo3-hotspot
pip install -r python/requirements.txt

# 1) Rust 单元测试（构建产物放到本目录下已被 gitignore 的目录，用完可删）
export CARGO_TARGET_DIR="$PWD/.cargo-target"
# 如 cargo 找不到 Python，可指定：export PYO3_PYTHON="$(which python)"
(cd rust && cargo test)

# 2) 构建并安装扩展（必须 --release，否则 Rust 版会慢很多）
(cd rust && maturin develop --release)

# 3) 一致性测试
python -m pytest tests -q

# 4) 基准（默认 200 万词，约 13.5 MB）
python bench/bench.py
python bench/bench_threads.py

# 5) 清理
rm -rf .cargo-target
pip uninstall -y fastwords
```

## 实测结果

测量条件：MacBook Pro，Apple M1 Pro（10 核），macOS 26.7.3，arm64；Python 3.13.5；rustc / cargo 1.100.1；pyo3 0.29；`maturin develop --release`（`opt-level=3`、`lto`）。语料为固定种子的合成近 Zipf 文本，200 万词，13.5 MB；预热 2 次，重复 7 次。结果只在这台机器上有效，请自己重跑。

`python bench/bench.py`（`top_n=10`）：

| 实现 | 中位数 (ms) | 最小值 (ms) | 相对 loop | 相对 re+Counter |
|---|---:|---:|---:|---:|
| python loop | 1845.5 | 1735.6 | 1.0x | 0.3x |
| python re+Counter | 542.7 | 476.4 | 3.4x | 1.0x |
| rust (PyO3) | 85.7 | 80.7 | 21.5x | 6.3x |

小语料（2 万词，0.1 MB，单次约 2 到 19 ms，同一脚本）：Rust 中位数 1.7 ms，re+Counter 6.9 ms，loop 18.9 ms，即相对 re+Counter 约 4.1x。

`python bench/bench_threads.py`（语料切 4 份，每份约 3.4 MB，重复 5 次）：

| 实现 | 串行 (ms) | 4 线程 (ms) | 加速 |
|---|---:|---:|---:|
| python re+Counter | 484.2 | 491.8 | 0.98x |
| rust (PyO3) | 84.8 | 22.9 | 3.70x |

验证结果：`cargo test` 5 项通过；`python -m pytest tests -q` 22 项通过。

## 踩坑与解读

1. **基线选错，加速比会失真**：对逐字符循环是 21.5x，对已用 C 实现正则与 `Counter` 的写法只有 6.3x。迁移前先把 Python 优化到“便宜办法的极限”再比。
2. **GIL**：Rust 函数默认仍持有 GIL。本实验在计算处用 `py.detach(...)` 释放 GIL，所以 4 线程拿到 3.70x；纯 Python 版线程几乎没加速（0.98x）。释放 GIL 的闭包里不能碰 Python 对象。
3. **跨边界拷贝**：`&str` 参数借用 Python 字符串的 UTF-8 缓存，一般不拷贝正文（首次访问非 ASCII 字符串时 CPython 可能要生成 UTF-8 缓存）；返回 `Vec<(String, u64)>` 会为每个元素创建新的 Python 对象。所以我们只返回 `top_n` 条，而不是整张词表。若返回全部词表，转换成本会明显上升。
4. **小输入加速有限**：每次调用有固定的参数解析与返回转换开销。输入很小、或调用很频繁时，应批量传入，或干脆不迁。
5. **语义陷阱**：Python 的 `str.lower()` / `isalnum()` 是 Unicode 感知的（例如开尔文符号 U+212A 会小写成 `k`），Rust 对应方法行为不同。本实验把词限定为 ASCII 来避免差异，并用测试固化；真实项目要先把语义写清楚再迁。
6. **Debug 构建很慢**：`maturin develop` 不加 `--release` 得到的是未优化版本，不能用来做基准。
7. **没有验证的部分**：只在一台 Apple Silicon Mac 上、单一 Python 版本下运行；未测内存占用；含孤立代理字符（lone surrogate）的 Python 字符串在 Rust 版会抛 `UnicodeEncodeError`，基线不会，这是已知差异，未写入一致性测试。

## 已知限制

- 示例只做 ASCII 分词，不是生产级分词器
- 语料为合成数据，真实文本的词长与分布不同，数字会变
