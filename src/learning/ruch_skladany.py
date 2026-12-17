"""E26.1B: modele, które składają ruch przedmiotu z osobnych dotyków. Te same wejścia co `ruch_swiata.Model` (M0); bez sił z symulatora, bez pojęcia chwytu i bez reguły podnoszenia.
  Suma      (M1)  każdy dotyk i każdy punkt bryły daje własny ruch przedmiotu; ruchy się dodają. Różni się od M0 tylko tym, że nic nie miesza dotyków ze sobą.
  Uklad     (M2)  każdy dotyk daje siłę w swoim punkcie; siły i momenty się dodają; 3 poprawki tą samą siecią. Dotyki wpływają na siebie tylko przez ruch przedmiotu: po poprawce każdy widzi, ile jeszcze w niego wchodzi.
  UkladMiesz (kontrola) to samo co M2 (wejścia, 3 poprawki, liczba parametrów), ale dotyki są najpierw zlewane w jeden opis i mieszane siecią, jak w M0. Bez składania."""
import torch
import torch.nn as nn

from .ruch_swiata import S_, obrot, styki


def mlp(a, h, b):
    q = nn.Sequential(nn.Linear(a, h), nn.SiLU(), nn.Linear(h, h), nn.SiLU(), nn.Linear(h, b)); q[-1].weight.data *= 0.1; q[-1].bias.data *= 0; return q


def _najblizsze(c, R, P, g0, g1, jaw, ile):
    j = torch.cdist(g0, c[:, None] + P[:, ::4] @ R.transpose(1, 2)).amin(-1).topk(ile, largest=False).indices[..., None].expand(-1, -1, 3)
    return torch.gather(g0, 1, j), torch.gather(g1, 1, j), torch.gather(jaw.expand(len(c), -1, -1), 1, j[..., :2])


class Suma(nn.Module):
    def __init__(s, h=150, hb=96, ile=32):
        super().__init__(); s.ile, s.a, s.b = ile, mlp(23, h, 6), mlp(7, hb, 6)

    def forward(s, c, R, dc, dR, P, Nn, kt, g0, g1, jaw):
        g0, g1, jaw = _najblizsze(c, R, P, g0, g1, jaw, s.ile); p, n, d, _ = styki(c, R, P, Nn, g0); r = p - c[:, None]; u = g1 - g0; pop = lambda r: dc[:, None] + r - r @ dR
        f = torch.cat([((g0 - p) / S_).clamp(-3, 3), n, (d / 0.005).clamp(-4, 4)[..., None], (((g1 - p) * n).sum(-1) / 0.005).clamp(-4, 4)[..., None], u / S_, r / 0.03, pop(r) / S_, (g0[..., 2:] / 0.03).clamp(-1, 4), p[..., 2:] / 0.03, jaw, torch.exp(-d.abs() / 0.003)[..., None], (u * n).sum(-1, keepdim=True) / S_], -1)
        q = torch.gather(P, 1, kt[..., None].expand(-1, -1, 3)) @ R.transpose(1, 2); y = (s.a(f) * torch.exp(-(g0 - p).norm(dim=-1) / 0.02)[..., None]).sum(1) / 8 + s.b(torch.cat([q / 0.03, (c[:, None, 2:] + q[..., 2:]) / 0.03, pop(q) / S_], -1)).mean(1)
        return c + S_ * y[:, :3], obrot(0.15 * y[:, 3:]) @ R


class Uklad(nn.Module):
    miesza = False

    def __init__(s, h=140, hb=96, ile=32, poprawek=3, norma=False):
        super().__init__(); s.ile, s.poprawek, s.norma = ile, poprawek, norma
        if s.miesza:
            s.a, s.b, s.o = mlp(25, h, 64), mlp(10, hb, 32), mlp(2 * 64 + 2 * 32, h, 6)
        else:
            s.a, s.b = mlp(25, h, 4), mlp(10, hb, 3)

    def forward(s, c, R, dc, dR, P, Nn, kt, g0, g1, jaw):
        g0, g1, jaw = _najblizsze(c, R, P, g0, g1, jaw, s.ile); u, Pk = g1 - g0, torch.gather(P, 1, kt[..., None].expand(-1, -1, 3)); Rt = R.transpose(1, 2); cn, Rn = c, R
        for _ in range(s.poprawek):
            p, n, d, i = styki(cn, Rn, P, Nn, g1); b = torch.gather(P, 1, i[..., None].expand(-1, -1, 3)) @ Rt; b0 = c[:, None] + b; r = p - cn[:, None]; e = g1 - p; d0 = ((g0 - b0) * n).sum(-1)  # d0: ile wchodził na początku kroku; e: ile wchodzi teraz, po dotychczasowych poprawkach
            f = torch.cat([(e / S_).clamp(-3, 3), n, (d / 0.005).clamp(-4, 4)[..., None], (d0 / 0.005).clamp(-4, 4)[..., None], u / S_, r / 0.03, (dc[:, None] + b - b @ dR) / S_, (p - b0) / S_, (g1[..., 2:] / 0.03).clamp(-1, 4), p[..., 2:] / 0.03, jaw, torch.exp(-d.abs() / 0.003)[..., None]], -1)
            q0, q = Pk @ Rt, Pk @ Rn.transpose(1, 2); X = cn[:, None] + q; fb = torch.cat([q / 0.03, X[..., 2:] / 0.03, (dc[:, None] + q0 - q0 @ dR) / S_, (X - c[:, None] - q0) / S_], -1); w = torch.exp(-e.norm(dim=-1) / 0.02)[..., None]
            if s.miesza:
                h, z = s.a(f) * w, s.b(fb); y = s.o(torch.cat([h.sum(1) / 8, h.amax(1), z.mean(1), z.amax(1)], -1)); v, m = y[:, :3], y[:, 3:]
            else:
                o = s.a(f) * w; F1, F2 = o[..., :3] + o[..., 3:] * n, s.b(fb); mi = 1 + w.sum(1) if s.norma else 8  # norma: średnia po dotykach, żeby wynik nie zależał od gęstości punktów palca
                v = F1.sum(1) / mi + F2.mean(1); m = torch.linalg.cross(r / 0.03, F1).sum(1) / mi + torch.linalg.cross(q / 0.03, F2).mean(1)
            cn, Rn = cn + S_ * v, obrot(S_ / 0.03 * m) @ Rn
        return cn, Rn


class UkladMiesz(Uklad):
    miesza = True
