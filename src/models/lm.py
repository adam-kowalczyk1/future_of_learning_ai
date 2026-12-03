"""Bajtowy Transformer (pre-norm, RMSNorm) z opcjami: wagi ternarne + aktywacje b-bit (QAT/STE) oraz
haszowane osadzenia n-gramów dodawane do wejścia (pamięć adresowana kontekstem, start od zer) oraz
tablice ZLICZEŃ n-gramów dodawane do logitów (późna fuzja: sieć uczy się reszty względem statystyk zliczonych
jednym przebiegiem po danych; wagi mieszania zależą od liczności kontekstów)."""
from dataclasses import dataclass

import torch
import torch.nn.functional as F
from torch import nn

from src.data.corpus import VAL_CTX


@dataclass
class LMConfig:
    d: int = 96
    layers: int = 4
    heads: int = 4
    ctx: int = 128
    wq: str = "fp"  # "fp" | "ternary" | "bin" (bity ±1 bez wag ukrytych, optymalizator BitFlip) | "binste" (bity przez STE z wag ukrytych)
    aq: int = 0  # bity aktywacji na wejściu warstw liniowych; 0 = FP
    n_tables: int = 0  # liczba tablic n-gramów (po jednej na rząd)
    table_rows: int = 0  # wierszy na tablicę (+1 wiersz „brak kontekstu”)
    n_counts: int = 0  # liczba tablic zliczeń (po jednej na rząd; te same wiersze co tablice uczone)
    sorted_k: int = 0  # > 0: czytnik posortowanych kontekstów (sąsiadów na stronę); wejście = ostatni element listy ng
    sorted_m: int = 21
    sorted2_c: int = 0  # > 0: drugi czytnik (magazyn posortowany po klasach bajtów), tyle kanałów; wejście = przedostatni element ng
    sorted2_m: int = 40
    sorted_out: bool = False  # czytnik pamięci głosuje wprost w LOGITACH (skalarna waga na długość dopasowania) zamiast na wejściu (Iteracja 70)
    sorted_c: int = 0  # > 0: czytnik sfaktoryzowany — c kanałów skalarnych wag zależnych od długości dopasowania (Iteracja 55)


class RMSNorm(nn.Module):
    def __init__(s, d):
        super().__init__()
        s.g = nn.Parameter(torch.ones(d))

    def forward(s, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + 1e-6) * s.g


class QLinear(nn.Linear):
    """wq=ternary: wagi {-1,0,+1}·skala (absmean, STE). aq=b: wejście b-bitowe (absmax na token, STE).
    Schemat BitLinear z BitNet b1.58 odtworzony z pamięci [NOT VERIFIED względem kodu Microsoftu]."""

    def __init__(s, i, o, wq, aq):
        super().__init__(i, o, bias=False)
        s.wq, s.aq = wq, aq
        s.norm = RMSNorm(i) if (wq != "fp" or aq) else nn.Identity()
        s.sc = i**-0.5  # stała skala wag jednobitowych
        if wq == "bin":  # same znaki; zero nie występuje
            s.weight.data = torch.where(s.weight.data >= 0, 1.0, -1.0)

    def forward(s, x):
        w = s.weight
        x = s.norm(x)
        if s.aq:
            q = 2 ** (s.aq - 1) - 1
            sc = q / x.abs().amax(-1, keepdim=True).clamp(min=1e-5)
            x = x + ((x * sc).round().clamp(-q - 1, q) / sc - x).detach()
        if s.wq == "bin":
            w = w * s.sc
        elif s.wq == "binste":
            w = (w + (torch.where(w >= 0, 1.0, -1.0) * s.sc - w).detach())
        if s.wq == "ternary":
            sc = 1.0 / w.abs().mean().clamp(min=1e-5)
            w = w + ((w * sc).round().clamp(-1, 1) / sc - w).detach()
        return F.linear(x, w)


