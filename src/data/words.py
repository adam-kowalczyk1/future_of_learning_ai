"""Klucze kontekstu na poziomie SŁÓW i KLAS słów dla modelu bajtowego (Iteracja 73) — wszystko samym zliczaniem, bez gradientu.

Token = ciąg znaków [a-z0-9'] (po sprowadzeniu do małych liter) albo pojedynczy bajt niebiały spoza tego zbioru
(interpunkcja, znak nowej linii). Biel (spacja, tabulator, CR) tylko rozdziela.
Na pozycji i model zna bajty ≤ i, więc słowo kończące się na bajcie e jest „zakończone” dopiero od pozycji e + 1 (gdy widać,
że się skończyło); token jednoznakowy — od własnej pozycji. Klucz na pozycji i zależy WYŁĄCZNIE od tokenów zakończonych,
nigdy od przyszłości.

Klucze liczone są z bajtów OKNA (WordKeys.window_keys) — tą samą funkcją w treningu, walidacji i teście, po stronie modelu,
więc zamrożone ewaluatory w src/eval/ nie wymagają zmian. Jeśli okno zaczyna się znakiem słowa, pierwszy token może być
uciętym słowem: klucze, które by go użyły, są maskowane (wiersz „brak klucza”).

Klasy słów (kind="kmeans"): skupienia sferyczne wektorów sąsiedztwa — liczności lewego i prawego sąsiada wśród F najczęstszych
tokenów (+ kubełek „inne”), pierwiastek, normalizacja; środki ważone licznością słowa; start deterministyczny. kind="random": kontrola.
Rodzaje kluczy: "w1"/"w2" — tożsamość 1 lub 2 ostatnich zakończonych tokenów; "cN" — klasy N ostatnich zakończonych tokenów.
"""
import numpy as np
import torch

