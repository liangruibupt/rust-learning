#!/usr/bin/env python3
"""logstat：按 endpoint 或 status 分组，统计请求日志 CSV 的次数、错误数、延迟。

输入 CSV 的表头必须是：ts,endpoint,status,latency_ms
输出：JSON（缩进 2 空格，末尾换行），写到 stdout。
退出码：0 成功；2 失败（错误信息写到 stderr，以 "error: " 开头）。
只用标准库，没有第三方依赖。
"""
import argparse
import csv
import io
import json
import sys

HEADER = ["ts", "endpoint", "status", "latency_ms"]
U32_MAX = 4294967295


class LogstatError(Exception):
    """所有可预期的失败；对应 Rust 版的 thiserror 枚举。"""


def parse_uint(s):
    # 只接受纯 ASCII 数字：避免 int() 接受 " 200"、"+200"、"2_00" 这类 Rust 不接受的写法
    if s == "" or not (s.isascii() and s.isdigit()):
        return None
    return int(s)


def parse_row(rec):
    """返回 (endpoint, status, latency)；格式错误时抛 ValueError(原因)。"""
    if len(rec) != 4:
        raise ValueError(f"expected 4 fields, got {len(rec)}")
    status = parse_uint(rec[2])
    if status is None or not 100 <= status <= 599:
        raise ValueError(f"invalid status '{rec[2]}'")
    latency = parse_uint(rec[3])
    if latency is None or latency > U32_MAX:
        raise ValueError(f"invalid latency_ms '{rec[3]}'")
    if rec[1] == "":
        raise ValueError("empty endpoint")
    return rec[1], status, latency


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        raise LogstatError(f"cannot read {path}")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise LogstatError(f"{path} is not valid UTF-8")


def analyze(text, group_by, min_status, strict):
    reader = csv.reader(io.StringIO(text, newline=""))
    records = [r for r in reader if r]  # 跳过空行
    if not records or records[0] != HEADER:
        raise LogstatError("bad header, expected ts,endpoint,status,latency_ms")

    groups = {}  # key -> latencies 列表
    errors = {}  # key -> status >= 500 的次数
    rows_read = filtered = skipped = 0
    for n, rec in enumerate(records[1:], start=1):
        try:
            endpoint, status, latency = parse_row(rec)
        except ValueError as e:
            if strict:
                raise LogstatError(f"row {n}: {e}")
            skipped += 1
            continue
        rows_read += 1
        if status < min_status:
            filtered += 1
            continue
        key = endpoint if group_by == "endpoint" else str(status)
        groups.setdefault(key, []).append(latency)
        if status >= 500:
            errors[key] = errors.get(key, 0) + 1

    out = []
    for key, lat in groups.items():
        lat.sort()
        count = len(lat)
        avg_x100 = (sum(lat) * 200 + count) // (2 * count)  # 整数四舍五入到 0.01，避免浮点差异
        p95 = lat[(95 * count + 99) // 100 - 1]  # nearest-rank
        out.append(
            {
                "key": key,
                "count": count,
                "error_count": errors.get(key, 0),
                "avg_ms": avg_x100 / 100,
                "p95_ms": p95,
                "max_ms": lat[-1],
            }
        )
    out.sort(key=lambda g: (-g["count"], g["key"]))
    return {
        "group_by": group_by,
        "rows_read": rows_read,
        "filtered": filtered,
        "skipped": skipped,
        "groups": out,
    }


def build_parser():
    p = argparse.ArgumentParser(prog="logstat", description="Summarize a request-log CSV.")
    p.add_argument("file")
    p.add_argument("--group-by", choices=["endpoint", "status"], default="endpoint")
    p.add_argument("--top", type=int, default=10, help="keep the N busiest groups (0 = all)")
    p.add_argument("--min-status", type=int, default=0, help="ignore rows with status below this")
    p.add_argument("--strict", action="store_true", help="fail on the first malformed row")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = analyze(read_text(args.file), args.group_by, args.min_status, args.strict)
    except LogstatError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if args.top > 0:
        report["groups"] = report["groups"][: args.top]
    sys.stdout.write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
