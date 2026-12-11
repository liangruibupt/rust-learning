# Rust 学习课程

面向 Java / Python 工程师的中文 Rust 课程：基础、进阶，以及把 Python 热点渐进迁移到 Rust 的三个实验。

纯静态页面，不依赖任何外部 CDN。克隆后可直接用浏览器打开 `index.html`。

## 课程目录

| 级别 | 页面 | 你会学到 | 状态 |
|---|---|---|---|
| — | [index.html](index.html) | 学习路线图 | 占位 |
| 基础班 | [01 为什么学 Rust](01-basics-why-rust.html) | 定位、工具链、cargo、Hello World | 待写 |
| 基础班 | [02 所有权、借用与生命周期](02-basics-ownership.html) | 所有权三规则、借用、生命周期 | 待写 |
| 基础班 | [03 类型系统与错误处理](03-basics-types-errors.html) | struct / enum / trait / 泛型 / Result / Option | 待写 |
| 基础班 | [04 Rust vs Java vs Python](04-basics-vs-java-python.html) | 内存模型、类型系统、并发、性能、生态、学习曲线 | 待写 |
| 进阶班 | [05 并发与异步](05-advanced-concurrency-async.html) | 线程、Send/Sync、tokio，对比 GIL 与 JVM 线程 | 待写 |
| 进阶班 | [06 trait、智能指针与宏](06-advanced-traits-smartptr-macros.html) | trait 对象、智能指针、迭代器、宏、unsafe | 待写 |
| 进阶班 | [07 工程化](07-advanced-engineering.html) | workspace、测试、clippy/fmt、benchmark、FFI、发布 | 待写 |
| 落地班 | [08 迁移策略](08-practice-migration-strategy.html) | Python→Rust 决策、热点识别、PyO3/maturin、渐进路线 | 待写 |
| 落地班 | [09 实操：PyO3 热点加速](09-lab-pyo3-hotspot.html) | 代码见 [labs/pyo3-hotspot](labs/pyo3-hotspot) | 待写 |
| 落地班 | [10 实操：CLI 重写](10-lab-cli-rewrite.html) | 代码见 [labs/py-to-rust-cli](labs/py-to-rust-cli) | 待写 |
| 落地班 | [11 实操：Axum vs FastAPI](11-lab-service-axum-vs-fastapi.html) | 代码见 [labs/axum-vs-fastapi](labs/axum-vs-fastapi) | 待写 |

写作约定与每页学习目标见 [COURSE_PLAN.md](COURSE_PLAN.md)，页面骨架见 [TEMPLATE.html](TEMPLATE.html)。

## 本地预览

```bash
python3 -m http.server 8000 --bind 127.0.0.1
# 打开 http://127.0.0.1:8000
```

## License

[MIT](LICENSE)
