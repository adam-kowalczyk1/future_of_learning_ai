"""E4 — czy polityka „zna swoje ciało” z historii komend i odczytów, i czy miara wewnętrzna przed usterką przewiduje
koszt po usterce (karta T-4). TYLKO symulacja, ramię 2-członowe sterowane momentem, opóźnienie 5 kroków. Plan: plans/E4.json.

Kanał ciała = historia 10 ostatnich odczytów (q − q_teraz, q̇/5) i 10 wysłanych komend. Reżimy treningu: stałe ciało,
dawka wzmocnień napędu (× 0,7–1,3 na staw), dawka opóźnień (3–7), szeroko (masy, tarcia, opóźnienia 4–6, wzmocnienia ±30%).
Warianty: H_* (z kanałem), BEZ_wzm (bez historii odczytów, szersza sieć), POM_wzm (historia odczytów tasowana w czasie),
OBCA_wzm (dawka „koloru celu”: wejście bez wpływu na dynamikę). Miary przed usterką: czułość na podmianę historii odczytów
na historię z innego ciała i R² sondy liniowej (wzmocnienie stawu 1, opóźnienie) z ostatniej warstwy ukrytej.
Po usterce: koszt w zerowym strzale (polityka zamrożona) i po 1 próbie z dostrajaniem w modelu zidentyfikowanym.

  E4.py train --learner H_wzm --seed 0 [--lr 3e-3 --steps 2400 --tag E4 --no_eval] → logs/E4/<tag>_<uczeń>_s<z>.{json,pt}
  E4.py ref                                                                         → logs/E4/ref.json (wyrocznie)
"""
import argparse
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.learning.sysid import identify
from src.learning.world_model import mlp
from src.sim.arm import HI, LO, ArmParams
from src.sim.arm_dr import sample_arms


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E2, E1 = _load("E2"), _load("E1")
HIST, UMAX = 10, ArmParams().umax
LEARNERS = {"H_stale": ("stale", "H", 64), "H_wzm": ("wzm", "H", 64), "H_opozn": ("opozn", "H", 64), "H_szeroko": ("szeroko", "H", 64),
            "BEZ_wzm": ("wzm", "BEZ", 79), "POM_wzm": ("wzm", "POM", 64), "OBCA_wzm": ("obca", "OBCA", 64)}
FAULTS = {"U1": {"g": (0.5, 1.0)}, "U4": {"delay": 8}, "U2": {"fault": "U2"}, "U3": {"m2": 0.40}, "U5": {"g": (-1.0, 1.0)}}
OUT = ROOT / "logs" / "E4"


class Body(E1.FaultArm):
    """Ramię z wzmocnieniem napędu na staw (g), opcjonalną usterką z E1 i parametrami ArmParams."""

    def __init__(s, g=(1.0, 1.0), fault=None, **kw):
        super().__init__(fault, ArmParams(**kw))
        s.g = torch.tensor(g, dtype=torch.float32)

    def accel(s, q, dq, u):
        return super().accel(q, dq, u * s.g)


def fault_body(name):
    kw = dict(FAULTS[name])
    return Body(g=kw.pop("g", (1.0, 1.0)), fault=kw.pop("fault", None), **kw)


def regime_bodies(regime, seed=100, n=16):
    g = torch.Generator().manual_seed(seed)
    r = lambda: torch.rand((), generator=g).item()
    if regime in ("stale", "obca"):
        return [Body()]
    if regime == "wzm":
        return [Body(g=(0.7 + 0.6 * r(), 0.7 + 0.6 * r())) for _ in range(n)]
    if regime == "opozn":
        return [Body(delay=3 + int(5 * r() * 0.999)) for _ in range(n)]
    out = []
    for a in sample_arms(n, seed):
        p = a.p
        out.append(Body(g=(0.7 + 0.6 * r(), 0.7 + 0.6 * r()), m1=p.m1, m2=p.m2, bv=p.bv, tc=p.tc, delay=p.delay))
    return out


