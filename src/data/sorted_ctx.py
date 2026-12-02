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
from pydivsufsort import divsufsort, kasai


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


class SortedAll:
    """Magazyn strumieniowy (Iteracja 55): w porządku są WSZYSTKIE konteksty korpusu, a sąsiad jest ważny tylko wtedy,
    gdy leży w przeszłości zapytania (p < t, opcjonalnie p < limit). Ta sama reguła w treningu i w ocenie: model
    przewiduje bajt t, znając wszystko przed t — także wcześniejszą część walidacji (uczenie w trakcie czytania, bez gradientu).
    Sąsiedzi rangi r to wycinek porządku wokół r; długość wspólnego sufiksu z k-tym sąsiadem = minimum tablicy LCP na odcinku."""

    def __init__(s, data: np.ndarray, device="cpu"):
        n = len(data)
        rev = np.ascontiguousarray(data[::-1]).copy()
        sa = divsufsort(rev)
        lcp = kasai(rev, sa)  # lcp[i] = wspólny prefiks sufiksów sa[i], sa[i+1] = wspólny sufiks kontekstów rang i, i+1
        t = (n - sa).astype(np.int32)  # ranga → pozycja kontekstu (1..n)
        rank = np.zeros(n + 1, dtype=np.int32)
        rank[t] = np.arange(n, dtype=np.int32)
        s.n = n
        s.pos, s.rank = torch.from_numpy(t).to(device), torch.from_numpy(rank).to(device)
        s.lcp = torch.from_numpy(np.minimum(lcp, 255).astype(np.uint8)).to(device)

    def neighbors(s, full: torch.Tensor, t: torch.Tensor, K=8, M=21, limit=0, cand=0, past_of=None):
        """Zwraca (b, l, keep) o kształcie t.shape + (4K,): po 2K kandydatów z każdej strony, ważnych pierwsze K z przeszłości.
        cand > 2K: tylu kandydatów na stronę, wynik ściśnięty do 2K miejsc. Gdy K przeszłych sąsiadów mieści się w oknie
        kandydatów, cechy zależą WYŁĄCZNIE od przeszłości; przy małym oknie liczba znalezionych sąsiadów zależy też od tego,
        ile przyszłych kontekstów leży w porządku pomiędzy (kanał informacji o przyszłości — do audytu używać cand ≥ 128)."""
        C = max(cand, 2 * K)
        off = torch.arange(1, C + 1, device=t.device)
        r = s.rank[t].long()[..., None]
        j = torch.cat([r - off, r + off], -1)
        p = s.pos[j.clamp(0, s.n - 1)].long()
        bound = (t if past_of is None else past_of)[..., None]  # past_of: kontrola negatywna — sąsiedzi innej pozycji, ale nadal z przeszłości celu
        ok = (j >= 0) & (j < s.n) & (p < (bound if not limit else bound.clamp(max=limit)))
        lb = s.lcp[(r - off).clamp(0, s.n - 1)].long().cummin(-1).values  # min(L[r−1..r−k])
        la = s.lcp[(r + off - 1).clamp(0, s.n - 1)].long().cummin(-1).values  # min(L[r..r+k−1])
        ok &= torch.cat([ok[..., :C].cumsum(-1), ok[..., C:].cumsum(-1)], -1) <= K
        nb, ln = full[p.clamp(max=s.n - 1)].long(), torch.cat([lb, la], -1).clamp(max=M) * ok
        if C > 2 * K:  # ściśnięcie: z każdej strony zostaje K miejsc zawierających wszystkich ważnych sąsiadów
            sel = torch.cat([ok[..., :C].long().topk(K, -1).indices, C + ok[..., C:].long().topk(K, -1).indices], -1)
            nb, ln, ok = nb.gather(-1, sel), ln.gather(-1, sel), ok.gather(-1, sel)
        return nb, ln, ok
