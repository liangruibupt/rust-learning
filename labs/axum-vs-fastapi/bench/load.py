"""压测脚本：自带的轻量客户端，对 FastAPI 与 axum 各跑同样的场景。

测量条件（务必随结果一并引用）：
- 单机、127.0.0.1 回环，客户端与服务端抢同一台机器的 CPU，结果有噪声。
- 客户端是多进程 asyncio + 原生 socket 的 HTTP/1.1 keep-alive 客户端，
  本身是 Python，对 axum 可能先成为瓶颈（见 README 的“已知限制”）。
- 每个场景先预热 WARMUP 秒（不计入），再测 DURATION 秒；重复 ROUNDS 轮，报告每轮中位数。
- FastAPI：uvicorn 单进程，两种配置：fastapi（asyncio + h11）与 fastapi-std（uvloop + httptools）；axum：release 构建，tokio 多线程（默认核数）。
用法：python bench/load.py [--duration 8 --warmup 3 --rounds 3 --out results.json]
"""
import argparse
import asyncio
import json
import multiprocessing as mp
import os
import platform
import statistics
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import servers  # noqa: E402

PROCS = 4

# 场景：(名称, 每进程连接数, 说明)
SCENARIOS = [
    ("health", 16, "GET /health，几乎无计算：测框架开销"),
    ("items", 16, "POST /items + GET /items/{id}：内存 CRUD，含 JSON 解析与序列化"),
    ("cpu", 2, "GET /cpu?n=3000：纯 CPU 循环（试除法数素数）"),
]


async def _request(r, w, method, path, body=None):
    data = body.encode() if body else b""
    head = f"{method} {path} HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: {len(data)}\r\n\r\n"
    w.write(head.encode() + data)
    raw = await r.readuntil(b"\r\n\r\n")
    status = int(raw[9:12])
    n = 0
    for line in raw.split(b"\r\n"):
        if line.lower().startswith(b"content-length:"):
            n = int(line.split(b":")[1])
    payload = await r.readexactly(n) if n else b""
    return status, payload


async def _conn(port, scenario, stop_at, record_from, lat, errs):
    r, w = await asyncio.open_connection("127.0.0.1", port)
    while time.perf_counter() < stop_at:
        steps = {
            "health": [("GET", "/health", None)],
            "items": [("POST", "/items", '{"name":"bench","price":5}'), ("GET", "/items/1", None)],
            "cpu": [("GET", "/cpu?n=3000", None)],
        }[scenario]
        for m, p, b in steps:
            t0 = time.perf_counter()
            st, _ = await _request(r, w, m, p, b)
            t1 = time.perf_counter()
            if st >= 400:
                errs.append(st)
            if t0 >= record_from:
                lat.append(t1 - t0)
    w.close()


def _worker(args):
    port, scenario, conns, warmup, duration = args
    lat, errs = [], []

    async def main():
        start = time.perf_counter()
        await asyncio.gather(*[_conn(port, scenario, start + warmup + duration, start + warmup, lat, errs)
                               for _ in range(conns)])

    asyncio.run(main())
    return lat, len(errs)


def run_scenario(port, scenario, conns, warmup, duration):
    with mp.Pool(PROCS) as pool:
        res = pool.map(_worker, [(port, scenario, conns, warmup, duration)] * PROCS)
    lat = sorted(x for r, _ in res for x in r)
    errs = sum(e for _, e in res)
    q = lambda p: lat[min(len(lat) - 1, int(len(lat) * p))] * 1000  # noqa: E731
    return {"rps": len(lat) / duration, "p50_ms": q(0.5), "p95_ms": q(0.95), "p99_ms": q(0.99),
            "requests": len(lat), "errors": errs}


def rss_mb(pid):
    """读取常驻内存（RSS，MB）。macOS 沙箱里 ps 可能不可用，所以直接调 libproc。"""
    import ctypes
    import ctypes.util

    class TaskInfo(ctypes.Structure):  # struct proc_taskinfo 的前两个字段，后面用填充占位
        _fields_ = [("virtual", ctypes.c_uint64), ("resident", ctypes.c_uint64), ("pad", ctypes.c_uint8 * 80)]

    lib = ctypes.CDLL(ctypes.util.find_library("proc"))
    ti = TaskInfo()
    if lib.proc_pidinfo(pid, 4, 0, ctypes.byref(ti), ctypes.sizeof(ti)) <= 0:  # 4 = PROC_PIDTASKINFO
        return float("nan")
    return ti.resident / 1048576


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=8)
    ap.add_argument("--warmup", type=float, default=3)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    import fastapi, uvicorn, uvloop, httptools  # noqa: E401
    meta = {
        "machine": platform.platform(), "cpu": subprocess.getoutput("sysctl -n machdep.cpu.brand_string"),
        "python": platform.python_version(), "fastapi": fastapi.__version__, "uvicorn": uvicorn.__version__,
        "uvloop": uvloop.__version__, "httptools": httptools.__version__,
        "rustc": subprocess.getoutput("rustc --version 2>/dev/null || ~/.cargo/bin/rustc --version"),
        "axum": next((l.split('"')[1] for l in open(os.path.join(servers.LAB, "rust", "Cargo.lock")).read().split("[[package]]")
                      if 'name = "axum"' in l for l in [l.split("version = ")[1]]), "?"),
        "procs": PROCS, "warmup_s": a.warmup, "duration_s": a.duration, "rounds": a.rounds,
    }
    results = {}
    for name, starter, port in [("fastapi", servers.start_fastapi, servers.PY_PORT),
                                ("fastapi-std", lambda: servers.start_fastapi(extra=servers.FASTAPI_STD), servers.PY_PORT),
                                ("axum", servers.start_axum, servers.RS_PORT)]:
        proc = starter()
        try:
            results[name] = {"rss_start_mb": rss_mb(proc.pid)}
            for sc, conns, _ in SCENARIOS:
                rounds = [run_scenario(port, sc, conns, a.warmup, a.duration) for _ in range(a.rounds)]
                med = {k: statistics.median(r[k] for r in rounds) for k in rounds[0]}
                med["rps_rounds"] = [round(r["rps"]) for r in rounds]
                results[name][sc] = med
                print(f"[{name}] {sc}: {med['rps']:.0f} rps  p50={med['p50_ms']:.2f}ms p99={med['p99_ms']:.2f}ms "
                      f"err={med['errors']} rounds={med['rps_rounds']}", flush=True)
            results[name]["rss_end_mb"] = rss_mb(proc.pid)
        finally:
            servers.stop(proc)
    out = {"meta": meta, "results": results}
    print(json.dumps(out, indent=2))
    if a.out:
        json.dump(out, open(a.out, "w"), indent=2)


if __name__ == "__main__":
    main()