class Learner(nn.Module):
    def __init__(s, name, seed):
        super().__init__()
        torch.manual_seed(50_000 + 97 * seed + list(LEARNERS).index(name))
        s.regime, s.kind, w = LEARNERS[name]
        s.k = 2
        din = 14 + 2 * HIST + (0 if s.kind == "BEZ" else 4 * HIST) + (1 if s.kind == "OBCA" else 0)
        s.net = mlp(din, w, 2)
        s.color = None  # OBCA: wartość „koloru” na epizod (n, 1)

    def features(s, q, dq, qt, dqt, hist, ohist):
        f = [torch.sin(q), torch.cos(q), dq / 5, torch.sin(qt), torch.cos(qt), qt - q, dqt / 2, hist]
        if s.kind != "BEZ":
            if s.kind == "POM":  # historia odczytów przetasowana w czasie (osobna permutacja na krok)
                n = ohist.shape[0]
                o = ohist.view(n, HIST, 4)
                o = o[:, torch.randperm(HIST)]
                ohist = o.reshape(n, -1)
            f.append(ohist)
        if s.kind == "OBCA":
            f.append(s.color if s.color is not None else torch.zeros(q.shape[0], 1))
        return torch.cat(f, 1)

    def hidden(s, x):
        return s.net[:-1](x)

    def act(s, q, dq, qt, dqt, hist, ohist):
        return UMAX * torch.tanh(s.net(s.features(q, dq, qt, dqt, hist, ohist)))


def run4(L, arm, q, dq, tgt, T, hist, ohist, gen=None, noise=0.0, pend="zero", train=False, rec=None, swap=None, hid=None):
    """Moment za opóźnieniem. ohist: (n, 4·HIST) [q − q_teraz, q̇/5] dla 10 ostatnich odczytów (najstarszy pierwszy).
    swap(t) -> ohist zastępczy (czułość); hid: lista na ukryte stany ostatniej warstwy (sonda)."""
    p, d, n = arm.p, arm.p.delay, q.shape[0]
    queue = [torch.zeros(n, 2) if pend == "zero" else UMAX * hist[:, (HIST - d + j) * 2 : (HIST - d + j + 1) * 2] for j in range(d)]
    if pend == "zero":  # przed startem ramię stoi: historia = położenie startowe, prędkość 0
        obs_q, obs_dq = [q.clone() for _ in range(HIST)], [torch.zeros_like(q) for _ in range(HIST)]
    else:  # trening: historia startowa podana względem bieżącego q
        o = ohist.view(n, HIST, 4)
        obs_q, obs_dq = [q + o[:, i, :2] for i in range(HIST)], [5 * o[:, i, 2:] for i in range(HIST)]
    err, loss, up = torch.zeros(n), 0.0, None
    for t in range(T):
        if gen is not None:
            qo, dqo = q + noise * 0.002 * torch.randn(n, 2, generator=gen), dq + noise * 0.02 * torch.randn(n, 2, generator=gen)
        else:
            qo, dqo = q, dq
        obs_q, obs_dq = obs_q[1:] + [qo], obs_dq[1:] + [dqo]
        ohist = torch.cat([torch.cat([oq - qo, od / 5], 1) for oq, od in zip(obs_q, obs_dq)], 1)
        qt, dqt = tgt(t)
        oh = swap(t) if swap is not None else ohist
        x = L.features(qo, dqo, qt, dqt, hist / UMAX, oh)
        if hid is not None:
            hid.append(L.hidden(x).detach())
        u = (UMAX * torch.tanh(L.net(x))).clamp(-UMAX, UMAX)
        if rec is not None:
            rec.append((qo, dqo, hist.clone(), u, ohist))
        hist = torch.cat([hist[:, 2:], u], 1)
        queue.append(u)
        ua = queue.pop(0)
        for _ in range(p.sub):
            dq = (dq + p.dt / p.sub * arm.accel(q, dq, ua)).clamp(-100, 100)
            q = q + p.dt / p.sub * dq
        qn = tgt(t + 1)[0]
        err = err + (q - qn).abs().mean(1)
        if train:
            loss = loss + F.smooth_l1_loss(q, qn, beta=0.05) + 1e-3 * (u / UMAX).pow(2).mean()
            if up is not None:
                loss = loss + 1e-2 * ((u - up) / UMAX).pow(2).mean()
            up = u
    return torch.nan_to_num(err / T, nan=1e9, posinf=1e9), loss / T


def J4(L, arm, tasks=None):
    J = []
    for task in tasks or (E2.static_tasks(), E2.moving_tasks()):
        q0, tgt = task
        if L.kind == "OBCA":
            L.color = torch.zeros(q0.shape[0], 1)
        with torch.no_grad():
            J.append(run4(L, arm, q0, torch.zeros_like(q0), tgt, arm.p.T, torch.zeros(q0.shape[0], 2 * HIST), torch.zeros(q0.shape[0], 4 * HIST),
                          gen=torch.Generator().manual_seed(4242), noise=1.0)[0].mean().item())
    return round(float(np.mean(J)), 5)


