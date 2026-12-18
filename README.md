# Rust 学习课程

面向 Java / Python 工程师的中文 Rust 课程：基础、进阶，以及把 Python 热点和中等规模项目渐进迁移到 Rust 的实验与评估。共 14 页、4 个可运行实验，页面带可点击的交互组件和小测验。

**在线阅读：[liangruibupt.github.io/rust-learning](https://liangruibupt.github.io/rust-learning/)**

纯静态页面，不依赖任何外部 CDN。也可以克隆后用浏览器直接打开 `index.html`。

## 课程目录

| 级别 | 页面 | 你会学到 | 交互组件 |
|---|---|---|---|
| — | [index.html](index.html) | 学习路线图、实验入口、学习路径建议 | |
| 基础班 | [01 为什么学 Rust](01-basics-why-rust.html) | Rust 解决的问题与适用场景、rustup 与各组件分工、cargo 新建/运行/测试、与 Maven/Gradle、pip/venv 的工具链对照 | 场景适用性点选、工具链对照切换（Java/Python/Rust）、小测验、练习 |
| 基础班 | [02 所有权、借用与生命周期](02-basics-ownership.html) | 三条所有权规则与 move、`&T` 与 `&mut T`、常见借用报错的修法、生命周期标注、为什么不需要 GC | 借用检查模拟器、三语对照、小测验、练习 |
| 基础班 | [03 类型系统与错误处理](03-basics-types-errors.html) | struct / impl、enum 与 match、trait 与泛型、Option、Result 与 `?`、panic 与可恢复错误、与 Java/Python 异常对照 | `parse::<i32>()` 输入试验、三语对照、小测验、练习 |
| 基础班 | [03B 标准库工具箱](03b-basics-std-toolbox.html) | `String` 与 `&str`、`Vec`/`HashMap` 与 entry API、闭包与 `Fn`/`FnMut`/`FnOnce`、模块与可见性、`From`/`Display`/`Default`/`AsRef`、`Drop` 与 RAII、`let else` 与模式守卫 | 三语对照（词频统计）、小测验、练习 |
| 基础班 | [04 Rust vs Java vs Python](04-basics-vs-java-python.html) | 内存模型、类型系统与泛型实现、并发中数据竞争的拦截位置、性能与生态、学习曲线与选型 | 生态对比筛选表、选型助手、三语对照、小测验、练习 |
| 进阶班 | [05 并发与异步](05-advanced-concurrency-async.html) | `thread::spawn` 与 move、`mpsc` 与 `Arc<Mutex<T>>`、Send/Sync、async/await 与 tokio、不要阻塞 runtime、与 GIL 和 JVM 线程对照 | Send/Sync 类型点选、线程 vs async 时间线模拟（可调 N、CPU、IO、核数）、三语对照、小测验、练习 |
| 进阶班 | [06 trait 对象、智能指针、迭代器、宏与 unsafe](06-advanced-traits-smartptr-macros.html) | 静态与动态分发、`Box`/`Rc`/`Arc`/`RefCell`、惰性迭代器、`macro_rules!` 与 derive、unsafe 的边界 | trait 对象虚表逐步演示（SVG）、智能指针选择器、惰性迭代器逐步驱动、三语对照、小测验、练习 |
| 进阶班 | [07 工程化](07-advanced-engineering.html) | workspace 与 feature、单元/集成/doctest、rustfmt 与 clippy 门禁、criterion、`extern "C"` FFI、发布到 crates.io | 项目文件树点选、CI 状态模拟（`fmt`/`clippy`/`test`）、三语对照、小测验、练习 |
| 落地班 | [08 迁移策略](08-practice-migration-strategy.html) | 该不该迁的决策清单、profiler 找热点、PyO3 + maturin 与替代方案、带回滚点的渐进路线、团队与工程落地 | 决策向导与风险计分卡、Amdahl 热点收益估算表、小测验、练习 |
| 落地班 | [09 实操：PyO3 热点加速](09-lab-pyo3-hotspot.html) | 基线与热点、写 Rust 扩展、构建与一致性测试、基准、GIL 与拷贝的坑（代码见 [labs/pyo3-hotspot](labs/pyo3-hotspot)） | 实测读数表、小测验、练习 |
| 落地班 | [10 实操：CLI 重写](10-lab-cli-rewrite.html) | Python CLI 基线、clap + serde 重写、惯用法对照表、golden file 一致性测试、只引用实测数字的计时（代码见 [labs/py-to-rust-cli](labs/py-to-rust-cli)） | 三语对照切换、小测验、练习 |
| 落地班 | [11 实操：Axum vs FastAPI](11-lab-service-axum-vs-fastapi.html) | 先写接口契约、两个实现并排、同一套测试、压测怎么测才不自欺、差距何时重要（代码见 [labs/axum-vs-fastapi](labs/axum-vs-fastapi)） | 实测吞吐条形图、“请求耗时拆分”收益估算器（总耗时、I/O 占比、CPU 加速倍数）、三语对照、小测验、练习 |
| 落地班 | [12 复杂项目迁移评估](12-practice-complex-project-assessment.html) | 公开迁移案例（区分厂商自报与可验证数字）、8 维度 1–5 分的难度评分、按档位选策略、假设服务的评估示例 | 案例按策略筛选、评分卡与档位条、工作量区间计算器、示例加载与重置、小测验、练习 |
| 落地班 | [13 实操：中等复杂度项目的迁移与基准](13-lab-complex-benchmark.html) | 三变体订单数据管道、PyO3 边界不要逐条转换、如何运行、实测结果与工作量复盘、经验教训（代码见 [labs/complex-bench](labs/complex-bench)） | 由内嵌 `results.json` 绘制的 SVG 图（端到端耗时、分阶段、吞吐、峰值内存）与数据表、三语对照、小测验、练习 |
| 延伸 | [14 进阶阅读](14-advanced-reading.html) | 官方与权威资料、课程只讲了入口的主题（async 原理、unsafe、过程宏）、课程有意不覆盖的方向（tracing、proptest、cargo-audit/deny、no_std、WebAssembly）、三阶段学习路线 | 阅读清单，无测验 |

写作约定与每页学习目标见 [COURSE_PLAN.md](COURSE_PLAN.md)，页面骨架见 [TEMPLATE.html](TEMPLATE.html)。

## 实验

四个实验都包含 Python 基线、Rust 版本、两个版本共用的一致性测试和基准脚本。下面的数字复制自各实验 README，均为**单机一次实测**，不是通用结论。

| 实验 | 内容 | 实测要点 |
|---|---|---|
| [pyo3-hotspot](labs/pyo3-hotspot) | 词频统计，PyO3 + maturin | 200 万词 / 13.5 MB：Python 循环 1845.5 ms，`re`+`Counter` 542.7 ms，Rust 85.7 ms（中位数），相对循环 21.5x、相对 `re`+`Counter` 6.3x。4 线程释放 GIL：Rust 3.70x，纯 Python 0.98x |
| [py-to-rust-cli](labs/py-to-rust-cli) | `logstat` CLI，clap + serde | 启动（20 行文件，50 次）中位数 7.3x；吞吐（100 万行，48.9 MB）中位数 6.8x（Python 1.7066 s，Rust 0.2509 s）；Rust 二进制 0.68 MB |
| [axum-vs-fastapi](labs/axum-vs-fastapi) | 同一份 JSON 接口契约 | `/health` 5,789 vs 27,598 rps；`POST+GET /items` 5,337 vs 27,372 rps；`/cpu?n=3000` 495 vs 25,135 rps（FastAPI vs axum，单 uvicorn 进程） |
| [complex-bench](labs/complex-bench) | 订单数据管道，三变体 | 端到端相对纯 Python：Python+Rust 3.12x 到 3.48x，纯 Rust 3.18x 到 3.61x（1 万 / 10 万 / 50 万行）。50 万行：A 5.104 s、B 1.636 s、C 1.605 s；峰值 RSS 621 / 517 / 554 MB |

每个实验的测量条件和限制：

- **pyo3-hotspot**：MacBook Pro（Apple M1 Pro，10 核），Python 3.13.5，rustc 1.100.1，pyo3 0.29，`maturin develop --release`。语料为固定种子的合成近 Zipf 文本，预热 2 次、重复 7 次。基线选错会让加速比失真（对循环 21.5x，对更公平的 `re`+`Counter` 只有 6.3x）。只在一台 Apple Silicon Mac、单一 Python 版本下运行，未测内存。
- **py-to-rust-cli**：Apple Silicon Mac（10 逻辑核），Python 3.13.5，rustc 1.100.1，测量时机器并非空闲。只测整进程墙钟时间，没有统计显著性检验。两个版本只保证合法用法下输出一致。
- **axum-vs-fastapi**：Apple M1 Pro，Python 3.13.5，FastAPI 0.136.3，uvicorn 0.35.0（单进程），axum 0.8.9。客户端与服务端同机、回环；宿主机负载很高（load average 一百以上），FastAPI items 在早先一次运行中三轮在 2,287–3,532 rps 之间摆动，绝对值只能当量级参考。客户端是 Python 写的，可能先成为 axum 的瓶颈。`/cpu` 对比的是单核对多核加解释执行对编译，不是纯语言速度。内存读数不可靠，未作为结论。
- **complex-bench**：Apple M1 Pro，Python 3.13.5，rustc 1.100.1，release 构建，预热 1 次、计时 5 次取中位数。开跑时 load average 为 51 / 80 / 57，只跑了一轮。加速只有约 3 倍，原因是 Rust 版为对齐语义用 `serde_json::Value` 动态解析，故意没有调优；峰值 RSS 是整个子进程的最大值。

运行命令见各实验的 `README.md`。

## 前置条件

- **Rust 工具链**：用 [rustup](https://rustup.rs/) 在用户目录安装（本课程实验用 cargo / rustc 1.100.1 验证）。
- **Python 3.9+**，建议新建虚拟环境：`python3 -m venv .venv && source .venv/bin/activate`。实验在 3.13.5 上验证。
- **maturin**（≥ 1.16）与 pytest：`pip install maturin pytest`。实验 09 和 13 需要。
- 实验 11 需要 `pip install -r labs/axum-vs-fastapi/python/requirements.txt`。
- 首次 `cargo build` 需要联网下载 crates。构建产物目录（`target/`、`.cargo-target/`）已被 `.gitignore` 忽略，用完可删。

读课程页本身不需要以上任何东西。

## 本地预览

```bash
python3 -m http.server 8000 --bind 127.0.0.1
# 打开 http://127.0.0.1:8000 ，用完后 Ctrl+C 停止
```

## 说明

- **数据时效**：页面中的第三方资料与案例整理于 2026-12，公开案例的性能与成本数字是各公司或项目方自己发布的，本仓库没有复测，视为未独立验证。工具与 crate 版本变化很快，落地前请以官方文档为准。
- **本仓库的数字都是单机测量**：每个数字都在一台机器上、一份固定数据上、一次运行得到，并非通用结论。换机器、换数据分布、换版本都会变，请自己重跑实验。
- 页面里标为“经验值，仅供参考”的内容是作者判断，不是基准测试结论。
- 页面 12 的难度评分与工作量计算器使用作者设定的假设，不来自调研，只用来讨论数量级。

## 发布

仓库是纯静态站点，没有构建步骤。在 GitHub 仓库的 Settings → Pages 中选择 `main` 分支、根目录 `/` 即可发布，页面地址见上方“在线阅读”。推送前先在本地预览确认页面正常，并确认实验产物（`target/`、`.cargo-target/`、`bench/data/`）没有被提交。

## 验证环境

verified on：rustc 1.100.1，Python 3.13.5，Apple M1 Pro。

## License

[MIT](LICENSE)
