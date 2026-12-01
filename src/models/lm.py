"""Bajtowy Transformer (pre-norm, RMSNorm) z opcjami: wagi ternarne + aktywacje b-bit (QAT/STE) oraz
haszowane osadzenia n-gramów dodawane do wejścia (pamięć adresowana kontekstem, start od zer)."""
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
    wq: str = "fp"  # "fp" albo "ternary"
    aq: int = 0  # bity aktywacji na wejściu warstw liniowych; 0 = FP
    n_tables: int = 0  # liczba tablic n-gramów (po jednej na rząd)
    table_rows: int = 0  # wierszy na tablicę (+1 wiersz „brak kontekstu”)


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

    def forward(s, x):
        w = s.weight
        x = s.norm(x)
        if s.aq:
            q = 2 ** (s.aq - 1) - 1
            sc = q / x.abs().amax(-1, keepdim=True).clamp(min=1e-5)
            x = x + ((x * sc).round().clamp(-q - 1, q) / sc - x).detach()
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

    def forward(s, x, ng=()):
        h = s.emb(x) + s.pos(torch.arange(x.shape[1], device=x.device))
        for e, i in zip(s.ng, ng):
            h = h + e(i)
        for b in s.blocks:
            h = b(h)
        return s.head(s.nf(h))


def cost(model: ByteLM) -> dict:
    """Analityczny bilans: parametry, bity wag (ternary liczone po 2 bity), FLOPs na token (w przód i trening)."""
    c = model.cfg
    n_mat = c.layers * 12 * c.d * c.d
    n_other = sum(p.numel() for p in model.parameters()) - n_mat
    bits = (2 if c.wq == "ternary" else 16) * n_mat + 16 * n_other
    fwd = c.layers * (24 * c.d * c.d + 4 * c.ctx * c.d) + 2 * 256 * c.d + c.n_tables * c.d
    return {"n_mat": n_mat, "n_other": n_other, "bits": bits, "mbytes": round(bits / 8e6, 3), "flops_fwd_tok": fwd, "flops_train_tok": 3 * fwd}