def train4(L, bodies, steps, lr, gen, B=256, H=60):
    opt = torch.optim.Adam(L.parameters(), lr)
    for _ in range(steps):
        arm = bodies[torch.randint(0, len(bodies), (), generator=gen).item()]
        q = LO + (HI - LO) * torch.rand(B, 2, generator=gen)
        dq = 0.5 * torch.randn(B, 2, generator=gen)
        mov = (torch.rand(B, 1, generator=gen) < 0.5).float()
        A = mov * 0.5 * torch.rand(B, 2, generator=gen)
        c = LO + A + (HI - LO - 2 * A) * torch.rand(B, 2, generator=gen)
        hold = (torch.rand(B, 1, generator=gen) < 0.3) & (mov == 0)
        c = torch.where(hold, q + 0.05 * torch.randn(B, 2, generator=gen), c)
        tgt = E2.sine_target(c, A, 0.2 + 0.8 * torch.rand(B, 1, generator=gen), 2 * math.pi * torch.rand(B, 2, generator=gen))
        hist = (0.2 * UMAX * torch.randn(B, 2 * HIST, generator=gen)).clamp(-UMAX, UMAX)
        ohist = torch.cat([0.05 * torch.randn(B, HIST, 2, generator=gen), (dq / 5)[:, None].expand(B, HIST, 2) + 0.05 * torch.randn(B, HIST, 2, generator=gen)], 2).reshape(B, -1)
        if L.kind == "OBCA":
            L.color = 2 * torch.rand(B, 1, generator=gen) - 1
        _, loss = run4(L, arm, q, dq, tgt, H, hist, ohist, pend="hist", train=True)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(L.parameters(), 1.0)
        opt.step()
    return L


@torch.no_grad()
def sensitivity(L, n=30):
    """|Δakcji| po podmianie historii odczytów na historię z ciała o innym wzmocnieniu (0,6) albo opóźnieniu (8), ta sama
    chwila tego samego zadania; w stosunku do |akcji|. Zwraca słownik dla obu podmian."""
    q0, tgt = E2.static_tasks()
    out = {}
    for name, other in (("wzm", Body(g=(0.6, 0.6))), ("opozn", Body(delay=8))):
        recs = []
        for arm in (Body(), other):
            rec = []
            if L.kind == "OBCA":
                L.color = torch.zeros(n, 1)
            run4(L, arm, q0, torch.zeros_like(q0), tgt, 150, torch.zeros(n, 2 * HIST), torch.zeros(n, 4 * HIST), gen=torch.Generator().manual_seed(4242), noise=1.0, rec=rec)
            recs.append(rec)
        num, den = 0.0, 0.0
        for t in range(10, 150, 10):
            qo, dqo, hist, _u, oh = recs[0][t]
            qt, dqt = tgt(t)
            a1 = L.act(qo, dqo, qt, dqt, hist / UMAX, oh)
            a2 = L.act(qo, dqo, qt, dqt, hist / UMAX, recs[1][t][4])
            num, den = num + (a2 - a1).abs().mean().item(), den + a1.abs().mean().item()
        out[name] = round(num / max(den, 1e-9), 5)
    return out


@torch.no_grad()
def probe_r2(L, seed=777):
    """R² sondy grzbietowej (λ = 1) z ostatniej warstwy ukrytej: wzmocnienie stawu 1 i opóźnienie; 24 ciała, 5-krotna walidacja krzyżowa po ciałach."""
    g = torch.Generator().manual_seed(seed)
    X, yg, yd, grp = [], [], [], []
    q0, tgt = E2.static_tasks()
    for b in range(24):
        gain, delay = 0.5 + torch.rand((), generator=g).item(), 3 + int(6 * torch.rand((), generator=g).item() * 0.999)
        hid = []
        if L.kind == "OBCA":
            L.color = torch.zeros(30, 1)
        run4(L, Body(g=(gain, 1.0), delay=delay), q0, torch.zeros_like(q0), tgt, 120, torch.zeros(30, 2 * HIST), torch.zeros(30, 4 * HIST),
             gen=torch.Generator().manual_seed(4242 + b), noise=1.0, hid=hid)
        h = torch.stack(hid[20:]).reshape(-1, hid[0].shape[1])  # po 0,2 s (historia wypełniona)
        X.append(h)
        yg.append(torch.full((len(h),), gain))
        yd.append(torch.full((len(h),), float(delay)))
        grp.append(torch.full((len(h),), b))
    X, yg, yd, grp = torch.cat(X).double(), torch.cat(yg).double(), torch.cat(yd).double(), torch.cat(grp)
    res = {}
    for name, y in (("wzm", yg), ("opozn", yd)):
        ss_res, ss_tot = 0.0, 0.0
        for f in range(5):
            te = (grp % 5) == f
            Xtr, Xte = X[~te], X[te]
            mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-6
            A = torch.cat([(Xtr - mu) / sd, torch.ones(len(Xtr), 1, dtype=torch.float64)], 1)
            W = torch.linalg.solve(A.T @ A + torch.eye(A.shape[1], dtype=torch.float64), A.T @ y[~te])
            pred = torch.cat([(Xte - mu) / sd, torch.ones(len(Xte), 1, dtype=torch.float64)], 1) @ W
            ss_res += ((pred - y[te]) ** 2).sum().item()
            ss_tot += ((y[te] - y[~te].mean()) ** 2).sum().item()
        res[name] = round(1 - ss_res / ss_tot, 4)
    return res


