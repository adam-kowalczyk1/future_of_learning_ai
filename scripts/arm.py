"""CLI robotyki (TYLKO symulacja): polityka z modelu świata vs kontrole PID na zamrożonym ewaluatorze.

--mode wm  : PID-oracle, PD+kompensacja-oracle, PID-50 i polityka (krzywa po 10..50 epizodach) na jednym obiekcie.
--mode ood : polityki i PID strojone na obiekcie nominalnym, test bez strojenia na zaburzeniach + adaptacja 10 epizodów.
Przykład: .venv/bin/python scripts/arm.py --mode wm --servo 1 --hist 10 --seed0 20 --seeds 5 --out logs/x.json
"""
import argparse
import json
import statistics as st
import sys
import time
from dataclasses import replace
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.eval.arm_eval import N_TEST, test_J, test_tasks
from src.eval.controls import pid, tune_pid_50, tune_pid_oracle
from src.learning.world_model import ModelArm, adapt, grid_tune_pd, learned_gravity_ff, macs, policy_ctrl, train_wm
from src.profile.profiler import Profile
from src.sim.arm import Arm, ArmParams

torch.set_num_threads(4)
ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["wm", "ood", "pidimg", "pdff"], default="wm")
ap.add_argument("--seeds", type=int, default=3)
ap.add_argument("--seed0", type=int, default=0)
ap.add_argument("--delay", type=int, default=5)
ap.add_argument("--hist", type=int, default=0, help="okno historii akcji; 0 = równe opóźnieniu")
ap.add_argument("--servo", type=int, default=0)
ap.add_argument("--sim", choices=["torch", "mujoco"], default="torch", help="silnik fizyki: własny (PyTorch) albo MuJoCo")
ap.add_argument("--out", required=True)
a = ap.parse_args()

nominal = ArmParams(delay=a.delay, servo=bool(a.servo))
if a.sim == "mujoco":
    from src.sim.arm_mujoco import MujocoArm as Arm
arm, hist = Arm(nominal), max(a.hist, a.delay)
PLANTS = {"nominalny": {}, "masa2 x1.5": {"m2": 0.30}, "masa2 x2 (ładunek)": {"m2": 0.40}, "tarcie x2": {"bv": 0.4, "tc": 0.06},
          "tarcie x0.5": {"bv": 0.1, "tc": 0.015}, "opóźnienie 30 ms": {"delay": 3}, "opóźnienie 80 ms": {"delay": 8}, "szum czujników x5": {"noise": 5.0}}
rep = lambda K: K.repeat(N_TEST, 1)

