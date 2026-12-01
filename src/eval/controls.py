"""ZAMROŻONE kontrole negatywne dla robotyki: regulator PID i jego strojenie przy trzech budżetach danych.
Nie edytować: sumy kontrolne w src/eval/FROZEN.sha256.

- PID-50: 50 epizodów strojenia (ten sam budżet co metoda uczona).
- PID-oracle: 55 000 epizodów — górna granica klasy PID na danym obiekcie.
- Z członem wyprzedzającym `ff` (np. grawitacja z prawdziwego modelu): PD + kompensacja jako referencja klasyczna.
"""
import torch

from src.sim.arm import Arm, tasks


def pid(K, arm: Arm, ff=None):
    """K: (n,6) = Kp1,Kp2,Ki1,Ki2,Kd1,Kd2; anty-windup przez obcięcie członu całkującego do limitu momentu."""
    dt, umax = arm.p.dt, arm.p.umax
    I = torch.zeros(K.shape[0], 2)

    def ctrl(q, dq, qt, buf):
        nonlocal I
        e = qt - q
        ui = (K[:, 2:4] * (I + e * dt)).clamp(-umax, umax)
        I = torch.where(K[:, 2:4] > 0, ui / K[:, 2:4].clamp(min=1e-9), I)
        u = K[:, 0:2] * e + ui - K[:, 4:6] * dq
        return u + ff(qt) if ff else u

    return ctrl


K_LO, K_HI = torch.tensor([0.3, 0.3, 0.1, 0.1, 0.01, 0.01]).log(), torch.tensor([40.0, 40, 60, 60, 3, 3]).log()


def sample_K(n, gen):
    return (K_LO + (K_HI - K_LO) * torch.rand(n, 6, generator=gen)).exp()


def eval_K(arm: Arm, K, q0, qt, gen, ff=None):
    c, m = K.shape[0], q0.shape[0]
    J, _, _ = arm.rollout(pid(K.repeat_interleave(m, 0), arm, ff), q0.repeat(c, 1), qt.repeat(c, 1), gen)
    return J.view(c, m).mean(1)


def tune_pid_50(arm: Arm, gen):
    """6 losowych kandydatów × 5 zadań, potem 4 perturbacje najlepszego × 5 zadań = 50 epizodów."""
    q0, qt = tasks(5, gen)
    K1 = sample_K(6, gen)
    J1 = eval_K(arm, K1, q0, qt, gen)
    K2 = K1[J1.argmin()] * (0.5 * torch.randn(4, 6, generator=gen)).exp()
    J2 = eval_K(arm, K2, q0, qt, gen)
    K, J = torch.cat([K1, K2]), torch.cat([J1, J2])
    return K[J.argmin()]


def tune_pid_oracle(arm: Arm, gen, ff=None):
    """4000 losowych × 10 zadań + 3 rundy po 500 perturbacji najlepszego = 55 000 epizodów."""
    q0, qt = tasks(10, gen)
    K = sample_K(4000, gen)
    J = eval_K(arm, K, q0, qt, gen, ff)
    best, bj = K[J.argmin()], J.min()
    for sig in (0.3, 0.15, 0.07):
        K = best * (sig * torch.randn(500, 6, generator=gen)).exp()
        J = eval_K(arm, K, q0, qt, gen, ff)
        if J.min() < bj:
            best, bj = K[J.argmin()], J.min()
    return best
