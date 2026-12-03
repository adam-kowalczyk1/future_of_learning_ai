"""Przesiewanie STRUKTUR regulatora po krótkim treningu (Iteracja 81; TYLKO symulacja, ramię 2-członowe, sterowanie momentem).

Struktura = (skład akcji, pamięć akcji, szerokość sieci): akcja = sieć | PD + sieć | kompensacja grawitacji z modelu nominalnego + sieć
| PD + kompensacja + sieć; polityka widzi albo nie widzi historii własnych akcji; 16 albo 64 neurony.
Każda struktura uczona gradientem przez różniczkowalny symulator z fizyką losowaną z zakresu treningowego (inne ramię co krok).
W punktach kontrolnych (10%, 20%, 100% kroków) zapisywane są: średni koszt J w zakresie treningowym, koszty poza zakresem
(średnia i 90. percentyl po ramionach × zadaniach), koszt na ramieniu „serwo” (strefa martwa, tarcie Stribecka, enkoder).
Zadania i szum czujników jak w zamrożonym ewaluatorze (src/eval/arm_eval.py). Użycie: scripts/arm_screen.py --struct 0 --seed 0
"""
import argparse
import itertools
import json
import sys
import time

import torch
import torch.nn.functional as F
from torch import nn

sys.path.insert(0, ".")
from src.eval.arm_eval import NOISE_SEED, test_J, test_tasks  # noqa: E402
from src.learning.sysid import IdentModel  # noqa: E402
from src.learning.world_model import feat_m, feat_p, mlp  # noqa: E402
from src.sim.arm import HI, LO, Arm, ArmParams  # noqa: E402
from src.sim.arm_dr import sample_arms  # noqa: E402

HIST, KP, KD = 10, 4.0, 0.3
STRUCTS = list(itertools.product(("nn", "pd", "ff", "pdff"), (True, False), (16, 64)))
ap = argparse.ArgumentParser()
ap.add_argument("--struct", type=int, required=True)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--steps", type=int, default=600)
ap.add_argument("--checkpoints", default="60,120,600")
ap.add_argument("--threads", type=int, default=2)
ap.add_argument("--kp", type=float, default=KP, help="wzmocnienie proporcjonalne członu PD (Iteracja 82)")
ap.add_argument("--kd", type=float, default=KD)
ap.add_argument("--tag", default="s81", help="przedrostek pliku wyniku")
ap.add_argument("--pd_ramp", default="", help="a,b: waga członu PD rośnie liniowo od 0 do 1 między ułamkami a i b liczby kroków treningu; przy ocenie zawsze 1 (Iteracja 84)")
ap.add_argument("--rate_pen", type=float, default=1e-2, help="waga kary za zmianę momentu między krokami (Iteracja 85); domyślnie jak dotąd")
ap.add_argument("--grid", type=int, default=0, help="1 = dodatkowo koszt na zaplanowanej siatce opóźnienie × tarcie lepkie (reszta nominalna)")
ap.add_argument("--factors", type=int, default=0, help="1 = dodatkowo koszt przy JEDNYM czynniku poza zakresem (opóźnienie / masy / tarcia), reszta nominalna")
a = ap.parse_args()
torch.set_num_threads(a.threads)
kind, mem, width = STRUCTS[a.struct]
gen = torch.Generator().manual_seed(1000 * a.seed + a.struct)
torch.manual_seed(1000 * a.seed + a.struct)
nominal, umax = Arm(), ArmParams().umax
train_models = [IdentModel(arm, HIST) for arm in sample_arms(16, 100)]
val_in, val_out, servo = sample_arms(12, 200), sample_arms(12, 300, ood=True), Arm(ArmParams(servo=True))
pi = mlp(12 + 2 * HIST, width, 2)


ALPHA = [1.0]  # waga członu PD (harmonogram w treningu, 1 przy ocenie)
RAMP = tuple(float(v) for v in a.pd_ramp.split(",")) if a.pd_ramp else None


def act(q, dq, qt, buf):
    """Zwraca (moment po ograniczeniu, wkład sieci)."""
    net = umax * torch.tanh(pi(feat_p(q, dq, qt, buf if mem else torch.zeros_like(buf), umax)))
    u = net
    if "pd" in kind:
        u = u + ALPHA[0] * (a.kp * (qt - q) - a.kd * dq)
    if "ff" in kind:
        u = u + nominal.gravity(qt)
    return u.clamp(-umax, umax), net


