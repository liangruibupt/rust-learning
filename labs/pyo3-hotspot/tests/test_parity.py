"""两个实现（loop / re / Rust）结果必须逐项一致，含边界。"""
import os, sys
import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "python"))
from wordfreq_py import word_freq_loop, word_freq_re  # noqa: E402

fastwords = pytest.importorskip(
    "fastwords", reason="先在 rust/ 目录运行 maturin develop --release"
)
IMPLS = [word_freq_loop, word_freq_re, fastwords.word_freq]

CASES = [
    ("", 5),
    ("   \n\t ", 5),
    ("!!! ,,, ---", 5),
    ("hello", 1),
    ("Hello hello HELLO", 3),
    ("b a c a b", 10),                      # 次数相同按词升序
    ("a b", 0),                             # top_n == 0
    ("x1 x1 y2 z3 z3 z3", 2),               # 截断
    ("a b c", 100),                         # top_n 大于词数
    ("café naïve 你好abc 😀emoji", 10),      # 非 ASCII 是分隔符
    ("don't stop-me_now", 10),              # 标点与下划线分隔
    ("ÀB ß Σ k", 10),                       # 非 ASCII 字母不被小写化或当作词
    ("a" * 10000 + " " + "a" * 10000, 5),   # 超长词
    ("\u212a kelvin", 5),                   # K 开尔文符号：Unicode 小写会变 'k'，这里必须仍是分隔符
]


@pytest.mark.parametrize("text,top_n", CASES)
def test_same_result(text, top_n):
    expected = word_freq_loop(text, top_n)
    for f in IMPLS[1:]:
        assert f(text, top_n) == expected, f


def test_return_types():
    r = fastwords.word_freq("a a b", 5)
    assert r == [("a", 2), ("b", 1)]
    assert isinstance(r, list) and isinstance(r[0], tuple)
    assert isinstance(r[0][0], str) and isinstance(r[0][1], int)


@pytest.mark.parametrize("f", IMPLS)
def test_negative_top_n(f):
    with pytest.raises(ValueError):
        f("a", -1)


@pytest.mark.parametrize("f", IMPLS)
def test_non_str(f):
    with pytest.raises(TypeError):
        f(b"bytes", 1)
    with pytest.raises(TypeError):
        f(None, 1)


def test_random_corpus_parity():
    import random
    rng = random.Random(42)
    alphabet = "abcXYZ019 \n,.;'-éß你"
    for _ in range(200):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 300)))
        n = rng.randint(0, 20)
        assert fastwords.word_freq(text, n) == word_freq_loop(text, n)
