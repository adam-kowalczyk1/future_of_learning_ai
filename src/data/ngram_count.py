"""Zliczeniowe modele n-gramowe z interpolacją Wittena–Bella na dowolnym ciągu symboli (słowa albo klasy) — bez gradientu.
Wydzielone z scripts/blimp_count.py (Iteracja 74) do ponownego użycia; te same wzory.

Łańcuch poziomów = lista krotek przesunięć kontekstu, np. przyczynowy: (), (−1), (−2,−1), (−3,−2,−1), (−4,…,−1).
p_L(w | kontekst_L) = (c(kontekst, w) + T(kontekst) · p_{L−1}) / (c(kontekst) + T(kontekst)); poziom 0: (c(w) + 1) / (N + liczba typów)."""
import numpy as np

P, MIX = np.uint64(0x100000001B3), np.uint64(0x9E3779B97F4A7C15)
CAUSAL = [(), (-1,), (-2, -1), (-3, -2, -1), (-4, -3, -2, -1)]


def hkey(cols):
    h = np.zeros(len(cols[0]), dtype=np.uint64)
    for c in cols:
        h = h * P + c.astype(np.uint64) + np.uint64(1)
    return h * MIX


def shifted(seq, o):
    out = np.zeros_like(seq)
    if o < 0:
        out[-o:] = seq[:o]
    elif o > 0:
        out[:-o] = seq[o:]
    return out


def lookup(keys, vals, q):
    i = np.searchsorted(keys, q).clip(max=len(keys) - 1)
    return np.where(keys[i] == q, vals[i], 0)


def build(seq, chain=CAUSAL):
    tabs = []
    for offs in chain:
        ctx = hkey([shifted(seq, o) for o in offs]) if offs else np.zeros(len(seq), dtype=np.uint64)
        uk, first, cnt = np.unique(hkey([ctx, seq]), return_index=True, return_counts=True)
        t = {"k": uk, "c": cnt}
        if offs:
            t["ck"], t["cc"] = np.unique(ctx, return_counts=True)
            t["tk"], t["tt"] = np.unique(ctx[first], return_counts=True)
        tabs.append(t)
    return tabs


def prob(tabs, q, n_train, n_types, chain=CAUSAL):
    p = (lookup(tabs[0]["k"], tabs[0]["c"], hkey([np.zeros(len(q), dtype=np.uint64), q])) + 1.0) / (n_train + n_types)
    for offs, t in zip(chain[1:], tabs[1:]):
        ctx = hkey([shifted(q, o) for o in offs])
        c, ch, th = lookup(t["k"], t["c"], hkey([ctx, q])), lookup(t["ck"], t["cc"], ctx), lookup(t["tk"], t["tt"], ctx)
        p = np.where(ch > 0, (c + th * p) / np.maximum(ch + th, 1), p)
    return p


def line_features(cls, is_nl, K, gap=5):
    """Cechy nielokalne w obrębie linii: (first, seen) — klasa pierwszego tokenu linii (K = brak: sam pierwszy token albo znak nowej linii)
    oraz generator par (X, maska „klasa X wystąpiła w tej linii co najmniej `gap` pozycji wcześniej”)."""
    n = len(cls)
    pos = np.arange(n)
    last_nl = np.maximum.accumulate(np.where(is_nl, pos, -1))
    first_pos = last_nl + 1
    first = np.where((pos > first_pos) & ~is_nl, cls[np.minimum(first_pos, n - 1)], K)

    def seen():
        far = pos - gap
        ok = far > last_nl
        for X in range(K + 1):
            cum = np.cumsum(cls == X, dtype=np.int32)
            yield X, ok & (cum[np.maximum(far, 0)] - cum[np.maximum(last_nl, 0)] > 0)

    return first, seen
