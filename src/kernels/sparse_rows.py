"""Optymalizator wierszowy dla tablic n-gramów: aktualizuje tylko wiersze użyte w bieżącym wsadzie.

Zmierzone wąskie gardło (Iteracja 36): gęsty AdamW czyta i zapisuje CAŁE tablice w każdym kroku (28 B na parametr,
705 MB na krok przy 4 × 65 537 × 96), choć gradient jest niezerowy tylko w wierszach użytych przez wsad.

Tutaj gradient liczony jest względem ODCZYTANYCH wierszy (gęsty gradient tablicy w ogóle nie powstaje), sumowany po
powtórzeniach indeksu i stosowany do wierszy unikalnych. Każdy wiersz ma własny zegar Adama, przesuwany tylko wtedy,
gdy wiersz jest użyty: dla wiersza używanego w każdym kroku wynik jest identyczny z gęstym Adamem; dla rzadkich
wierszy momenty nie wygasają między użyciami (inna semantyka niż gęsty Adam — lr tablic wymaga własnego strojenia)."""
import torch

BYTES_PER_PARAM = 28  # jak w src/profile/energy.py: odczyt wagi, 2 momentów i gradientu + zapis wagi i 2 momentów (FP32)


class LazyRowAdam:
    def __init__(s, tables: list[torch.Tensor], betas=(0.9, 0.95), eps=1e-8):
        s.tables, (s.b1, s.b2), s.eps = tables, betas, eps
        s.m, s.v = [torch.zeros_like(w) for w in tables], [torch.zeros_like(w) for w in tables]
        s.clock = [torch.zeros(w.shape[0], 1, device=w.device) for w in tables]
        s.rows_touched, s.steps = 0, 0  # do rachunku ruchu bajtów

    @torch.no_grad()
    def step(s, rows, lr: float):
        """rows: po jednej parze na tablicę — (indeksy wierszy B×T, gradient straty względem odczytanych wierszy B×T×d)."""
        s.steps += 1
        for w, m, v, clock, (idx, g) in zip(s.tables, s.m, s.v, s.clock, rows):
            u, inv = torch.unique(idx.reshape(-1), return_inverse=True)
            G = torch.zeros(len(u), w.shape[1], device=w.device, dtype=w.dtype).index_add_(0, inv, g.reshape(-1, w.shape[1]))
            t = clock[u] + 1
            mu, vu = m[u].mul_(s.b1).add_(G, alpha=1 - s.b1), v[u].mul_(s.b2).addcmul_(G, G, value=1 - s.b2)
            m[u], v[u], clock[u] = mu, vu, t
            w[u] -= lr * (mu / (1 - s.b1**t)) / ((vu / (1 - s.b2**t)).sqrt() + s.eps)
            s.rows_touched += len(u)

    def bytes_per_step(s) -> float:
        """Średni ruch pamięci optymalizatora tablic na krok (zliczony z unikalnych wierszy; + 8 B zegara na wiersz)."""
        return s.rows_touched / max(s.steps, 1) * (s.tables[0].shape[1] * BYTES_PER_PARAM + 8)