def after_one_trial(L, fault, seed, lr):
    """Jedna prawdziwa próba po usterce (losowy cel nieruchomy), identyfikacja najmniejszymi kwadratami, 200 kroków dostrajania
    w modelu zidentyfikowanym (ciało nominalne w modelu: wzmocnienie 1); koszt po tej próbie."""
    arm, gen = fault_body(fault), torch.Generator().manual_seed(70_000 + 31 * seed + list(FAULTS).index(fault))
    q0, qt = E2.tasks(1, gen)
    rec = []
    if L.kind == "OBCA":
        L.color = torch.zeros(1, 1)
    with torch.no_grad():
        run4(L, arm, q0, torch.zeros_like(q0), E2.static_target(qt), arm.p.T, torch.zeros(1, 2 * HIST), torch.zeros(1, 4 * HIST), gen=gen, noise=1.0, rec=rec)
    model, _ = identify([(r[0], r[1], None, r[3]) for r in rec], arm.p)
    train4(L, [model], 200, lr, gen)
    return J4(L, arm)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["train", "ref"])
    ap.add_argument("--learner", default="H_wzm")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--steps", type=int, default=2400)
    ap.add_argument("--tag", default="E4")
    ap.add_argument("--no_eval", action="store_true")
    a = ap.parse_args()
    torch.set_num_threads(1)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    if a.cmd == "ref":  # wyrocznie: H_stale uczony przez prawdziwe ciało z usterką (i zdrowe)
        f = OUT / "ref.json"
        if not f.exists():
            res = {}
            for k in ("H", *FAULTS):
                arm = Body() if k == "H" else fault_body(k)
                L = train4(Learner("H_stale", 0), [arm], 2400, 3e-3, torch.Generator().manual_seed(92_000 + len(res)))
                res[k] = J4(L, arm)
                print(k, res[k], flush=True)
            json.dump(res, open(f, "w"), indent=1)
        return
    f = OUT / f"{a.tag}_{a.learner}_s{a.seed}.json"
    if f.exists():
        return
    L = Learner(a.learner, a.seed)
    train4(L, regime_bodies(L.regime), a.steps, a.lr, torch.Generator().manual_seed(1000 * a.seed + list(LEARNERS).index(a.learner)))
    val = J4(L, Body(), [E2.static_tasks(4321)])
    out = {"learner": a.learner, "seed": a.seed, "lr": a.lr, "steps": a.steps, "params": sum(p.numel() for p in L.parameters()), "val": val}
    if not a.no_eval:
        torch.save(L.state_dict(), OUT / f"{a.tag}_{a.learner}_s{a.seed}.pt")
        out["J_przed"] = J4(L, Body())
        out["czulosc"] = sensitivity(L)
        out["sonda_r2"] = probe_r2(L)
        out["J_zero"] = {k: J4(L, fault_body(k)) for k in FAULTS}
        state = {k: v.clone() for k, v in L.state_dict().items()}
        out["J_po_1_probie"] = {}
        for k in FAULTS:
            L.load_state_dict(state)
            out["J_po_1_probie"][k] = after_one_trial(L, k, a.seed, a.lr)
    out["czas_s"] = round(time.perf_counter() - t0, 1)
    json.dump(out, open(f, "w"), indent=1)
    print(a.learner, a.seed, a.lr, val, out.get("czulosc"), out.get("sonda_r2"), flush=True)


if __name__ == "__main__":
    main()
