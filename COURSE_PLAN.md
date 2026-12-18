# Rust 学习课程：写作计划与页面约定

面向已有 Java / Python 经验的工程师。纯静态 HTML，不依赖任何外部 CDN，离线可读。14 页（基础班 5、进阶班 3、落地班 6、延伸 1）加 4 个实验目录，由多位并行写手各负责若干页；**每页只归一位写手**，写手只改自己名下的文件。

## 1. 所有权规则（并行写作不冲突）

- 不得修改共享文件：`assets/style.css`、`assets/common.js`、`index.html`、`README.md`、`TEMPLATE.html`、`COURSE_PLAN.md`。缺样式时，在自己页面的 `<style>` 里写，类名加页面前缀（如 `.p05-lane`）；页面脚本放在 `common.js` 之后的内联 `<script>`，函数名同样加前缀。
- `index.html`、`README.md`、`COURSE_PLAN.md` 由最后的整合者统一更新。
- 实操页（09/10/11/13）同时拥有各自的 `labs/<目录>/`，其他人不碰。
- 导航、上一页/下一页由 `common.js` 的 `PAGES` 数组按文件名自动生成，页面里不要手写。文件名必须与下表完全一致，新增页面要同步加进 `PAGES`。
- 不写任何云账号标识、内部团队名、内部系统名。示例用公开 crate、公开数据。

## 2. HTML 约定（以 `TEMPLATE.html` 为准，复制后改）

| 项 | 约定 |
|---|---|
| 骨架 | `<html lang="zh-CN">`，`<main>` 内按顺序：徽章 → `h1` → `p.lead` → 学习目标卡片 → `h2` 编号小节 → 小测验 → 练习 → 小结 |
| 头部 | `<link rel="stylesheet" href="assets/style.css">`；尾部 `<script src="assets/common.js"></script>`，只此一个外部引用 |
| 级别徽章 | `<span class="badge lv-basic">基础班 · NN</span>`；进阶班 `lv-adv`，落地班 `lv-prac` |
| 标题 | `h1` 一个；小节 `h2` 以 `1.` `2.` 编号；小标题 `h3` |
| 提示块 | `div.tip`（技巧）、`div.note`（注意/坑）、`div.card`（成块内容）、`div.grid.g2/g3` |
| 代码块 | `<pre><code>…</code></pre>`，`<` `>` `&` 必须转义；复制按钮由 JS 自动加，不要手写 |
| 三语对照 | `div.codetabs` > `div.tabbar` 内三个 `button.btn[data-lang=java\|python\|rust]` + 三个 `div.tabpane[data-lang]`，顺序固定 Java、Python、Rust；末尾可加 `div.cap` 说明。三段代码做同一件事 |
| 小测验 | `div.quiz[data-answer=<0起的正确选项下标>]`：`<b>` 题干 + 若干 `button.btn.opt[type=button]` + `div.qe` 解析。每页至少 2 题 |
| 练习 | `details.exercise` > `summary` + 题目 + 内层 `details`（参考答案）。每页至少 1 个 |
| 表格 | 普通 `<table>`，首行 `th` |
| 交互 | 可选。纯原生 JS，尊重 `prefers-reduced-motion`（不依赖动画才能理解内容） |
| 语言 | 正文中文，术语首次出现写 `中文（English）`；代码注释用中文；代码必须能编译/运行，Rust 示例用 edition 2021 |
| 事实 | 对比数据（性能、内存）要么自己给出可复现代码，要么注明来源与日期；不能验证的写“经验值，仅供参考” |
| 页面结尾 | 小结（3 条以内）+ “下一步”一句话指向下一页 |

## 3. 页面清单与学习目标

状态：全部 **已完成**（14 页与 4 个实验）。

### 基础班

**01-basics-why-rust.html**：定位、工具链、cargo、Hello World
- 说清 Rust 解决的问题（无 GC 的内存安全、零成本抽象）和适用/不适用场景
- 安装 rustup，认识 rustc、cargo、rustfmt、clippy 的分工
- 用 cargo 新建、构建、运行、测试一个项目，读懂 `Cargo.toml`
- 读懂 Hello World 与 `println!` 宏、变量默认不可变、`mut`
- 与 Java 的 Maven/Gradle、Python 的 pip/venv 做一次工具链对照

