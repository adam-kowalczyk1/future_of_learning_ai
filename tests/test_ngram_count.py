"""Zliczeniowe n-gramy i cechy nielokalne (src/data/ngram_count.py)."""
import numpy as np

from src.data.ngram_count import build, line_features, prob


def test_witten_bell_chain_prefers_seen_continuations_and_sums_to_one():
    rng = np.random.default_rng(0)
    seq = np.array([1, 2, 3] * 300 + list(rng.integers(1, 5, 200)))
    tabs = build(seq)
    ctx = np.array([1, 2, 3, 1, 2])
    cand = np.arange(0, 6)
    ps = [float(prob(tabs, np.concatenate([ctx, [c]]), len(seq), 6)[-1]) for c in cand]
    assert abs(sum(ps) - 1.0) < 1e-6 and int(np.argmax(ps)) == 3  # po „1 2” najczęściej „3”; rozkład po 6 typach sumuje się do 1


def test_line_features_see_only_earlier_tokens_of_the_same_line():
    #              0  1  2  3  4  5  6  7  8  9 10 11
    cls = np.array([9, 1, 2, 3, 4, 5, 6, 1, 9, 2, 7, 7])
    is_nl = cls == 9
    first, seen = line_features(cls, is_nl, K=9, gap=2)
    assert first.tolist() == [9, 9, 1, 1, 1, 1, 1, 1, 9, 9, 2, 2]  # pierwszy token linii i znak nowej linii: brak cechy (K)
    s = dict(seen())
    assert s[1].tolist() == [False] * 3 + [True] * 5 + [False] * 4  # klasa 1 (pozycja 1) widoczna od pozycji 3, tylko w swojej linii
    assert s[2].tolist() == [False] * 4 + [True] * 4 + [False] * 3 + [True]  # w drugiej linii klasa 2 (pozycja 9) widoczna od 11
    assert not s[7].any()
