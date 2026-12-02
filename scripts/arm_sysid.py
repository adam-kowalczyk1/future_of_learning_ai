"""CLI robotyki (TYLKO symulacja): identyfikacja strukturalna ramienia 2-członowego najmniejszymi kwadratami z k epizodów,
PD (+ kompensacja grawitacji ze zidentyfikowanego modelu) strojony siatką W ZIDENTYFIKOWANYM MODELU, ocena na zamrożonym ewaluatorze.
Przykład: .venv/bin/python scripts/arm_sysid.py --servo 1 --seed0 40 --seeds 5 --out logs/x.json
"""
import argparse
import json
import statistics as st
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.eval.arm_eval import N_TEST, test_J, test_tasks
from src.eval.controls import pid
from src.learning.sysid import IdentModel, explore, identify, true_theta
from src.learning.world_model import grid_tune_pd, mlp, policy_ctrl, to_data, train_policy
from src.profile.profiler import Profile
from src.sim.arm import Arm, ArmParams

torch.set_num_threads(4)
ap = argparse.ArgumentParser()
ap.add_argument("--seeds", type=int, default=5)
ap.add_argument("--seed0", type=int, default=40)
ap.add_argument("--servo", type=int, default=0)
ap.add_argument("--ks", default="2,5,10", help="liczby epizodów eksploracji")
ap.add_argument("--policy", type=int, default=0, help="1 = zamiast PD: polityka neuronowa uczona W ZIDENTYFIKOWANYM symulatorze (dla każdego k z --ks)")
ap.add_argument("--policy_steps", type=int, default=3000)
ap.add_argument("--hist", type=int, default=10)
ap.add_argument("--out", required=True)
a = ap.parse_args()
arm = Arm(ArmParams(servo=bool(a.servo)))
rep = lambda K: K.repeat(N_TEST, 1)
g777 = lambda: torch.Generator().manual_seed(777)
qtt = test_tasks()[1]

with Profile() as prof:
    Kp, _, e1 = grid_tune_pd(arm, g777())
    Kg, _, e2 = grid_tune_pd(arm, g777(), ff=arm.gravity)
    out = {"params": vars(a), "theta_prawdziwe": {k: round(v, 5) for k, v in true_theta(arm).items()},
           "odniesienie_pd": test_J(arm, lambda: pid(rep(Kp), arm)), "odniesienie_pd_grawitacja": test_J(arm, lambda: pid(rep(Kg), arm, arm.gravity)),
           "odniesienie_krawedz": [e1, e2], "sysid": []}
    print("ODNIESIENIA (siatka na obiekcie)", out["odniesienie_pd"], out["odniesienie_pd_grawitacja"], flush=True)
    for s in range(a.seed0, a.seed0 + (0 if a.policy else a.seeds)):
        for k in (int(x) for x in a.ks.split(",")):
            rec = explore(arm, k, torch.Generator().manual_seed(s))
            t0 = time.perf_counter()
            ident, info = identify(rec, ArmParams())  # szablon: znane dt, limit momentu, szum czujników; reszta zidentyfikowana
            t_ls = time.perf_counter() - t0
            t1 = time.perf_counter()
            Kf, jm, edge = grid_tune_pd(ident, g777(), ff=ident.gravity)
            t_tune = time.perf_counter() - t1
            Kn, jmn, edgen = grid_tune_pd(ident, g777())
            r = {"seed": s, "epizody": k, "J_pd_ff": test_J(arm, lambda: pid(rep(Kf), arm, ident.gravity)), "J_pd": test_J(arm, lambda: pid(rep(Kn), arm)),
                 "J_w_modelu": round(jm, 4), "krawedz": [edge, edgen], "K": [round(x, 3) for x in Kf.tolist()],
                 "blad_ff_Nm": round((ident.gravity(qtt) - arm.gravity(qtt)).abs().mean().item(), 4), "t_ls_ms": round(1e3 * t_ls, 1), "t_strojenie_s": round(t_tune, 2), **info}
            out["sysid"].append(r)
            print("SYSID", json.dumps(r), flush=True)
    if a.policy:  # polityka w zidentyfikowanym symulatorze: te same prawdziwe epizody co identyfikacja, zero dodatkowych
        out["polityka"] = []
        for k in (int(x) for x in a.ks.split(",")):
            for sd in range(a.seed0, a.seed0 + a.seeds):
                gen = torch.Generator().manual_seed(sd)
                torch.manual_seed(sd)
                rec = explore(arm, k, gen, hist=a.hist)
                ident, info = identify(rec, ArmParams())
                pi, t0 = mlp((6 + a.hist) * 2, 64, 2), time.perf_counter()
                train_policy(pi, IdentModel(ident, a.hist), torch.ones(4), to_data(rec), gen, arm.p.umax, steps=a.policy_steps)
                r = {"seed": sd, "epizody": k, "J": test_J(arm, lambda: policy_ctrl(pi, arm.p.umax), a.hist), "delay": info["delay"], "t_polityka_s": round(time.perf_counter() - t0, 1)}
                out["polityka"].append(r)
                print("POLITYKA-W-ZIDENTYFIKOWANYM", json.dumps(r), flush=True)
            js = [r["J"][0] for r in out["polityka"] if r["epizody"] == k]
            print(f"ŚREDNIA polityka k={k}: J {st.mean(js):.4f} (min {min(js)}, max {max(js)})", flush=True)
    for k in (int(x) for x in a.ks.split(",")):
        js = [r["J_pd_ff"][0] for r in out["sysid"] if r["epizody"] == k]
        if js:
            print(f"ŚREDNIA k={k}: J_pd_ff {st.mean(js):.4f} (min {min(js)}, max {max(js)})", flush=True)
out["profile"] = prof.report()
json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)