**02-basics-ownership.html**：所有权 / 借用 / 生命周期
- 复述三条所有权规则，区分 move 与 Copy
- 区分 `&T` 与 `&mut T`，说出“同一时刻要么多读要么一写”的原因
- 读懂常见借用检查报错并改对
- 理解生命周期标注 `'a` 表达的是引用间的关系，会写简单函数签名
- 对照 Java 引用/GC 和 Python 引用计数，说明 Rust 为什么不需要 GC

**03-basics-types-errors.html**：struct / enum / trait / 泛型 / Result / Option / 错误处理
- 定义 struct 与 impl，使用 enum 与 `match` 做穷尽匹配
- 用 trait 定义共享行为，写带 trait bound 的泛型函数
- 用 `Option` 取代 null，用 `Result` 与 `?` 处理错误
- 区分 panic 与可恢复错误，会用 `thiserror` / `anyhow` 的基本场景
- 对照 Java 异常与 Python 异常，说明显式错误传播的取舍

**03b-basics-std-toolbox.html**：标准库工具箱（补齐 03 与 04 之间的日常语言特性）
- 区分 `String` 与 `&str`，知道切片按字节而不是按字符
- 使用 `Vec`、`HashMap` 与 entry API，区分 panic 与返回 `Option` 的访问
- 区分闭包的 `Fn` / `FnMut` / `FnOnce`，知道 `move` 的作用
- 用 `mod` / `pub` / `pub(crate)` / `use` 组织代码并控制可见性
- 实现 `From` / `Display` / `Default`，认识 `AsRef` 与 `Cow`；用 `Drop` 理解 RAII；会写 `let else`、守卫与 `@` 绑定

**04-basics-vs-java-python.html**：Rust vs Java vs Python 对比
- 内存模型：所有权 vs GC vs 引用计数 + GC，各自的延迟与内存特征
- 类型系统：静态强类型、泛型实现方式、空值处理的差异
- 并发：数据竞争在编译期、JVM 线程、GIL 各自的含义（细节留给 05）
- 性能与生态：典型场景的量级差异（附可复现来源），crates.io 与 Maven/PyPI 对比
- 学习曲线与选型：给出“何时选哪个”的决策表

### 进阶班

**05-advanced-concurrency-async.html**：线程、Send/Sync、tokio、对比 GIL/JVM 线程
- 用 `std::thread`、`mpsc`、`Arc<Mutex<T>>` 写安全的多线程代码
- 说明 `Send` / `Sync` 如何让数据竞争无法通过编译
- 理解 async/await 与 Future 的惰性，用 tokio 写并发 IO
- 区分 CPU 密集（线程/rayon）与 IO 密集（async），避开阻塞 runtime
- 对照 Python GIL 与 asyncio、JVM 线程与虚拟线程

**06-advanced-traits-smartptr-macros.html**：trait 对象、智能指针、迭代器、宏、unsafe
- 区分静态分发（泛型）与动态分发（`dyn Trait`），知道对象安全
- 使用 `Box`、`Rc`、`Arc`、`RefCell`，说清各自的使用场景
- 用迭代器适配器写出零成本的数据管道，对照 Java Stream、Python 生成器
- 写简单的 `macro_rules!`，认识 derive 与过程宏
- 说明 `unsafe` 的边界与“安全抽象封装”的原则

**07-advanced-engineering.html**：workspace、测试、clippy/fmt、benchmark、FFI、发布
- 组织 cargo workspace、feature、模块与可见性
- 写单元测试、集成测试、doctest
- 在 CI 中使用 `cargo fmt --check` 与 `cargo clippy -D warnings`
- 用 criterion 做基准测试，避免常见测量错误
- 通过 `extern "C"` 做 FFI，并了解发布到 crates.io 的流程

### 落地班