with Profile() as prof:
    t0 = time.time()
    g = torch.Generator().manual_seed(777)
    Ko, Kg = tune_pid_oracle(arm, g), tune_pid_oracle(arm, g, ff=arm.gravity)
    seeds = [a.seed0 + s for s in range(a.seeds)]
    K50 = [tune_pid_50(arm, torch.Generator().manual_seed(100 + s)) for s in seeds]
    out = {"params": vars(a), "pid_oracle": test_J(arm, lambda: pid(rep(Ko), arm)), "pd_gravcomp_oracle": test_J(arm, lambda: pid(rep(Kg), arm, arm.gravity)),
           "pid50": [test_J(arm, lambda: pid(rep(K), arm)) for K in K50], "wm": [], "wm_train_s": [],
           "macs_polityka": macs(hist)[0], "macs_model": macs(hist)[1]}
    print(f"PID-oracle {out['pid_oracle']}  PD+komp.-oracle {out['pd_gravcomp_oracle']}  PID-50 {out['pid50']}  ({time.time()-t0:.0f}s)", flush=True)
    wms = []
    for s in seeds:
        curve = []

        def on_round(rnd, pi, mloss, s=s, curve=curve):
            J, fin = test_J(arm, lambda: policy_ctrl(pi, arm.p.umax), hist)
            curve.append({"epizody": 10 * (rnd + 1), "J": J, "J_konc": fin, "model_mse": round(mloss, 4)})
            print(f"  WM seed {s} po {10*(rnd+1)} epizodach: J={J} J_konc={fin}", flush=True)

        wm = train_wm(arm, s, hist, on_round=on_round)
        wms.append(wm)
        out["wm"].append(curve)
        out["wm_train_s"].append(wm["t_fit"])

    if a.mode == "pidimg":  # PID strojony w wyobraźni: 55 000 epizodów w modelu świata, zero dodatkowych danych
        out["pid_imagined"] = []
        for s, w in zip(seeds, wms):
            marm = ModelArm(w, arm.p)
            Ki = tune_pid_oracle(marm, torch.Generator().manual_seed(777))
            J_model = round(marm.rollout(pid(rep(Ki), marm), *test_tasks())[0].mean().item(), 4)
            r = {"seed": s, "J": test_J(arm, lambda: pid(rep(Ki), arm)), "J_w_modelu": J_model, "K": [round(x, 3) for x in Ki.tolist()]}
            out["pid_imagined"].append(r)
            print("PID-W-WYOBRAŹNI", json.dumps(r), flush=True)

    if a.mode == "pdff":  # regulator pośredni: PD strojony siatką W MODELU + kompensacja grawitacji z NAUCZONEGO modelu
        out["pd_model"], out["pdff_model"] = [], []
        q0t, qtt = test_tasks()
        for s, w in zip(seeds, wms):
            marm, ffl = ModelArm(w, arm.p), learned_gravity_ff(w, arm.p.umax)
            Kp_, jm, edge = grid_tune_pd(marm, torch.Generator().manual_seed(777))
            r1 = {"seed": s, "J": test_J(arm, lambda: pid(rep(Kp_), arm)), "J_w_modelu": round(jm, 4), "krawedz": edge, "K": [round(x, 3) for x in Kp_.tolist()]}
            Kf_, jm, edge = grid_tune_pd(marm, torch.Generator().manual_seed(777), ff=ffl)
            ff_err = (ffl(qtt) - arm.gravity(qtt)).abs().mean().item()
            r2 = {"seed": s, "J": test_J(arm, lambda: pid(rep(Kf_), arm, ffl)), "J_w_modelu": round(jm, 4), "krawedz": edge, "K": [round(x, 3) for x in Kf_.tolist()],
                  "blad_ff_Nm": round(ff_err, 4)}
            out["pd_model"].append(r1)
            out["pdff_model"].append(r2)
            print("PD-W-MODELU", json.dumps(r1), "| PD+FF-W-MODELU", json.dumps(r2), flush=True)

    if a.mode == "ood":
        out["zero_shot"], out["adaptacja_10ep"] = {}, {}
        for name, kw in PLANTS.items():
            arm2 = Arm(replace(nominal, **kw))
            r = {"pid_oracle": test_J(arm2, lambda: pid(rep(Ko), arm2))[0], "pd_gravcomp_oracle": test_J(arm2, lambda: pid(rep(Kg), arm2, arm.gravity))[0],
                 "pid50": [test_J(arm2, lambda: pid(rep(K), arm2))[0] for K in K50],
                 "wm": [test_J(arm2, lambda: policy_ctrl(w["pi"], arm.p.umax), hist)[0] for w in wms]}
            out["zero_shot"][name] = r
            print("ZERO-SHOT", name, json.dumps(r), flush=True)
        for name in ("masa2 x2 (ładunek)", "opóźnienie 80 ms", "tarcie x2"):
            arm2 = Arm(replace(nominal, **PLANTS[name]))
            r = {"wm": [test_J(arm2, lambda: policy_ctrl(adapt(arm2, w), arm.p.umax), hist)[0] for w in wms]}
            out["adaptacja_10ep"][name] = r
            print("ADAPTACJA", name, json.dumps(r), "średnia", round(st.mean(r["wm"]), 4), flush=True)

out["profile"] = prof.report()
json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)
print("WYNIK", json.dumps({"pid_oracle": out["pid_oracle"], "pid50": [x[0] for x in out["pid50"]], "wm_50ep": [c[-1]["J"] for c in out["wm"]], "profile": out["profile"]}))
