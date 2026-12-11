# 实验 11：同一个 JSON 服务，FastAPI vs axum

目标：用 FastAPI 与 axum（tokio + serde）实现**同一份接口契约**，用同一个黑盒测试脚本验证两者行为一致，再用压测脚本测量并解释差距。配套页面：`../../11-lab-service-axum-vs-fastapi.html`。

## 接口契约

| 方法与路径 | 成功 | 失败 |
|---|---|---|
| `GET /health` | 200 `{"status":"ok"}` | |
| `POST /items`，体 `{"name":非空字符串,"price":非负整数}` | 201 `{"id","name","price"}`，id 从 1 递增且不复用 | 400 `{"error":"invalid"}` |
| `GET /items` | 200 数组，按 id 升序 | |
| `GET /items/{id}` | 200 | 404 `{"error":"not found"}`（id 非数字也是 404） |
| `PUT /items/{id}`，体同 POST | 200 更新后的对象 | 体非法 400（先于 404 检查）；id 不存在 404 |
| `DELETE /items/{id}` | 204 无体 | 404 |
| `GET /cpu?n=N`，1 ≤ N ≤ 1000000 | 200 `{"n":N,"primes":[2,N) 内素数个数}`（试除法） | 400 |

数据只存在内存中，进程重启即清空。两个服务都只绑定 `127.0.0.1`。

## 目录

```
python/    FastAPI 实现（app.py）与 requirements.txt
rust/      axum 实现（src/lib.rs、src/main.rs），tests/api.rs 为 Rust 侧集成测试
tests/     contract.py：两个服务共用的黑盒契约测试（只用标准库）
bench/     servers.py（启停服务）、load.py（压测）、results.json（本次实测原始数据）
```

## 前置条件

- Python 3.11+（实测 3.13.5），`pip install -r python/requirements.txt -r python/requirements-std.txt`（后者装 uvloop + httptools，压测的 fastapi-std 配置需要）；版本已固定为实测所用版本
- Rust 工具链（实测 cargo/rustc 1.100.1），需要能访问 crates.io 下载依赖
- 实测环境：Apple M1 Pro，macOS 26.7.3；Python 3.13.5，FastAPI 0.136.3，uvicorn 0.35.0；rustc 1.100.1，axum 0.8.9（release，tokio 多线程）。客户端 4 个进程，health / items 场景共 64 条 keep-alive 连接，cpu 场景共 8 条。每场景预热 3 秒 + 测量 8 秒，3 轮取中位数。三种配置在同一次 `load.py` 运行里依次测得。

三种服务配置：

- **fastapi（纯 Python）**：uvicorn 单进程、单 worker，`--loop asyncio --http h11`，没有 uvloop，没有 httptools。
- **fastapi-std**：同样的单进程、单 worker 与同样的应用代码，`--loop uvloop --http httptools`（uvloop 0.24.0、httptools 0.9.0，即 `uvicorn[standard]` 的快路径）。
- **axum**：release 构建，tokio 多线程。

两种 FastAPI 配置都显式传 `--loop/--http`，因为装了 uvloop/httptools 之后 uvicorn 默认会自动启用它们，不写就分不清在测哪一种。

| 场景 | fastapi rps | fastapi-std rps | axum rps | p50 / p99 (ms) fastapi | fastapi-std | axum |
|---|---|---|---|---|---|---|
| `/health` | 5,566 | 10,020 | 27,683 | 10.80 / 23.28 | 6.14 / 12.57 | 2.29 / 2.92 |
| POST+GET `/items` | 4,896 | 7,283 | 27,536 | 12.61 / 21.81 | 7.69 / 31.00 | 2.30 / 2.88 |
| `/cpu?n=3000` | 526 | 571 | 24,287 | 15.07 / 20.29 | 13.56 / 21.29 | 0.31 / 0.67 |

各轮 rps 明细：fastapi-std items 为 8,135 / 7,283 / 6,516（波动大），其余见 `results.json` 的 `rps_rounds`。所有场景错误数为 0。

读法：uvloop + httptools 让 FastAPI 的 health 提高约 1.8 倍、items 约 1.5 倍；cpu 场景基本不变（571 对 526，在噪声范围内），因为时间花在 GIL 下的 Python 循环里。所以 axum 与 FastAPI 的差距取决于拿哪种配置比：health 约 2.8 倍（对 fastapi-std）到 5.0 倍（对纯 Python），items 约 3.8 到 5.6 倍，cpu 约 43 到 46 倍。这些是单机、同机客户端、无 I/O 等待下的数字，不是对两个框架的一般性结论。

空闲内存（RSS，启动后未处理请求）：fastapi 约 51 MB，fastapi-std 约 54 MB，axum 约 2.6 MB。压测结束时的读数是 fastapi 约 30 MB、fastapi-std 约 65 MB、axum 约 4 MB。FastAPI 的结束读数比启动时还低，说明 macOS 的内存压缩让 RSS 不可靠，这两个“结束”读数不应当作内存对比的依据。

## 已知限制（解读数字前必读）

- 单机、回环，客户端与服务端同机争抢 CPU。测量时宿主机负载较高（`uptime` 显示 load average 约 25–45，来自其他进程）。同一脚本早先一次运行（FastAPI 以 `--workers 1` 启动）里，FastAPI items 的三轮结果在 2,287–3,532 rps 之间摆动，所以绝对值只能当量级参考；各轮明细见 `results.json` 的 `rps_rounds`。
- 压测是闭环（固定连接数，收到响应才发下一个），延迟约等于“连接数 ÷ 吞吐”（Little 定律），不是固定到达率下的延迟。
- 客户端是 Python 写的，对 axum 很可能先成为瓶颈，axum 的真实上限可能更高。
- `/cpu` 在 FastAPI 里用普通 `def`（进入线程池，受 GIL 限制，实际只用到一个核），在 axum 里用 `spawn_blocking`（可用多核）。这是两个框架的惯用写法，但该场景对比的是“单核 vs 多核”加上“解释执行 vs 编译”，不是单纯的语言速度比。
- 只测了 CPU 密集与内存 CRUD，没有测真实数据库或网络 I/O，也没有测 FastAPI 多 worker。
- 与上一版 README 相比，本次重跑了全部三种配置，所以纯 Python FastAPI 的数字（5,566 / 4,896 / 526）与旧版（5,789 / 5,337 / 495）略有不同，属于噪声。
- 内存只有 RSS 的两个时间点读数，不是峰值。