class Block(nn.Module):
    def __init__(s, c: LMConfig):
        super().__init__()
        s.h, s.n1, s.n2 = c.heads, RMSNorm(c.d), RMSNorm(c.d)
        s.qkv, s.proj = QLinear(c.d, 3 * c.d, c.wq, c.aq), QLinear(c.d, c.d, c.wq, c.aq)
        s.fc1, s.fc2 = QLinear(c.d, 4 * c.d, c.wq, c.aq), QLinear(4 * c.d, c.d, c.wq, c.aq)

    def forward(s, x):
        B, T, D = x.shape
        q, k, v = s.qkv(s.n1(x)).view(B, T, 3, s.h, D // s.h).permute(2, 0, 3, 1, 4)
        att = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + s.proj(att.transpose(1, 2).reshape(B, T, D))
        return x + s.fc2(F.gelu(s.fc1(s.n2(x))))


class ByteLM(nn.Module):
    def __init__(s, c: LMConfig):
        super().__init__()
        s.cfg = c
        s.emb, s.pos = nn.Embedding(256, c.d), nn.Embedding(max(c.ctx, VAL_CTX), c.d)
        s.blocks = nn.ModuleList(Block(c) for _ in range(c.layers))
        s.nf, s.head = RMSNorm(c.d), nn.Linear(c.d, 256, bias=False)
        s.ng = nn.ModuleList(nn.Embedding(c.table_rows + 1, c.d) for _ in range(c.n_tables))
        for e in s.ng:
            nn.init.zeros_(e.weight)  # start identyczny z modelem bez tablic
        if c.sorted_k:  # czytnik: wzmocnienie zależne od długości dopasowania × wiersz macierzy wyjściowej dla bajtu sąsiada
            s.sw, s.sl = nn.Embedding(c.sorted_m + 1, 1 if c.sorted_out else (c.sorted_c or c.d)), nn.Embedding(c.sorted_m + 1, c.d)
            nn.init.zeros_(s.sw.weight)
            if c.sorted_c:  # losowe wzmocnienia kanałów łamią symetrię między kanałami
                s.sa = nn.Parameter(torch.randn(c.sorted_c, c.d))
            nn.init.zeros_(s.sl.weight)  # start identyczny z modelem bez czytnika
        if c.sorted2_c:
            s.sw2, s.sl2 = nn.Embedding(c.sorted2_m + 1, c.sorted2_c), nn.Embedding(c.sorted2_m + 1, c.d)
            nn.init.zeros_(s.sw2.weight)
            nn.init.zeros_(s.sl2.weight)
            s.sa2 = nn.Parameter(torch.randn(c.sorted2_c, c.d))
        s.cnt = []  # tablice zliczeń [wiersze + 1, 256] z src.data.counts.build_counts (dane, nie parametry)
        s.row_grads = None  # lista = tryb optymalizatora wierszowego: forward dopisuje (indeksy, odczytane wiersze)
        s.mix = nn.Linear(c.n_counts, c.n_counts) if c.n_counts else None
        s.prior_floor = None  # kontrola Iteracji 66: dolne ograniczenie log-prawdopodobieństwa pojedynczego rzędu (łagodzi „weto” priorytetu)
        s.count_interp, s.count_mu = False, 2.0  # kontrola Iteracji 66: priorytet z wygładzaniem interpolowanym (rząd niższy jako baza)
        s.bag = 1  # rozmiar worka na wejściu (Iteracja 71); 1 = zwykły model bajtowy
        s.wordkeys = None  # funkcja: bajty okna → lista indeksów dla OSTATNICH tablic s.ng (klucze słów i klas słów; Iteracja 73)
        s.reader_scale = 1.0  # waga wkładu czytników pamięci na wejściu; harmonogram w treningu (Iteracja 60), przy ocenie 1
        s.prior_scale = 1.0  # waga priorytetu ze zliczeń na wyjściu; harmonogram w treningu (Iteracja 59), przy ocenie zawsze 1
        if s.mix is not None:  # start: średnia geometryczna ekspertów n-gramowych, bez zależności od liczności
            nn.init.zeros_(s.mix.weight)
            nn.init.constant_(s.mix.bias, 1 / c.n_counts)

    def forward(s, x, ng=(), loo=None):
        """loo = cele (B×T) w treningu: z tablic zliczeń odejmowane jest własne wystąpienie pary (kontekst, cel),
        żeby cecha w treningu miała ten sam rozkład co na danych spoza zliczeń (leave-one-out)."""
        if s.wordkeys is not None:  # cechy liczone z samych bajtów okna — te same w treningu i w każdej ocenie
            wk = s.wordkeys(x)
            ng = [*ng[: len(s.ng) - len(wk)], *wk]
        T = x.shape[1] // s.bag  # bag > 1 (Iteracja 71): faza superpozycji — worek kolejnych bajtów uśredniony w jedną pozycję pnia
        h = s.emb(x) + s.pos(torch.arange(T, device=x.device)) if s.bag == 1 else s.emb(x)
        for e, i in zip(s.ng, ng):
            r = e(i)
            if s.row_grads is not None and torch.is_grad_enabled():  # gradient względem odczytanych wierszy zamiast całej tablicy
                s.row_grads.append((i, r.requires_grad_(True)))
            h = h + r
        if s.bag > 1:  # średnia po worku (bajt + jego n-gramy), potem pozycja worka; czytniki pamięci i zliczenia nieobsługiwane
            h = h.view(x.shape[0], T, s.bag, -1).mean(2) + s.pos(torch.arange(T, device=x.device))
        if s.cfg.sorted2_c:  # drugi czytnik: te same głosy, ale sąsiedzi z porządku po klasach
            nb, ln, ok = ng[-2]
            g = ((F.one_hot(ln, s.cfg.sorted2_m + 1).to(h.dtype) @ s.sw2.weight) * ok[..., None]).transpose(-1, -2)
            votes = torch.zeros(*g.shape[:-1], 256, device=g.device, dtype=g.dtype).scatter_add_(-1, nb[:, :, None, :].expand_as(g), g)
            h = h + s.reader_scale * (((votes @ s.head.weight) * (s.sa2 * s.cfg.d**0.5)).sum(-2) + s.sl2(ln.max(-1).values))
        if s.cfg.sorted_k and not s.cfg.sorted_out:
            nb, ln, ok = ng[-1]
            # wagi wg długości dopasowania przez one-hot × macierz: wsteczne przejście nn.Embedding przy milionie indeksów
            # w 22 wiersze zajmowało na MPS ok. 210 ms na krok (pomiar 2026-12-02), ta postać ok. 11 ms; funkcja ta sama
            gain = F.one_hot(ln, s.cfg.sorted_m + 1).to(h.dtype) @ s.sw.weight
            if s.cfg.sorted_c:  # głosy sąsiadów rozrzucone na 256 bajtów (na kanał), potem jedno mnożenie przez macierz wyjściową
                g = (gain * ok[..., None]).transpose(-1, -2)  # B×T×C×S
                votes = torch.zeros(*g.shape[:-1], 256, device=g.device, dtype=g.dtype).scatter_add_(-1, nb[:, :, None, :].expand_as(g), g)
                h = h + s.reader_scale * (((votes @ s.head.weight) * (s.sa * s.cfg.d**0.5)).sum(-2) + s.sl(ln.max(-1).values))
            else:
                h = h + s.reader_scale * ((gain * s.head.weight[nb] * (ok[..., None] * s.cfg.d**0.5)).sum(-2) + s.sl(ln.max(-1).values))
        for b in s.blocks:
            h = b(h)
        out = s.head(s.nf(h))
        if s.cfg.sorted_k and s.cfg.sorted_out:  # głosy sąsiadów dodawane do logitów: gotowa podpowiedź na wyjściu
            nb, ln, ok = ng[-1]
            g = (F.one_hot(ln, s.cfg.sorted_m + 1).to(out.dtype) @ s.sw.weight).squeeze(-1) * ok
            out = out + s.reader_scale * torch.zeros_like(out).scatter_add_(-1, nb, g)
        if s.mix is not None:
            cn = torch.stack([t[i] for t, i in zip(s.cnt, ng)], 2)  # B×T×K×256
            if loo is not None:
                cn = (cn - F.one_hot(loo, 256)[:, :, None]).clamp_(min=0)
            n = cn.sum(-1, keepdim=True)
            if s.count_interp:  # jeden dobrze wygładzony rozkład: każdy rząd cofa się do niższego (mu pseudoobserwacji), skalar alfa uczony
                pr = torch.full_like(cn[:, :, 0], 1 / 256)
                for k in range(cn.shape[2]):
                    pr = (cn[:, :, k] + s.count_mu * pr) / (n[:, :, k] + s.count_mu)
                out = out + s.prior_scale * s.palpha * torch.log(pr)
            else:
                lp = torch.log(cn + 1 / 256) - torch.log(n + 1)  # wygładzenie: jedna pseudoobserwacja o rozkładzie równomiernym
                if s.prior_floor is not None:
                    lp = lp.clamp(min=-s.prior_floor)
                out = out + s.prior_scale * (s.mix(torch.log1p(n.squeeze(-1)) / 10).unsqueeze(-1) * lp).sum(2)
        return out


def cost(model: ByteLM) -> dict:
    """Analityczny bilans: parametry, bity wag (ternary liczone po 2 bity), FLOPs na token (w przód i trening)."""
    c = model.cfg
    n_mat = c.layers * 12 * c.d * c.d
    n_other = sum(p.numel() for p in model.parameters()) - n_mat
    bits = {"ternary": 2, "bin": 1, "binste": 1}.get(c.wq, 16) * n_mat + 16 * n_other
    fwd = c.layers * (24 * c.d * c.d + 4 * c.ctx * c.d) + 2 * 256 * c.d + c.n_tables * c.d
    fwd += 2 * c.sorted2_c * 256 * c.d + 2 * c.sorted2_c * c.d
    fwd += (2 * c.sorted_c * 256 * c.d + 2 * c.sorted_c * c.d) if c.sorted_c else 4 * c.sorted_k * c.d  # czytnik: głosy × macierz wyjściowa albo 2K sąsiadów × d
    fwd += c.n_counts * 3 * 256 + 2 * c.n_counts**2  # zliczenia: log, mnożenie i dodawanie na bajt i rząd + mieszanie
    count_mb = c.n_counts * (c.table_rows + 1) * 256 * 4 / 1e6  # gęste float32 (format treningowy)
    return {"n_mat": n_mat, "n_other": n_other, "bits": bits, "mbytes": round(bits / 8e6, 3), "count_mbytes": round(count_mb, 3), "flops_fwd_tok": fwd, "flops_train_tok": 3 * fwd}
