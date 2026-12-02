"""Posortowane konteksty („uczenie przez sortowanie”, Iteracja 54).

Kontekst pozycji t = bajty data[:t]; „następny bajt” = data[t]. Sortujemy wszystkie konteksty leksykograficznie
po ODWRÓCONYM kontekście (tablica sufiksów odwróconego korpusu), więc sąsiedzi w porządku to konteksty treningowe
o najdłuższym wspólnym sufiksie z zapytaniem. Magazyn = wyłącznie konteksty treningowe (1 ≤ t < split).

Struktury (wszystko int32/uint8, na urządzeniu):
  tpos[j] — pozycja t j-tego kontekstu treningowego w porządku posortowanym,
  lo[t]   — indeks w tpos najbliższego kontekstu treningowego ŚCIŚLE poniżej zapytania t (dla t treningowego: własny − 1),
            hi = lo + 1 (+1 dla t treningowego, żeby pominąć siebie).
Długość dopasowania liczona wprost porównaniem spakowanych bajtów (bloki po 7, do M ≤ 21), więc nie potrzeba tablicy LCP.
"""
import numpy as np
import torch
from pydivsufsort import divsufsort


class SortedCtx:
    def __init__(s, data: np.ndarray, split: int, device="cpu"):
        n = len(data)
        sa = divsufsort(np.ascontiguousarray(data[::-1]).copy())  # sufiks odwróconego korpusu od i ↔ kontekst t = n − i
        t = (n - sa).astype(np.int64)  # konteksty w porządku posortowanym; t = n (pełny korpus) nie ma następnego bajtu
        is_tr = (t >= 1) & (t < split)
        cnt = np.cumsum(is_tr)  # liczba kontekstów treningowych na pozycjach ≤ r
        lo = np.empty(n + 1, dtype=np.int32)
        lo[t] = cnt - 1 - is_tr  # treningowy: własny indeks − 1; pozostałe: najbliższy treningowy poniżej
        s.n_train = int(cnt[-1])
        s.tpos = torch.from_numpy(t[is_tr].astype(np.int32)).to(device)
        s.lo = torch.from_numpy(lo).to(device)
        s.split = split
        pk = np.zeros(n + 1, dtype=np.int64)  # pk[t] = 7 bajtów przed t (data[t−1] najbardziej znaczący): dopasowanie liczone blokami
        for m in range(1, 8):
            pk[m:] |= data[: n + 1 - m].astype(np.int64) << (8 * (7 - m))
        s.pk = torch.from_numpy(pk).to(device)

    def neighbors(s, full: torch.Tensor, t: torch.Tensor, K=8, M=21, excl=0):
        """t: pozycje zapytań (dowolny kształt). Zwraca (b, l, keep) o kształcie t.shape + (2K,):
        następny bajt sąsiada, długość wspólnego sufiksu (0..M), maska ważności.
        excl > 0: sąsiedzi bliżej niż excl bajtów od zapytania są pomijani (dla zapytań treningowych — żeby magazyn
        nie zawierał własnego dokumentu, tak jak przy walidacji); bierzemy wtedy 2K kandydatów na stronę i pierwsze K ważnych."""
        C = 2 * K if excl else K
        k = torch.arange(C, device=t.device)
        lo = s.lo[t].long()[..., None]
        hi = lo + 1 + ((t >= 1) & (t < s.split)).long()[..., None]
        j = torch.cat([lo - k, hi + k], -1)  # (..., 2C): najpierw strona „poniżej”, potem „powyżej”, od najbliższych
        ok = (j >= 0) & (j < s.n_train)
        p = s.tpos[j.clamp(0, s.n_train - 1)].long()
        if excl:
            ok &= (p - t[..., None]).abs() >= excl
            r = torch.cat([ok[..., :C].cumsum(-1), ok[..., C:].cumsum(-1)], -1)
            ok &= r <= K
        tt = t[..., None].expand_as(p)
        l, run = torch.zeros_like(p), ok.clone()
        for blk in range((M + 6) // 7):  # wspólny sufiks blokami po 7 bajtów: XOR spakowanych bajtów, liczba równych bajtów od góry
            v = s.pk[(tt - 7 * blk).clamp(min=0)] ^ s.pk[(p - 7 * blk).clamp(min=0)]
            e = sum((v < (1 << (56 - 8 * j))).long() for j in range(1, 8))
            l += e * run
            run &= e == 7
        l = torch.minimum(torch.minimum(l, tt), p).clamp(max=M)  # początek korpusu: nie więcej bajtów, niż istnieje
        return full[p].long(), l, ok
