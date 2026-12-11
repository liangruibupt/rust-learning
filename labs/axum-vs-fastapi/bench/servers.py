"""启动 / 停止两个服务（只绑定 127.0.0.1），供契约测试与压测复用。"""
import os
import signal
import socket
import subprocess
import sys
import time

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY_PORT, RS_PORT = 8101, 8102
RS_BIN = os.path.join(os.environ.get("CARGO_TARGET_DIR", os.path.join(LAB, "rust", "target")), "release", "items-api")


def _wait(port, timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.1)
    raise RuntimeError(f"port {port} did not open")


# 两种 FastAPI 配置，都是单 worker。显式指定 loop/http，避免装了 uvloop/httptools 后 uvicorn 自动切换。
FASTAPI_PLAIN = ["--loop", "asyncio", "--http", "h11"]        # 纯 Python：asyncio 事件循环 + h11
FASTAPI_STD = ["--loop", "uvloop", "--http", "httptools"]     # uvicorn[standard] 的快路径


def start_fastapi(port=PY_PORT, extra=FASTAPI_PLAIN):
    p = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", str(port),
         "--log-level", "warning", *extra],
        cwd=os.path.join(LAB, "python"))
    _wait(port)
    return p


def start_axum(port=RS_PORT):
    p = subprocess.Popen([RS_BIN, str(port)], stdout=subprocess.DEVNULL)
    _wait(port)
    return p


def stop(p):
    p.send_signal(signal.SIGTERM)
    try:
        p.wait(10)
    except subprocess.TimeoutExpired:
        p.kill()


if __name__ == "__main__":
    # python bench/servers.py contract：各启动一次，跑契约测试，然后停止
    for name, starter, port in [("fastapi", start_fastapi, PY_PORT),
                                ("fastapi-std", lambda: start_fastapi(extra=FASTAPI_STD), PY_PORT),
                                ("axum", start_axum, RS_PORT)]:
        proc = starter()
        try:
            r = subprocess.run([sys.executable, os.path.join(LAB, "tests", "contract.py"), f"http://127.0.0.1:{port}"])
            print(f"[{name}] exit={r.returncode}")
            if r.returncode:
                sys.exit(r.returncode)
        finally:
            stop(proc)
