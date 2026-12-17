"""Policies. Each maps Observation -> action index. Learned models are trained only on self-collected transitions."""
import numpy as np
import torch

from env import ACTIONS, CFG, E

T = CFG["train"]


def c0_random(rng):
    return lambda o: int(rng.integers(len(ACTIONS)))


def c1_constant(i=2):
    """Any of 0.25 / 1.00 is an optimal history-free constant (50 % of cases, 0 % of pairs)."""
    return lambda o: i


def c2_analytic(o):
    """Hand-written system identification: displacement is proportional to the impulse, so scale the probe outcome."""
    return int(np.argmin([abs(o.probe_dx_mm * u / o.probe_u - o.goal_mm) for u in ACTIONS]))


def c3_threshold(o):
    """Hand-written rule: small probe displacement -> strong push, large -> weak push. Threshold = midpoint of 20 and 80 mm."""
    return 2 if o.probe_dx_mm < 50.0 else 0


def _net(seed, n_in):
    g = torch.Generator().manual_seed(seed); h = T["hidden"]
    net = torch.nn.Sequential(torch.nn.Linear(n_in, h), torch.nn.Tanh(), torch.nn.Linear(h, h), torch.nn.Tanh(), torch.nn.Linear(h, 1))
    for p in net.parameters():
        p.data = torch.randn(p.shape, generator=g) / (p.shape[-1] ** 0.5) if p.dim() > 1 else torch.zeros(p.shape)
    return net


class Learned:
    """Small MLP from scratch. kind='predict' (M1/M0): (probe_u, probe_dx, nuisance, next_u) -> next displacement; the hand-written part is only 'pick the action whose predicted displacement is closest to the goal'.
    kind='reward' (M1-Q): same inputs -> observed 0/1 hit, greedy choice; no goal comparison is programmed. memory=False (M0): the probe outcome is replaced by 0 in training and at test."""

    def __init__(s, seed, kind="predict", memory=True):
        s.kind, s.memory, s.net, s.loss = kind, memory, _net(seed, 4), []

    def _x(s, o, u):
        return [o.probe_u, o.probe_dx_mm / 100.0 if s.memory else 0.0, o.nuisance, u]

    def fit(s, data):
        """data: list of dicts with keys obs, u, dx_obs_mm (noisy), hit (noisy)."""
        X = torch.tensor([s._x(q["obs"], q["u"]) for q in data], dtype=torch.float32); y = torch.tensor([[q["dx_obs_mm"] / 100.0 if s.kind == "predict" else float(q["hit"])] for q in data], dtype=torch.float32)
        op = torch.optim.AdamW(s.net.parameters(), lr=T["lr"], weight_decay=T["weight_decay"])
        for k in range(T["steps"]):
            for g in op.param_groups:
                g["lr"] = T["lr"] * 0.5 * (1 + np.cos(np.pi * k / T["steps"]))
            L = ((s.net(X) - y) ** 2).mean(); op.zero_grad(); L.backward(); op.step()
            if k % 50 == 0 or k == T["steps"] - 1:
                s.loss.append((k, float(L.detach())))
        return s

    @torch.no_grad()
    def outputs(s, o):
        return s.net(torch.tensor([s._x(o, u) for u in ACTIONS], dtype=torch.float32))[:, 0].numpy()

    def __call__(s, o):
        y = s.outputs(o)
        return int(np.argmin(np.abs(100.0 * y - o.goal_mm))) if s.kind == "predict" else int(np.argmax(y))
