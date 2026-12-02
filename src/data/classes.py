"""Klasy bajtów dla drugiego posortowanego magazynu (Iteracja 57): bajt → mały alfabet klas.

kmeans — klasy WYLICZONE samym zliczaniem: skupienia bajtów o podobnych rozkładach następnika i poprzednika
         (bigramy z części treningowej, pierwiastek z częstości, k-średnich z deterministycznym startem);
hand   — klasy ręczne (znany chwyt z kompresorów): litery bez wielkości, cyfry, biel, interpunkcja, bajty ≥ 128;
random — kontrola: losowe przypisanie do k klas.
"""
import numpy as np


def byte_classes(data: np.ndarray, split: int, kind: str, k: int = 24, seed: int = 0) -> np.ndarray:
    if kind == "random":
        return np.random.default_rng(seed).integers(0, k, 256).astype(np.uint8)
    if kind == "hand":
        m = np.full(256, 28, dtype=np.uint8)
        for c in range(26):
            m[ord("a") + c] = m[ord("A") + c] = c
        m[ord("0") : ord("9") + 1] = 26
        m[[9, 10, 13, 32]] = 27
        m[128:] = 29
        return m
    tr = data[:split]
    pair = np.bincount(tr[:-1].astype(np.int64) * 256 + tr[1:], minlength=65536).reshape(256, 256).astype(np.float64)
    seen = pair.sum(1) + pair.sum(0) > 0
    feat = np.concatenate([np.sqrt(pair / np.maximum(pair.sum(1, keepdims=True), 1)), np.sqrt(pair.T / np.maximum(pair.sum(0)[:, None], 1))], 1)
    order = np.argsort(-(pair.sum(1) * seen))[:k]  # start: k najczęstszych bajtów jako środki
    cen = feat[order].copy()
    for _ in range(30):
        lab = ((feat[:, None, :] - cen[None]) ** 2).sum(-1).argmin(1)
        for j in range(k):
            if (lab[seen] == j).any():
                cen[j] = feat[seen & (lab == j)].mean(0)
    lab[~seen] = k  # bajty niewidziane w treningu: osobna klasa
    return lab.astype(np.uint8)
