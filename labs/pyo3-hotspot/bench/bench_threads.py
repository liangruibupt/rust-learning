"""GIL 释放实验：把语料切成 4 份，串行 vs 4 线程并行。
Rust 版在 py.detach 里计算，线程能真正并行；纯 Python 版受 GIL 限制，线程几乎不加速。
条件：同 bench.py（预热 + 重复取中位数）。结果只在本机有效。
"""
import os, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "python"))
from bench import make_corpus  # noqa: E402
from wordfreq_py import word_freq_re  # noqa: E402
import fastwords  # noqa: E402

N_THREADS, WARMUP, REPEATS = 4, 2, 5


def median_time(fn):
    for _ in range(WARMUP):
        fn()
    ts = []
    for _ in range(REPEATS):
        t = time.perf_counter(); fn(); ts.append(time.perf_counter() - t)
    return statistics.median(ts)


def main():
    text = make_corpus(2_000_000)
    step = len(text) // N_THREADS
    cuts = [0]
    for i in range(1, N_THREADS):  # 在空格处切，避免切断单词
        cuts.append(text.index(" ", i * step))
    cuts.append(len(text))
    chunks = [text[a:b] for a, b in zip(cuts, cuts[1:])]
    print(f"{N_THREADS} chunks, {len(text)/1e6:.1f} MB total")
    with ThreadPoolExecutor(N_THREADS) as pool:
        for name, f in [("python re+Counter", word_freq_re), ("rust (PyO3)", fastwords.word_freq)]:
            serial = median_time(lambda: [f(c, 10) for c in chunks])
            par = median_time(lambda: list(pool.map(lambda c: f(c, 10), chunks)))
            print(f"{name:<20} serial {serial*1e3:7.1f} ms | {N_THREADS} threads {par*1e3:7.1f} ms | x{serial/par:.2f}")


if __name__ == "__main__":
    main()
