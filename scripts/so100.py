"""CLI Iteracji 17 (TYLKO symulacja): SO-ARM100 w MuJoCo, interfejs pozycyjny, opóźnienie 50 ms.
Porównuje: komendę wprost, PID strojony 50 epizodami, PID strojony przeszukiwaniem, PID strojony w modelu świata
i politykę uczoną w wyobraźni (50 epizodów). Przykład: .venv/bin/python scripts/so100.py --seeds 5 --out logs/iter17_so100.json
"""
import argparse
import json
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.eval.controls_nd import N_TEST, direct, pid_nd, test_J_nd, tune_pid_50_nd, tune_pid_search_nd
from src.learning.world_model import ModelArm, grid_tune_pd_shared, learned_gravity_ff, macs, policy_ctrl, train_wm
from src.profile.profiler import Profile
from src.sim.so100 import So100, So100Params, So100Torque

torch.set_num_threads(4)
ap = argparse.ArgumentParser()
ap.add_argument("--seeds", type=int, default=5)
ap.add_argument("--seed0", type=int, default=0)
ap.add_argument("--delay", type=int, default=5)
ap.add_argument("--hist", type=int, default=10)
ap.add_argument("--torque", type=int, default=0, help="1 = sterowanie momentem (bez regulatora w serwie)")
ap.add_argument("--pdff", type=int, default=0, help="1 = zamiast PID w wyobraźni: PD wspólny + kompensacja grawitacji z nauczonego modelu (tylko --torque 1)")
ap.add_argument("--out", required=True)
a = ap.parse_args()
arm, W = (So100Torque if a.torque else So100)(So100Params(delay=a.delay)), (256, 128)


class WithFF:
    """Obiekt z doliczonym członem wyprzedzającym grawitacji z PRAWDZIWEGO modelu (tylko dla kontroli PD + kompensacja)."""

    def __init__(s, base):
        s.base, s.p, s.nj, s.tasks = base, base.p, base.nj, base.tasks

    def rollout(s, ctrl, q0, qt, gen, hist=None, noise=0.0):
        ff = s.base.gravity_ff(qt)
        return s.base.rollout(lambda q, dq, qt_, buf: ctrl(q, dq, qt_, buf) + ff, q0, qt, gen, hist=hist, noise=noise)


rep = lambda K: K[None].repeat(N_TEST, 1, 1)

with Profile() as prof:
    t0 = time.time()
    seeds = [a.seed0 + s for s in range(a.seeds)]
    out = {"params": vars(a), "direct": test_J_nd(arm, lambda: direct(arm))}
    K50 = [tune_pid_50_nd(arm, torch.Generator().manual_seed(100 + s)) for s in seeds]
    out["pid50"] = [test_J_nd(arm, lambda: pid_nd(rep(K), arm)) for K in K50]
    Ks = tune_pid_search_nd(arm, torch.Generator().manual_seed(777), 2000, 5, rounds=(0.3, 0.15, 0.07), n_pert=200)  # 13 000 epizodów
    out["pid_search_13k"] = test_J_nd(arm, lambda: pid_nd(rep(Ks), arm))
    if a.torque:  # PD/PID + kompensacja grawitacji z prawdziwego modelu, strojony tym samym przeszukiwaniem (13 000 epizodów)
        ffarm = WithFF(arm)
        Kf = tune_pid_search_nd(ffarm, torch.Generator().manual_seed(778), 2000, 5, rounds=(0.3, 0.15, 0.07), n_pert=200)
        out["pid_gravcomp_search_13k"] = test_J_nd(ffarm, lambda: pid_nd(rep(Kf), arm))
    print(f"wprost {out['direct']}  PID-50 {out['pid50']}  PID-przeszukiwanie {out['pid_search_13k']}  PID+komp. {out.get('pid_gravcomp_search_13k')}  ({time.time()-t0:.0f}s)", flush=True)
    out["wm"], out["wm_train_s"], out["pid_imagined"] = [], [], []
    out["macs_polityka"], out["macs_model"] = macs(a.hist, arm.nj, W)
    for s in seeds:
        curve = []

        def on_round(rnd, pi, mloss, s=s, curve=curve):
            J, fin = test_J_nd(arm, lambda: policy_ctrl(pi, arm.p.umax, arm.abs_cmd), a.hist)
            curve.append({"epizody": 10 * (rnd + 1), "J": J, "J_konc": fin, "model_mse": round(mloss, 4)})
            print(f"  WM seed {s} po {10*(rnd+1)} epizodach: J={J} J_konc={fin} model_mse={mloss:.4f}", flush=True)

        wm = train_wm(arm, s, a.hist, on_round=on_round, widths=W)
        out["wm"].append(curve)
        out["wm_train_s"].append(wm["t_fit"])
        marm = ModelArm(wm, arm.p)
        marm.nj, marm.tasks = arm.nj, arm.tasks
        if a.pdff:  # regulator pośredni: PD wspólny strojony siatką w modelu, bez i z kompensacją grawitacji z nauczonego modelu
            ffl = learned_gravity_ff(wm, arm.p.umax)
            q_t = arm.tasks(N_TEST, torch.Generator().manual_seed(9999))[1]
            Kp_, _, e1 = grid_tune_pd_shared(marm, torch.Generator().manual_seed(777))
            Kf_, _, e2 = grid_tune_pd_shared(marm, torch.Generator().manual_seed(777), ff=ffl)
            r = {"seed": s, "J_pd": test_J_nd(arm, lambda: pid_nd(rep(Kp_), arm)), "J": test_J_nd(arm, lambda: pid_nd(rep(Kf_), arm, ffl)),
                 "K_pd": [round(Kp_[0, 0].item(), 2), round(Kp_[2, 0].item(), 2)], "K_pdff": [round(Kf_[0, 0].item(), 2), round(Kf_[2, 0].item(), 2)], "krawedz": [e1, e2],
                 "blad_ff": round((ffl(q_t) - arm.gravity_ff(q_t)).abs().mean().item(), 4)}
            out["pid_imagined"].append(r)
            print("PD+FF-W-MODELU", json.dumps(r), flush=True)
            continue
        Ki = tune_pid_search_nd(marm, torch.Generator().manual_seed(777), 4000, 10, rounds=(0.3, 0.15, 0.07), n_pert=500)  # 55 000 epizodów w modelu
        r = {"seed": s, "J": test_J_nd(arm, lambda: pid_nd(rep(Ki), arm))}
        out["pid_imagined"].append(r)
        print("PID-W-WYOBRAŹNI", json.dumps(r), flush=True)

out["profile"] = prof.report()
json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)
print("WYNIK", json.dumps({"direct": out["direct"], "pid50": [x[0] for x in out["pid50"]], "pid_search_13k": out["pid_search_13k"],
                           "pid_imagined": [r["J"][0] for r in out["pid_imagined"]], "wm_50ep": [c[-1]["J"] for c in out["wm"]], "profile": out["profile"]}))