_P, _MIX = np.uint64(0x100000001B3), np.uint64(0x9E3779B97F4A7C15)
_WORD, _SPACE = np.zeros(256, dtype=bool), np.zeros(256, dtype=bool)
_WORD[list(b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'")] = True
_SPACE[[9, 13, 32]] = True
_POW = np.cumprod(np.concatenate([[1], np.full(63, 0x100000001B3)]).astype(np.uint64))


def tokenize(data: np.ndarray, T: int = 0):
    """(start, h, known): początek każdego tokenu (bajt), hasz 64-bit jego treści, known[i] = liczba tokenów zakończonych znanych
    na pozycji i. T > 0: dane to sklejone wiersze po T bajtów — token nie przechodzi przez granicę wiersza."""
    low = data.copy()
    low[(low >= 65) & (low <= 90)] += 32
    w = _WORD[low]
    sym = ~w & ~_SPACE[low]
    prev_w, next_w = np.concatenate([[False], w[:-1]]), np.concatenate([w[1:], [False]])
    if T:
        prev_w[::T], next_w[T - 1 :: T] = False, False
    is_start = (w & ~prev_w) | sym
    start = np.flatnonzero(is_start)
    if not len(start):
        return start, np.zeros(0, dtype=np.uint64), np.zeros(len(data), dtype=np.int64)
    off = np.arange(len(data)) - start[np.maximum(np.cumsum(is_start) - 1, 0)]
    contrib = np.where(w | sym, (low.astype(np.uint64) + np.uint64(1)) * _POW[np.clip(off, 0, 63)], np.uint64(0))
    h = np.add.reduceat(contrib, start)
    known = np.concatenate([[0], np.cumsum(w & ~next_w)[:-1]]) + np.cumsum(sym)  # słowa zakończone PRZED i + znaki do i włącznie
    return start, h, known.astype(np.int64)


def _seq_index(seq: np.ndarray, n: int, rows_log2: int) -> np.ndarray:
    """out[j] = hasz seq[j-n+1..j] w [0, 2^rows_log2); dla j < n-1 zero (maskowane przez wywołującego)."""
    out = np.zeros(len(seq), dtype=np.int64)
    if len(seq) >= n:
        h = np.zeros(len(seq) - n + 1, dtype=np.uint64)
        for m in range(n):
            h = h * _P + seq[m : len(seq) - n + 1 + m].astype(np.uint64) + np.uint64(1)
        out[n - 1 :] = ((h * _MIX) >> np.uint64(64 - rows_log2)).astype(np.int64)
    return out


class WordKeys:
    def __init__(s, train: np.ndarray, k: int = 128, kind: str = "kmeans", seed: int = 0, F: int = 256, iters: int = 15):
        """Słownik i klasy WYŁĄCZNIE z części treningowej. Id słowa: 1..V; 0 = spoza słownika (klasa k)."""
        _, h, _ = tokenize(train)
        s.uh, ids = np.unique(h, return_inverse=True)
        ids, V, s.k = ids + 1, len(s.uh), k
        cnt = np.bincount(ids, minlength=V + 1).astype(np.float64)
        if kind == "random":
            lab = np.random.default_rng(seed).integers(0, k, V + 1)
        else:
            rank = np.argsort(-cnt)
            col = np.full(V + 1, F)
            col[rank[:F]] = np.arange(len(rank[:F]))
            L = np.bincount(ids[1:] * (F + 1) + col[ids[:-1]], minlength=(V + 1) * (F + 1)).reshape(V + 1, F + 1)
            R = np.bincount(ids[:-1] * (F + 1) + col[ids[1:]], minlength=(V + 1) * (F + 1)).reshape(V + 1, F + 1)
            X = np.sqrt(np.concatenate([L, R], 1).astype(np.float32))
            X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-6)
            cen = X[rank[np.unique(np.geomspace(1, min(V, 5000), k).astype(int) - 1)]].copy()  # start: słowa rozłożone po rangach częstości
            wt = cnt.astype(np.float32)[:, None]
            for _ in range(iters):
                lab = (X @ cen.T).argmax(1)
                for j in range(len(cen)):
                    m = lab == j
                    if m.any():
                        c = (X[m] * wt[m]).sum(0)
                        cen[j] = c / max(np.linalg.norm(c), 1e-6)
        lab[0] = k
        s.cls = lab.astype(np.int64)

    def ids(s, h: np.ndarray) -> np.ndarray:
        i = np.searchsorted(s.uh, h).clip(max=len(s.uh) - 1)
        return np.where(s.uh[i] == h, i + 1, 0)

    def window_keys(s, xb: np.ndarray, specs, rows_log2: int):
        """xb: B×T bajtów okien (uint8). Dla każdego rodzaju klucza tablica B×T (int64) indeksów wierszy; 2^rows_log2 = brak klucza."""
        Bn, T = xb.shape
        flat, rows = np.ascontiguousarray(xb).reshape(-1), 1 << rows_log2
        start, h, known = tokenize(flat, T)
        if not len(start):
            return [np.full((Bn, T), rows, dtype=np.int64) for _ in specs]
        vid = s.ids(h)
        cls, t = s.cls[vid], known - 1
        # pierwszy token wiersza, którego wolno użyć: pomijamy token zaczynający wiersz znakiem słowa (może być ucięty)
        lo = np.repeat(np.searchsorted(start, np.arange(Bn) * T) + _WORD[flat[::T]], T)
        out = []
        for spec in specs:
            seq, n = (vid, int(spec[1:])) if spec[0] == "w" else (cls, int(spec[1:]))
            out.append(np.where(t - n + 1 >= lo, _seq_index(seq, n, rows_log2)[np.maximum(t, 0)], rows).reshape(Bn, T))
        return out


class ContextSampler:
    """Generator zliczeniowy podróbek (Iteracja 77): dla pozycji o klasach sąsiadów (lewa, prawa) losuje słowo, które w treningu
    stało między takimi samymi klasami — z częstością empiryczną. Zero parametrów; budowa = jedno sortowanie wystąpień."""

    def __init__(s, ids: np.ndarray, cls: np.ndarray, device="cpu"):
        key = cls[:-2].astype(np.int64) * 256 + cls[2:]  # klucz wystąpienia j (1..N−2): klasy sąsiadów j−1 i j+1
        order = np.argsort(key, kind="stable")
        s.words = torch.from_numpy(ids[1:-1][order].astype(np.int64)).to(device)
        s.start = torch.from_numpy(np.searchsorted(key[order], np.arange(65537))).to(device)

    def sample(s, left, right, u):
        """left, right: klasy sąsiadów (tensory long tego samego kształtu); u: liczby losowe z [0, 1). Kontekst niewidziany → −1."""
        k = left * 256 + right
        a, n = s.start[k], s.start[k + 1] - s.start[k]
        r = a + (u * n).long().clamp(max=(n - 1).clamp(min=0))
        return torch.where(n > 0, s.words[r.clamp(max=len(s.words) - 1)], torch.full_like(k, -1))
