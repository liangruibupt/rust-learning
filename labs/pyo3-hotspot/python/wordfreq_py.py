"""纯 Python 基线：词频统计。

语义（Rust 版必须完全一致）：
- 词 = 连续的 ASCII 字母或数字 [A-Za-z0-9]；其他任何字符（含非 ASCII）都是分隔符
- 词统一转为 ASCII 小写
- 按 (次数降序, 词升序) 排序，取前 top_n 个；top_n == 0 返回 []
- top_n < 0 抛 ValueError；text 不是 str 抛 TypeError
"""
import re
from collections import Counter

_TOKEN = re.compile(r"[A-Za-z0-9]+")


def _check(text, top_n):
    if not isinstance(text, str):
        raise TypeError("text must be str")
    if top_n < 0:
        raise ValueError("top_n must be >= 0")


def word_freq_loop(text: str, top_n: int):
    """逐字符循环的“朴素写法”：代表业务里常见的手写解析热点。"""
    _check(text, top_n)
    counts = {}
    buf = []
    for ch in text:
        if ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ("0" <= ch <= "9"):
            buf.append(ch.lower())
        elif buf:
            w = "".join(buf)
            counts[w] = counts.get(w, 0) + 1
            buf.clear()
    if buf:
        w = "".join(buf)
        counts[w] = counts.get(w, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]


def word_freq_re(text: str, top_n: int):
    """已优化的 Python：re + Counter，热循环在 C 里。这才是公平的对手。"""
    _check(text, top_n)
    counts = Counter(w.lower() for w in _TOKEN.findall(text))
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]
