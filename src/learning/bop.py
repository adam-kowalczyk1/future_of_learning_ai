"""Trening wag jednobitowych BEZ wag ukrytych (Iteracja 58).

Bop (Helwegen i in. 2019): stan = bit wagi + średnia krocząca gradientu m; bit przerzucany, gdy gradient konsekwentnie
pcha przeciw jego znakowi. Tu próg jest bezskalowy: w każdym tensorze przerzucany jest ułamek `frac` bitów o największym
zgodnym |m| (harmonogram ułamka pełni rolę harmonogramu lr).

Poprawka krzywizną (hipoteza Alien def3488f45a89eab): przerzucane naraz bity oddziałują na siebie. Jedno dodatkowe przejście
gradientu w sieci z przerzuconymi kandydatami daje różnicę g' − g (iloczyn hesjan–wektor wzdłuż ruchu d, krok 1 — legalny,
bo w + d też jest siecią binarną). Przewidywana zmiana straty przypisana bitowi i: a_i = d_i·m_i + ½·d_i·(g'_i − g_i);
zostają tylko przerzucenia z a_i < 0.
"""
import torch


class BitFlip:
    def __init__(s, params, gamma=0.1):
        s.params, s.gamma = list(params), gamma
        s.m = [torch.zeros_like(p) for p in s.params]
        s.log = []  # (rzeczywista zmiana straty, przewidywanie liniowe, przewidywanie kwadratowe) dla pełnego zbioru kandydatów
        s.flips = 0

    @torch.no_grad()
    def step(s, frac, loss=None, closure=None):
        """Po loss.backward(). closure() liczy stratę i gradienty w bieżących wagach (na tym samym wsadzie) — tryb z poprawką."""
        ds, gs = [], []
        for p, m in zip(s.params, s.m):
            m.mul_(1 - s.gamma).add_(p.grad, alpha=s.gamma)
            score = (m * p).flatten()  # > 0: gradient pcha przeciw znakowi bitu
            k = max(1, int(frac * score.numel()))
            thr = score.topk(k).values[-1].clamp(min=0)
            d = torch.where((m * p >= thr) & (m * p > 0), -2 * p, torch.zeros_like(p))
            ds.append(d)
            gs.append(p.grad.clone())
            p.add_(d)
        if closure is None:
            s.flips += sum(int((d != 0).sum()) for d in ds)
            return
        with torch.enable_grad():
            loss2 = closure()
        lin = sum(float((d * g).sum()) for d, g in zip(ds, gs))
        quad = sum(float((d * 0.5 * (g + p.grad)).sum()) for d, g, p in zip(ds, gs, s.params))
        s.log.append((float(loss2) - float(loss), lin, quad))
        for p, m, d, g in zip(s.params, s.m, ds, gs):
            a = d * m + 0.5 * d * (p.grad - g)
            bad = (d != 0) & (a >= 0)  # przerzucenie, które po uwzględnieniu pozostałych nie obniża straty: cofnij
            p.sub_(torch.where(bad, d, torch.zeros_like(d)))
            s.flips += int(((d != 0) & ~bad).sum())
