"""Iteracja 61 (TYLKO symulacja): czy kolejność podania podpowiedzi ma znaczenie także w sterowaniu?
Polityka neuronowa uczona w symulatorze zidentyfikowanym z 5 epizodów; podpowiedź = kompensacja grawitacji z tego modelu
dodawana do wyjścia polityki: wcale (none), od pierwszego kroku (start), włączana między 30% a 50% kroków (late).
Przykład: .venv/bin/python scripts/arm_order.py --policy_steps 600 --out logs/o61_600.json
"""
import argparse
import json
import statistics as st
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.eval.arm_eval import test_J
from src.learning.sysid import IdentModel, explore, identify
from src.learning.world_model import mlp, policy_ctrl, to_data, train_policy
from src.sim.arm import Arm, ArmParams

torch.set_num_threads(4)
ap = argparse.ArgumentParser()
ap.add_argument("--seeds", type=int, default=5)
ap.add_argument("--seed0", type=int, default=40)
ap.add_argument("--hist", type=int, default=10)
ap.add_argument("--policy_steps", type=int, default=600)
ap.add_argument("--out", required=True)
a = ap.parse_args()
arm, out = Arm(ArmParams()), []
for sd in range(a.seed0, a.seed0 + a.seeds):
    rec = explore(arm, 5, torch.Generator().manual_seed(sd), hist=a.hist)
    ident, _ = identify(rec, ArmParams())
    for mode in ("none", "start", "late"):
        torch.manual_seed(sd)  # ta sama inicjalizacja polityki i te same zadania treningowe w każdym trybie
        pi, t0 = mlp((6 + a.hist) * 2, 64, 2), time.perf_counter()
        ff = None if mode == "none" else ident.gravity
        train_policy(pi, IdentModel(ident, a.hist), torch.ones(4), to_data(rec), torch.Generator().manual_seed(1000 + sd), arm.p.umax,
                     steps=a.policy_steps, ff=ff, ff_ramp=(0.3, 0.5) if mode == "late" else None)
        r = {"seed": sd, "tryb": mode, "J": test_J(arm, lambda: policy_ctrl(pi, arm.p.umax, ff=ff), a.hist), "t_s": round(time.perf_counter() - t0, 1)}
        out.append(r)
        print("POLITYKA", json.dumps(r), flush=True)
for mode in ("none", "start", "late"):
    js = [r["J"][0] for r in out if r["tryb"] == mode]
    print(f"ŚREDNIA {mode}: J {st.mean(js):.4f} (seedy {js})", flush=True)
json.dump({"params": vars(a), "wyniki": out}, open(a.out, "w"))
