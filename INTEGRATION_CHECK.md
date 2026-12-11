# 整合检查结果

检查脚本（一次性，已删除）覆盖：`index.html`、README.md、13 个课程页、4 个实验 README 里每个 `href` / `src` 是否指向存在的本地文件与锚点；`assets/common.js` 的 `PAGES` 链是否为 index → 01 … 13；是否存在外部 CDN 引用；是否含账号 ID、ARN、内部名称等字样。

## 已修复

| 文件 | 问题 | 处理 |
|---|---|---|
| `assets/common.js` | `PAGES` 只列到 11，页 12、13 没有侧边导航，11 的“下一页”缺失，12 / 13 没有上一页/下一页 | 加入 12、13 两项（整合任务内唯一一次改动 `assets/`）。修复后链为 index → 01 → … → 13，无断点 |

## 在非本人负责文件中发现的问题（未修改）

| 文件 | 问题 |
|---|---|
| `TOOLCHAIN.md`（未跟踪） | 第 8 行出现内部工具名“Kiro Crew”。该文件是工具链安装记录，未提交；发布前应删除或不要加入仓库 |
| `SNIPPET_CHECK.md`（未跟踪） | 属于另一位 worker 的片段检查记录，未提交；发布前确认是否保留 |
| `02-basics-ownership.html`、`05-advanced-concurrency-async.html` | 工作区有另一位 worker 未提交的改动，本次整合未触碰；它们提交前，页面内容以工作区版本为准 |
| `09-lab-pyo3-hotspot.html` | `<title>` 为“09 实验：…”，其余实操页与侧边导航用“实操：…”，措辞不一致（不影响功能） |
| `04-basics-vs-java-python.html`、`08-practice-migration-strategy.html` | 含外部 `<a href="https://…">` 参考链接（Benchmarks Game、JEP 444、PEP 703、Pydantic、Ruff、Polars、crates.io、PyPI、Stack Overflow 调查、py-spy、PyO3、maturin、Python 文档）。都是可点击的引用，不是 CDN 资源，页面离线时只是点不开。仅记录，不算缺陷 |

## 通过的检查

| 检查项 | 结果 |
|---|---|
| 内部 `href` / `src` 与锚点（index、README、13 页、4 个实验 README） | 全部可解析到本地文件或锚点，无缺失 |
| 页面资源引用 | 每页只引用 `assets/style.css` 与 `assets/common.js`，无外部 CSS/JS/字体/图片 |
| 页面尾部手写 pager | 无，全部由 `common.js` 生成 |
| 云账号 ID、ARN、`amazon.com` 邮箱、内部系统名（课程页、README、COURSE_PLAN、实验 README、assets） | 未发现（仅上面 `TOOLCHAIN.md` 一处） |
| 页面徽章编号 01–13 与级别（基础 1–4、进阶 5–7、落地 8–13） | 与 `PAGES` 一致 |
