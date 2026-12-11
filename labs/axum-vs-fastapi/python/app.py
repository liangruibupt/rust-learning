"""FastAPI 基线：与 rust/ 下的 axum 版本遵守同一份接口契约（见 ../README.md）。"""
from threading import Lock

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, StrictInt, StrictStr, field_validator

app = FastAPI()
_lock = Lock()
_items: dict[int, dict] = {}
_next_id = 1

CPU_MAX = 1_000_000


class ItemIn(BaseModel):
    name: StrictStr
    price: StrictInt

    @field_validator("name")
    @classmethod
    def _name_not_empty(cls, v: str) -> str:
        if not v:
            raise ValueError("empty name")
        return v

    @field_validator("price")
    @classmethod
    def _price_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("negative price")
        return v


def _err(status: int, msg: str) -> JSONResponse:
    return JSONResponse({"error": msg}, status_code=status)


@app.exception_handler(RequestValidationError)
async def _validation(_: Request, __: RequestValidationError):
    # 统一成契约里的 400，而不是 FastAPI 默认的 422
    return _err(400, "invalid")


def _parse_id(raw: str) -> int | None:
    return int(raw) if raw.isascii() and raw.isdigit() else None


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/items", status_code=201)
async def create_item(item: ItemIn):
    global _next_id
    with _lock:
        rec = {"id": _next_id, "name": item.name, "price": item.price}
        _items[_next_id] = rec
        _next_id += 1
    return rec


@app.get("/items")
async def list_items():
    with _lock:
        return [_items[k] for k in sorted(_items)]


@app.get("/items/{raw_id}")
async def get_item(raw_id: str):
    i = _parse_id(raw_id)
    with _lock:
        rec = _items.get(i) if i is not None else None
    return rec if rec else _err(404, "not found")


@app.put("/items/{raw_id}")
async def put_item(raw_id: str, item: ItemIn):
    i = _parse_id(raw_id)
    with _lock:
        if i is None or i not in _items:
            return _err(404, "not found")
        rec = {"id": i, "name": item.name, "price": item.price}
        _items[i] = rec
    return rec


@app.delete("/items/{raw_id}")
async def delete_item(raw_id: str):
    i = _parse_id(raw_id)
    with _lock:
        found = i is not None and _items.pop(i, None) is not None
    return Response(status_code=204) if found else _err(404, "not found")


def count_primes(n: int) -> int:
    """试除法数 [2, n) 内的素数个数：故意写成纯 CPU 循环。"""
    count = 0
    for k in range(2, n):
        d = 2
        while d * d <= k:
            if k % d == 0:
                break
            d += 1
        else:
            count += 1
    return count


# 用普通 def：FastAPI 会放进线程池，不会阻塞事件循环（但仍受 GIL 限制）
@app.get("/cpu")
def cpu(request: Request):
    raw = request.query_params.get("n", "")
    if not (raw.isascii() and raw.isdigit()) or not (1 <= int(raw) <= CPU_MAX):
        return _err(400, "invalid")
    n = int(raw)
    return {"n": n, "primes": count_primes(n)}
