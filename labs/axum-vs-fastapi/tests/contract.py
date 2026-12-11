"""黑盒契约测试：只通过 HTTP 访问，对 FastAPI 与 axum 运行同一份断言。

用法：python tests/contract.py http://127.0.0.1:8101
服务需是刚启动的（item id 从 1 开始，库为空）。
"""
import http.client
import json
import sys
from urllib.parse import urlparse

base = urlparse(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8101")
conn = http.client.HTTPConnection(base.hostname, base.port, timeout=30)
passed = 0


def call(method, path, body=None, raw=None):
    data = raw if raw is not None else (json.dumps(body) if body is not None else None)
    conn.request(method, path, body=data, headers={"Content-Type": "application/json"})
    r = conn.getresponse()
    text = r.read().decode()
    return r.status, (json.loads(text) if text else None)


def check(name, got, want):
    global passed
    assert got == want, f"{name}: got {got!r}, want {want!r}"
    passed += 1


check("health", call("GET", "/health"), (200, {"status": "ok"}))
check("list empty", call("GET", "/items"), (200, []))
check("create", call("POST", "/items", {"name": "pen", "price": 3}), (201, {"id": 1, "name": "pen", "price": 3}))
check("create 2 (extra field ignored)", call("POST", "/items", {"name": "ink", "price": 0, "x": 1}),
      (201, {"id": 2, "name": "ink", "price": 0}))
check("get", call("GET", "/items/1"), (200, {"id": 1, "name": "pen", "price": 3}))
check("list", call("GET", "/items"), (200, [{"id": 1, "name": "pen", "price": 3}, {"id": 2, "name": "ink", "price": 0}]))
check("put", call("PUT", "/items/2", {"name": "ink2", "price": 7}), (200, {"id": 2, "name": "ink2", "price": 7}))
check("delete", call("DELETE", "/items/1"), (204, None))
check("get deleted", call("GET", "/items/1"), (404, {"error": "not found"}))
check("delete twice", call("DELETE", "/items/1"), (404, {"error": "not found"}))
check("put missing", call("PUT", "/items/99", {"name": "a", "price": 1}), (404, {"error": "not found"}))
check("get non-numeric id", call("GET", "/items/abc"), (404, {"error": "not found"}))
check("id not reused", call("POST", "/items", {"name": "cap", "price": 1})[1]["id"], 3)

bad = [{"name": "", "price": 1}, {"name": "a", "price": -1}, {"name": "a", "price": "1"},
       {"name": "a", "price": 1.5}, {"name": 5, "price": 1}, {"price": 1}, {"name": "a"}, []]
for b in bad:
    check(f"bad body {b}", call("POST", "/items", b), (400, {"error": "invalid"}))
check("bad json", call("POST", "/items", raw="{oops"), (400, {"error": "invalid"}))
check("put bad body", call("PUT", "/items/2", {"name": "", "price": 1}), (400, {"error": "invalid"}))

check("cpu 100", call("GET", "/cpu?n=100"), (200, {"n": 100, "primes": 25}))
check("cpu 1", call("GET", "/cpu?n=1"), (200, {"n": 1, "primes": 0}))
check("cpu 20000", call("GET", "/cpu?n=20000"), (200, {"n": 20000, "primes": 2262}))
for q in ["", "?n=0", "?n=abc", "?n=-5", "?n=1000001", "?n=1.5"]:
    check(f"cpu bad {q!r}", call("GET", "/cpu" + q), (400, {"error": "invalid"}))

print(f"OK: {passed} checks passed against {base.geturl()}")
