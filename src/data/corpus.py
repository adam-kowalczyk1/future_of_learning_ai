"""Deterministyczne korpusy bajtowe: podział train/val, stałe okna walidacyjne, haszowane indeksy n-gramów.

Podział: pierwsze 95% bajtów = trening, ostatnie 5% = walidacja. Okna walidacyjne: VAL_WINDOWS pozycji
z generatora o stałym ziarnie 1234. Indeks n-gramu na pozycji i zależy wyłącznie od bajtów i-k+1..i,
nigdy od celu i+1; n-gram wychodzący poza początek okna dostaje wiersz „brak kontekstu” (= liczba wierszy).
"""
from dataclasses import dataclass, field

import numpy as np
import torch

VAL_CTX, VAL_WINDOWS, TRAIN_FRAC = 128, 6400, 0.95
_P, _MIX = np.uint64(0x100000001B3), np.uint64(0x9E3779B97F4A7C15)


def ngram_index(data: np.ndarray, k: int, rows_log2: int) -> np.ndarray:
    """ix[i] = hasz bajtów data[i-k+1..i] w zakresie [0, 2^rows_log2); dla i < k-1 zero (maskowane w windows)."""
    h = np.zeros(len(data) - k + 1, dtype=np.uint64)
    for m in range(k):
        h = h * _P + data[m : len(data) - k + 1 + m].astype(np.uint64) + np.uint64(1)
    ix = np.zeros(len(data), dtype=np.int32)
    ix[k - 1 :] = ((h * _MIX) >> np.uint64(64 - rows_log2)).astype(np.int32)
    return ix


@dataclass
class Corpus:
    full: torch.Tensor  # uint8, cały korpus na urządzeniu
    split: int  # pierwszy bajt walidacji
    val_pos: torch.Tensor  # początki okien walidacyjnych względem split
    orders: tuple = ()
    rows: int = 0
    ng_idx: list = field(default_factory=list)
    sorted: object = None  # src.data.sorted_ctx.SortedCtx: magazyn posortowanych kontekstów treningowych (Iteracja 54)
    sorted_k: int = 0  # sąsiadów na stronę
    sorted_m: int = 21  # maksymalna liczona długość dopasowania
    sorted_excl: int = 0  # trening: pomijaj sąsiadów bliżej niż tyle bajtów od zapytania
    sorted_shift: int = 0  # kontrola negatywna: sąsiedzi dla pozycji przesuniętej o tyle bajtów
    train_lo: int = 0  # okna treningowe losowane z [train_lo, split)
    sorted2: object = None  # drugi magazyn strumieniowy: porządek po KLASACH bajtów (Iteracja 57); wynik jako przedostatni element ng
    sorted2_m: int = 40
    sorted_cand: int = 0  # tryb strumieniowy: kandydatów na stronę (0 = 2K); do audytu ≥ 128
    sorted_limit: int = -1  # ≥ 0: tryb strumieniowy (SortedAll): sąsiad ważny, gdy p < min(t, limit); 0 = bez limitu


def load_corpus(path=None, orders=(), rows_log2=16, shift=0, device="cpu", data=None) -> Corpus:
    """shift != 0 to kontrola negatywna: indeksy n-gramów przesunięte o tyle pozycji (zerwany związek z kontekstem)."""
    data = np.fromfile(path, dtype=np.uint8) if data is None else data
    split = int(len(data) * TRAIN_FRAC)
    ng_idx = [torch.from_numpy(np.roll(ngram_index(data, k, rows_log2), shift)).to(device) for k in orders]
    val_pos = torch.randint(0, len(data) - split - VAL_CTX - 1, (VAL_WINDOWS,), generator=torch.Generator().manual_seed(1234)).to(device)
    return Corpus(torch.from_numpy(data).to(device), split, val_pos, tuple(orders), 1 << rows_log2, ng_idx)


def windows(c: Corpus, off: int, pos: torch.Tensor, ctx: int):
    """off = 0 (trening) albo c.split (walidacja). Zwraca x, y (B×ctx) i listę indeksów n-gramów (B×ctx na rząd)."""
    idx = off + pos[:, None] + torch.arange(ctx + 1, device=c.full.device)
    w = c.full[idx].long()
    j = torch.arange(ctx, device=c.full.device)
    ng = [torch.where(j >= k - 1, t[idx[:, :-1]].long(), c.rows) for k, t in zip(c.orders, c.ng_idx)]
    if c.sorted is not None:  # ostatni element listy: (bajty sąsiadów, długości dopasowania ucięte do kontekstu w oknie, maska)
        if c.sorted2 is not None:  # sąsiedzi o wspólnej historii klas; głosują prawdziwymi następnymi bajtami
            ng.append(c.sorted2.neighbors(c.full, idx[:, 1:], c.sorted_k, c.sorted2_m, max(c.sorted_limit, 0), c.sorted_cand))
        if c.sorted_limit >= 0:  # arena strumieniowa: cała przeszłość dozwolona, także sprzed okna — INNA metryka niż okna 128
            q = (idx[:, 1:] + c.sorted_shift).clamp(max=len(c.full) - 1) if c.sorted_shift else idx[:, 1:]
            ng.append(c.sorted.neighbors(c.full, q, c.sorted_k, c.sorted_m, c.sorted_limit, c.sorted_cand, idx[:, 1:] if c.sorted_shift else None))
        else:
            nb, ln, ok = c.sorted.neighbors(c.full, (idx[:, 1:] + c.sorted_shift).clamp(max=len(c.full) - 1), c.sorted_k, c.sorted_m, c.sorted_excl if off == 0 else 0)
            ng.append((nb, torch.minimum(ln, (j + 1)[None, :, None]), ok))
    return w[:, :-1], w[:, 1:], ng