**08-practice-migration-strategy.html**：Python→Rust 迁移决策、热点识别、PyO3/maturin、渐进迁移路线
- 给出“该不该迁”的决策清单（收益、成本、团队能力、风险）
- 用 profiler（cProfile、py-spy 等）定位热点，量化可获收益
- 说明 PyO3 + maturin 的工作方式与替代方案（cffi、Cython、纯服务拆分）
- 设计渐进路线：热点函数 → 模块 → CLI/服务，每步带回滚点
- 列出团队培训、代码评审、CI 与发布的落地注意事项

**09-lab-pyo3-hotspot.html**（实验目录 `labs/pyo3-hotspot/`）
- 先写 Python 基线并 profile，确定热点
- 用 PyO3 + maturin 写 Rust 扩展并在 Python 中调用
- 用测试保证两个实现结果一致
- 用基准脚本对比并解释加速比（含数据拷贝、GIL 释放的影响）

**10-lab-cli-rewrite.html**（实验目录 `labs/py-to-rust-cli/`）
- 选一个小而真实的 Python CLI 作为基线
- 用 clap + serde 重写，保持命令行接口一致
- 用同一组样例做行为对比测试
- 对比启动时间、吞吐、二进制分发的差异

**11-lab-service-axum-vs-fastapi.html**（实验目录 `labs/axum-vs-fastapi/`）
- 实现同一组 HTTP 接口：FastAPI 基线与 Axum 版本
- 用同一套测试验证两者行为一致
- 用压测脚本比较吞吐、延迟分位与内存，说明测量条件
- 总结何时值得为服务层迁移，何时不值得

### 落地班（续）

**12-practice-complex-project-assessment.html**：复杂项目迁移评估
- 区分公开迁移案例中的重写、渐进、扩展三种方式，区分厂商自报数字与可独立验证数字
- 用 8 个维度、1–5 分的量表给项目打分，得到难度档位
- 按档位选择：不迁移 / 热点扩展 / 绞杀者渐进 / 整体重写
- 用启发式公式粗估工作量区间，并知道它只能做讨论起点

**13-lab-complex-benchmark.html**（实验目录 `labs/complex-bench/`）
- 同一条订单数据管道做纯 Python、Python+Rust 扩展、纯 Rust 三个变体，输出逐字节一致
- 测端到端、分阶段耗时与峰值内存，说明测量条件与噪声
- 记录迁移工作量与摩擦点，总结哪些 Python 特性难移植

### 延伸

**14-advanced-reading.html**：进阶阅读（无小测验与练习，是阅读清单）
- 官方与权威资料：The Book、Rust by Example、rustlings、std、Cargo Book、API Guidelines
- 课程只讲了入口的主题：async 原理、unsafe 与 Miri、过程宏、语言细则
- 课程有意不覆盖的主题：tracing、proptest、cargo-audit / deny、no_std、WebAssembly
- 所有外部链接在写入前逐个确认可访问

## 4. 实验目录规范（labs/*）

每个实验目录由对应实操页的写手独占（`pyo3-hotspot`、`py-to-rust-cli`、`axum-vs-fastapi`、`complex-bench`），必须包含：

| 内容 | 要求 |
|---|---|
| `python/` | Python 基线实现，含 `requirements.txt` |
| `rust/` | Rust 版本（Cargo 项目，`pyo3-hotspot` 为 maturin 项目） |
| `tests/` | 两个版本共用的行为一致性测试（样例输入输出） |
| `bench/` | 基准脚本，输出可比较的数字；脚本头部写明测量条件 |
| `README.md` | 目标、前置条件、**如何运行**（逐条命令）、预期输出、已知限制 |

Rust 相关命令需要本地有 cargo；在没有 cargo 的机器上写手要在 README 中标明“未在本机运行”，不能声称已验证。

## 5. 工具链与验证环境

| 工具 | 版本（验证时） |
|---|---|
| cargo / rustc | 1.100.1，用户级 rustup 安装 |
| Python | 3.13.5 |
| maturin | ≥ 1.16（实验 09、13 使用） |

所有实验的数字都来自一台 Apple M1 Pro 的单次实测，不是通用结论。各实验 README 写明了测量条件与已知限制。

## 6. 本地预览

```bash
python3 -m http.server 8000 --bind 127.0.0.1
# 打开 http://127.0.0.1:8000 ，用完后 Ctrl+C 停止
```
