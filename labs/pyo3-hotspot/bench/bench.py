"""基准：loop / re+Counter / Rust 三种实现的词频统计。

测量条件：同一进程、同一份合成语料（固定随机种子）；每个实现先预热 WARMUP 次，
再测 REPEATS 次，取中位数与最小值；用 time.perf_counter；不含 import 与语料生成时间。
结果只在本机有效，换机器、Python、语料都会变，请自己重跑。
用法：python bench/bench.py [词数，默认 2000000]
"""
import os, platform, random, statistics, sys, time

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "python"))
from wordfreq_py import word_freq_loop, word_freq_re  # noqa: E402
import fastwords  # noqa: E402

WARMUP, REPEATS, TOP_N = 2, 7, 10


def make_corpus(n_words: int) -> str:
    rng = random.Random(0)
    vocab = ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(2, 9)))
             for _ in range(20000)]
    # 近似 Zipf：越靠前的词越常见
    weights = [1.0 / (i + 1) for i in range(len(vocab))]
    words = rng.choices(vocab, weights=weights, k=n_words)
    words = [w.capitalize() if rng.random() < 0.1 else w for w in words]
    return " ".join(words) + "\n"


def measure(f, text):
    for _ in range(WARMUP):
        f(text, TOP_N)
    ts = []
    for _ in range(REPEATS):
        t = time.perf_counter()
        f(text, TOP_N)
        ts.append(time.perf_counter() - t)
    return statistics.median(ts), min(ts)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
    text = make_corpus(n)
    print(f"machine={platform.machine()} cpu={platform.processor() or 'n/a'} "
          f"python={platform.python_version()} os={platform.platform()}")
    print(f"corpus: {n} words, {len(text)/1e6:.1f} MB; warmup={WARMUP} repeats={REPEATS}")
    impls = [("python loop", word_freq_loop), ("python re+Counter", word_freq_re),
             ("rust (PyO3)", fastwords.word_freq)]
    ref = word_freq_loop(text, TOP_N)
    res = {}
    for name, f in impls:
        assert f(text, TOP_N) == ref, f"{name} 结果不一致"
        res[name] = measure(f, text)
    base = res["python loop"][0]
    re_ = res["python re+Counter"][0]
    print(f"{'impl':<20}{'median(ms)':>12}{'min(ms)':>10}{'vs loop':>10}{'vs re':>9}")
    for name, (med, mn) in res.items():
        print(f"{name:<20}{med*1e3:>12.1f}{mn*1e3:>10.1f}{base/med:>9.1f}x{re_/med:>8.1f}x")


if __name__ == "__main__":
    main()