def costs(arm):
    q0, qt = test_tasks()
    with torch.no_grad():
        return arm.rollout(lambda q, dq, t, buf: act(q, dq, t, buf)[0], q0, qt, torch.Generator().manual_seed(NOISE_SEED), hist=HIST)[0]


P0 = ArmParams()
ONE = {"delay": [Arm(ArmParams(delay=d)) for d in (2, 3, 7, 8, 9)],
       "mass": [Arm(ArmParams(m1=P0.m1 * x, m2=P0.m2 * y)) for x, y in ((0.7, 0.7), (1.35, 1.35), (0.7, 1.35), (1.35, 0.7))],
       "fric": [Arm(ArmParams(bv=P0.bv * x, tc=P0.tc * y)) for x, y in ((0.55, 0.55), (1.65, 1.65), (0.55, 1.65), (1.65, 0.55))]}


GRID = {f"grid_d{d}_b{b}": Arm(ArmParams(delay=d, bv=P0.bv * b)) for d in (5, 8) for b in (0.45, 1.0, 1.8)}


def snapshot():
    keep, ALPHA[0] = ALPHA[0], 1.0  # ocena zawsze z pełnym członem PD
    jin = torch.stack([costs(m) for m in val_in])
    jout = torch.stack([costs(m) for m in val_out])
    res = {"in_mean": round(jin.mean().item(), 5), "out_mean": round(jout.mean().item(), 5), "out_q90": round(jout.flatten().quantile(0.9).item(), 5),
            "out_worst_arm": round(jout.mean(1).max().item(), 5), "servo": round(costs(servo).mean().item(), 5), "nominal": round(costs(nominal).mean().item(), 5)} | (
        {f"one_{k}": round(torch.stack([costs(m) for m in v]).mean().item(), 5) for k, v in ONE.items()} | {"out_per_arm": [round(x, 5) for x in jout.mean(1).tolist()]} if a.factors else {})
    if a.grid:
        res |= {k: round(costs(m).mean().item(), 5) for k, m in GRID.items()}
    ALPHA[0] = keep
    return res


cps, out, t0 = {int(c) for c in a.checkpoints.split(",")}, {}, time.perf_counter()
opt = torch.optim.Adam(pi.parameters(), 1e-3)
B, H = 256, 60
for it in range(1, a.steps + 1):
    if RAMP is not None:
        ALPHA[0] = min(1.0, max(0.0, ((it - 1) / a.steps - RAMP[0]) / max(RAMP[1] - RAMP[0], 1e-9)))
    model = train_models[torch.randint(0, len(train_models), (), generator=gen).item()]
    q = LO + (HI - LO) * torch.rand(B, 2, generator=gen)
    dq = 0.5 * torch.randn(B, 2, generator=gen)
    buf = 0.2 * umax * torch.randn(B, 2 * HIST, generator=gen)
    qt = LO + (HI - LO) * torch.rand(B, 2, generator=gen)
    hold = torch.rand(B, generator=gen) < 0.3  # 30% startów: cel tuż obok (nauka utrzymywania pozycji), jak w train_policy
    qt = torch.where(hold[:, None], q + 0.05 * torch.randn(B, 2, generator=gen), qt)
    loss, up = 0.0, buf[:, -2:]
    for _ in range(H):
        u, net = act(q, dq, qt, buf)
        d = model(feat_m(q, dq, buf, u, umax))
        q, dq = q + d[:, :2], (dq + d[:, 2:]).clamp(-20, 20)
        buf = torch.cat([buf[:, 2:], u], 1)
        loss = loss + F.smooth_l1_loss(q, qt, beta=0.05) + 1e-3 * (net / umax).pow(2).mean() + a.rate_pen * ((u - up) / umax).pow(2).mean()
        up = u
    opt.zero_grad()
    (loss / H).backward()
    nn.utils.clip_grad_norm_(pi.parameters(), 1.0)
    opt.step()
    if it in cps:
        out[it] = snapshot() | {"train_s": round(time.perf_counter() - t0, 1)}
        print(f"struktura {a.struct} {STRUCTS[a.struct]} seed {a.seed} krok {it}: {out[it]}", flush=True)
assert abs(costs(nominal).mean().item() - test_J(nominal, lambda: (lambda q, dq, t, buf: act(q, dq, t, buf)[0]), hist=HIST)[0]) < 1e-3  # ta sama miara co zamrożony ewaluator
json.dump({"struct": a.struct, "desc": {"akcja": kind, "pamiec": mem, "szerokosc": width}, "seed": a.seed, "kp": a.kp, "kd": a.kd, "checkpoints": out}, open(f"logs/{a.tag}_{a.struct:02d}_s{a.seed}.json", "w"))
