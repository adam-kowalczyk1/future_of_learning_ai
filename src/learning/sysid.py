"""Identyfikacja strukturalna ramienia 2-członowego metodą najmniejszych kwadratów — jeden przebieg po danych,
bez gradientu i bez sieci (TYLKO symulacja).

Zakładana struktura (wiedza wstępna): równania ruchu ramienia płaskiego w płaszczyźnie pionowej + tarcie lepkie
i Coulomba. Nieznane: 8 parametrów θ = (A, B, D, E, G1, G2, bv, tc), w których równania są LINIOWE, oraz opóźnienie
aktuacji (wybierane po najmniejszej reszcie). Przyspieszenia nie są mierzone: zamiast różniczkować zaszumioną
prędkość krok po kroku, równanie jest uśredniane po oknie W kroków (zmiana prędkości na końcach okna)."""
from dataclasses import replace

import torch
from torch import nn

from src.eval.controls import pid
from src.sim.arm import Arm, ArmParams, tasks

NAMES = ("A", "B", "D", "E", "G1", "G2", "bv", "tc")


def explore(arm: Arm, n: int, gen, noise=0.15, hist=None):
    """Te same dane co runda 0 modelu świata (train_wm): n epizodów PD o losowych wzmocnieniach + szum akcji."""
    q0, qt = tasks(n, gen)
    K = torch.cat([1 + 7 * torch.rand(n, 2, generator=gen), torch.zeros(n, 2), 0.05 + 0.25 * torch.rand(n, 2, generator=gen)], 1)
    return arm.rollout(pid(K, arm), q0, qt, gen, hist=hist, noise=noise)[2]


class IdentModel(nn.Module):
    """Zidentyfikowany symulator w interfejsie sieci-modelu świata (wejście feat_m, wyjście [Δq, Δdq] na krok sterowania),
    żeby politykę dało się uczyć w wyobraźni tym samym `train_policy`. Bez parametrów uczonych; różniczkowalny."""

    def __init__(s, arm: Arm, hist: int):
        super().__init__()
        assert hist >= arm.p.delay
        s.arm, s.hist = arm, hist

    def forward(s, f):
        p = s.arm.p
        q, dq, acts = torch.atan2(f[:, :2], f[:, 2:4]), 5 * f[:, 4:6], f[:, 6:] * p.umax  # acts = historia (hist akcji) + bieżąca akcja
        i = (s.hist - p.delay) * 2
        applied, q1, dq1 = acts[:, i : i + 2], q, dq  # akcja sprzed `delay` kroków (delay = 0 → bieżąca)
        for _ in range(p.sub):
            dq1 = (dq1 + p.dt / p.sub * s.arm.accel(q1, dq1, applied)).clamp(-100, 100)
            q1 = q1 + p.dt / p.sub * dq1
        return torch.cat([q1 - q, dq1 - dq], 1)


def _rows(q, dq, dv, W):
    """q, dq: (W, n, 2) obserwacje w oknie; dv: (n, 2) = (dq[t+W] - dq[t]) / (W·dt). Zwraca regresor (n, 2, 8)."""
    c2, s2 = torch.cos(q[..., 1]).mean(0), torch.sin(q[..., 1])
    c1, c12 = torch.cos(q[..., 0]).mean(0), torch.cos(q[..., 0] + q[..., 1]).mean(0)
    h1 = (-s2 * (2 * dq[..., 0] * dq[..., 1] + dq[..., 1] ** 2)).mean(0)
    h2 = (s2 * dq[..., 0] ** 2).mean(0)
    v, sg, z = dq.mean(0), torch.tanh(dq / 0.05).mean(0), torch.zeros_like(c1)
    r1 = torch.stack([dv[:, 0], 2 * c2 * dv[:, 0] + c2 * dv[:, 1] + h1, z, dv[:, 1], c1, c12, v[:, 0], sg[:, 0]], 1)
    r2 = torch.stack([z, c2 * dv[:, 0] + h2, dv[:, 1], dv[:, 0], z, c12, v[:, 1], sg[:, 1]], 1)
    return torch.stack([r1, r2], 1)


def identify(rec, p: ArmParams, W=5, max_delay=10):
    """rec: zapis z Arm.rollout (lista kroków (q_obs, dq_obs, buf, u)). Zwraca (Arm ze zidentyfikowanymi parametrami, info).
    Z `p` brane są tylko wielkości znane konstruktorowi: dt, liczba podkroków, długość epizodu, limit momentu, szum czujników."""
    q, dq, u = (torch.stack([r[i] for r in rec]).double() for i in (0, 1, 3))  # (T, n, 2)
    T = q.shape[0]
    starts = range(0, T - W, W)
    Y = torch.cat([_rows(q[t : t + W], dq[t : t + W], (dq[t + W] - dq[t]) / (W * p.dt), W) for t in starts]).reshape(-1, 8)
    best = None
    for d in range(max_delay + 1):
        up = torch.cat([torch.zeros(d, *u.shape[1:], dtype=u.dtype), u])  # up[t] = moment działający w kroku t (akcja sprzed d kroków)
        tau = torch.cat([up[t : t + W].mean(0) for t in starts]).reshape(-1, 1)
        th = torch.linalg.lstsq(Y, tau).solution
        res = ((Y @ th - tau) ** 2).mean().item()
        if best is None or res < best[0]:
            best = (res, d, th.flatten())
    res, d, th = best
    A, B, D, E, G1, G2, bv, tc = th.tolist()
    arm = Arm(replace(p, delay=d, bv=bv, tc=tc, ir=D - E, servo=False))
    arm.A, arm.B, arm.D, arm.G1, arm.G2 = A, B, D, G1, G2
    return arm, {"delay": d, "reszta": res, "theta": dict(zip(NAMES, (round(x, 5) for x in th.tolist()))), "probek": Y.shape[0]}


def true_theta(arm: Arm) -> dict:
    return dict(zip(NAMES, (arm.A, arm.B, arm.D, arm.D - arm.p.ir, arm.G1, arm.G2, arm.p.bv, arm.p.tc)))
