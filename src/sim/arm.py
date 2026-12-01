"""Symulator 2-członowego ramienia w płaszczyźnie pionowej: wsadowy, PyTorch, półjawny Euler (TYLKO symulacja).

Grawitacja, tarcie lepkie i Coulomba, limit momentu, opóźnienie aktuacji, szum czujników. Opcja `servo`:
strefa martwa momentu, tarcie Stribecka, enkoder 12-bit i prędkość z różnicy odczytów (parametry rzędu
wielkości, niezmierzone na żadnym serwie). Epizod = T kroków po dt; metryka liczona na PRAWDZIWYM stanie.
"""
import math
from dataclasses import dataclass

import torch


@dataclass
class ArmParams:
    l1: float = 0.12
    l2: float = 0.14
    m1: float = 0.25
    m2: float = 0.20
    ir: float = 0.01  # bezwładność wirnika odbita na staw
    bv: float = 0.2  # tarcie lepkie
    tc: float = 0.03  # tarcie Coulomba (w ruchu)
    delay: int = 5  # prawdziwe opóźnienie aktuacji [kroki]
    noise: float = 1.0  # mnożnik szumu czujników (0,002 rad; 0,02 rad/s)
    servo: bool = False
    db: float = 0.08  # strefa martwa momentu [N·m]
    ts: float = 0.09  # tarcie statyczne [N·m]
    enc: float = 2 * math.pi / 4096  # rozdzielczość enkodera [rad]
    dt: float = 0.01
    sub: int = 5
    T: int = 300
    umax: float = 1.5


LO, HI = torch.tensor([0.2, -1.8]), torch.tensor([2.9, 1.8])


def tasks(n, gen):
    """Losowe pary (start, cel) w przestrzeni stawów."""
    return LO + (HI - LO) * torch.rand(n, 2, generator=gen), LO + (HI - LO) * torch.rand(n, 2, generator=gen)


class Arm:
    def __init__(s, p: ArmParams | None = None):
        s.p = p = p or ArmParams()
        lc1, lc2 = p.l1 / 2, p.l2 / 2
        s.A = p.m1 * p.l1**2 / 12 + p.m2 * p.l2**2 / 12 + p.m1 * lc1**2 + p.m2 * (p.l1**2 + lc2**2) + p.ir
        s.B = p.m2 * p.l1 * lc2
        s.D = p.m2 * p.l2**2 / 12 + p.m2 * lc2**2 + p.ir
        s.G1, s.G2 = (p.m1 * lc1 + p.m2 * p.l1) * 9.81, p.m2 * lc2 * 9.81

    def gravity(s, q):
        c12 = torch.cos(q[:, 0] + q[:, 1])
        return torch.stack([s.G1 * torch.cos(q[:, 0]) + s.G2 * c12, s.G2 * c12], 1)

    def accel(s, q, dq, u):
        p = s.p
        c2, s2 = torch.cos(q[:, 1]), torch.sin(q[:, 1])
        m11, m12, m22 = s.A + 2 * s.B * c2, s.D - p.ir + s.B * c2, s.D
        h = torch.stack([-s.B * s2 * (2 * dq[:, 0] * dq[:, 1] + dq[:, 1] ** 2), s.B * s2 * dq[:, 0] ** 2], 1)
        if p.servo:
            u = torch.sign(u) * (u.abs() - p.db).clamp(min=0)
            fr = p.bv * dq + torch.tanh(dq / 0.05) * (p.tc + (p.ts - p.tc) * torch.exp(-((dq / 0.1) ** 2)))
        else:
            fr = p.bv * dq + p.tc * torch.tanh(dq / 0.05)
        r = u - h - s.gravity(q) - fr
        det = m11 * m22 - m12**2
        return torch.stack([(m22 * r[:, 0] - m12 * r[:, 1]) / det, (m11 * r[:, 1] - m12 * r[:, 0]) / det], 1)

    def rollout(s, ctrl, q0, qt, gen, hist=None, noise=0.0):
        """ctrl(q_obs, dq_obs, qt, buf) -> u; buf = `hist` ostatnich akcji (najstarsza pierwsza), domyślnie hist = delay.
        Zwraca: J na epizod (średni |q - q*| po czasie i stawach), błąd z ostatnich 0,5 s, zapis (obs, buf, u)."""
        p, n = s.p, q0.shape[0]
        H = hist or p.delay
        L = max(p.delay, H)
        q, dq, eps, acts = q0.clone(), torch.zeros(n, 2), torch.zeros(n, 2), torch.zeros(n, L * 2)
        err, fin, rec, qprev = torch.zeros(n), torch.zeros(n), [], None
        for t in range(p.T):
            qo = q + p.noise * 0.002 * torch.randn(n, 2, generator=gen)
            dqo = dq + p.noise * 0.02 * torch.randn(n, 2, generator=gen)
            if p.servo:
                qo = torch.round(qo / p.enc) * p.enc
                dqo = (qo - qprev) / p.dt if t else torch.zeros(n, 2)
                qprev = qo
            buf = acts[:, -H * 2 :]
            u = ctrl(qo, dqo, qt, buf)
            if noise:
                eps = 0.9 * eps + noise * torch.randn(n, 2, generator=gen)
                u = u + eps
            u = u.clamp(-p.umax, p.umax)
            rec.append((qo, dqo, buf, u))
            applied = acts[:, (L - p.delay) * 2 : (L - p.delay) * 2 + 2]  # akcja sprzed `delay` kroków
            acts = torch.cat([acts[:, 2:], u], 1)
            for _ in range(p.sub):
                dq = (dq + p.dt / p.sub * s.accel(q, dq, applied)).clamp(-100, 100)
                q = q + p.dt / p.sub * dq
            e = (q - qt).abs().mean(1)
            err += e
            if t >= p.T - 50:
                fin += e
        return torch.nan_to_num(err / p.T, nan=1e9, posinf=1e9), torch.nan_to_num(fin / 50, nan=1e9, posinf=1e9), rec
