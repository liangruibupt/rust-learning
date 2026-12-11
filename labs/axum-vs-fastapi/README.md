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

- Python 3.11+（实测 3.13.5），`pip install -r python/requirements.txt`
- Rust 工具链（实测 cargo/rustc 1.100.1），需要能访问 crates.io 下载依赖
- 实测环境：Apple M1 Pro，macOS，本机回环

## 运行（逐条命令，在本目录下执行）

```sh
# 1. Python 依赖（建议在你自己的虚拟环境里）
pip install -r python/requirements.txt

# 2. Rust 侧：测试、lint、release 构建
cd rust
cargo test
cargo clippy --all-targets -- -D warnings
cargo build --release
cd ..

# 3. 契约测试：依次启动 FastAPI（8101）与 axum（8102），各跑一遍 contract.py，然后停止服务
python bench/servers.py
# 预期：两行 "OK: 32 checks passed against http://127.0.0.1:810x"，以及 [fastapi] exit=0、[axum] exit=0

# 4. 压测（约 3.5 分钟）：每个场景预热 3 秒、测 8 秒、共 3 轮，取中位数
python bench/load.py --out bench/results.json
```

手动启动单个服务：

```sh
(cd python && python -m uvicorn app:app --host 127.0.0.1 --port 8101)   # FastAPI
./rust/target/release/items-api 8102                                    # axum
python tests/contract.py http://127.0.0.1:8101                          # 对某个服务跑契约测试（需刚启动的空库）
```

想把 Cargo 构建产物放到别处：设置环境变量 `CARGO_TARGET_DIR`，`bench/servers.py` 会按它找二进制。`rust/target/` 已被 `.gitignore` 忽略，用完可直接删除。

## 本次实测结果（`bench/results.json`，2026-12-11）

环境：Apple M1 Pro，macOS 26.7.3；Python 3.13.5，FastAPI 0.136.3，uvicorn 0.35.0（单进程，未用 `--workers`）；rustc 1.100.1，axum 0.8.9（release，tokio 多线程）。客户端 4 个进程，health / items 场景共 64 条 keep-alive 连接，cpu 场景共 8 条。每场景预热 3 秒 + 测量 8 秒，3 轮取中位数。

| 场景 | FastAPI rps | axum rps | FastAPI p50 / p99 (ms) | axum p50 / p99 (ms) |
|---|---|---|---|---|
| `/health` | 5,789 | 27,598 | 10.61 / 17.49 | 2.29 / 3.11 |
| POST+GET `/items` | 5,337 | 27,372 | 11.87 / 14.88 | 2.33 / 2.86 |
| `/cpu?n=3000` | 495 | 25,135 | 15.98 / 21.33 | 0.30 / 0.56 |

空闲内存（RSS，启动后未处理请求）：FastAPI 约 51 MB，axum 约 2.6 MB。压测结束时的读数是 FastAPI 约 30 MB、axum 约 9 MB。FastAPI 的结束读数比启动时还低，说明 macOS 的内存压缩让 RSS 不可靠，这两个“结束”读数不应当作内存对比的依据。

## 已知限制（解读数字前必读）

- 单机、回环，客户端与服务端同机争抢 CPU。测量时宿主机负载很高（`uptime` 显示 load average 一百以上，来自其他进程）。同一脚本早先一次运行（FastAPI 以 `--workers 1` 启动）里，FastAPI items 的三轮结果在 2,287–3,532 rps 之间摆动，所以绝对值只能当量级参考；各轮明细见 `results.json` 的 `rps_rounds`。
- 压测是闭环（固定连接数，收到响应才发下一个），延迟约等于“连接数 ÷ 吞吐”（Little 定律），不是固定到达率下的延迟。
- 客户端是 Python 写的，对 axum 很可能先成为瓶颈，axum 的真实上限可能更高。
- `/cpu` 在 FastAPI 里用普通 `def`（进入线程池，受 GIL 限制，实际只用到一个核），在 axum 里用 `spawn_blocking`（可用多核）。这是两个框架的惯用写法，但该场景对比的是“单核 vs 多核”加上“解释执行 vs 编译”，不是单纯的语言速度比。
- 只测了 CPU 密集与内存 CRUD，没有测真实数据库或网络 I/O，也没有测 FastAPI 多 worker。
- 内存只有 RSS 的两个时间点读数，不是峰值。
