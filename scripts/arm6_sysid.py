"""CLI robotyki (TYLKO symulacja): identyfikacja strukturalna SO-ARM100 (6 stawów, sterowanie momentem) z k epizodów,
PD o wzmocnieniach wspólnych strojony siatką W ZIDENTYFIKOWANYM modelu + kompensacja grawitacji z tego modelu.
--payload 1: obiekt o strukturze INNEJ niż model CAD identyfikatora (cięższa końcówka z przesuniętym środkiem masy).
--spring 1: obiekt ze sprężystością w stawach 2 i 3 (np. opór przewodów) — efekt, którego model identyfikatora nie zawiera.
--couple 1: obiekt ze sprężystością SPRZĘGAJĄCĄ stawy 2 i 3 (moment zależny od sumy kątów) — poza bazą resztową na staw.
--com 1: identyfikowane są także położenia środków mas członów (18 parametrów więcej).
--resid 1: dodatkowo ogólna reszta momentu zależna od położenia stawu (stała, q, sin q, cos q; 24 parametry).
Przykład: .venv/bin/python scripts/arm6_sysid.py --payload 1 --seed0 70 --seeds 5 --out logs/x.json
"""
import argparse
import json
import statistics as st
import sys
import time
from pathlib import Path

import mujoco
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.eval.controls_nd import N_TEST, pid_nd, test_J_nd
from src.learning.sysid6 import WithFF, identify6
from src.learning.world_model import grid_tune_pd_shared
from src.profile.profiler import Profile
from src.sim.so100 import So100Params, So100Torque

torch.set_num_threads(4)
ap = argparse.ArgumentParser()
ap.add_argument("--seeds", type=int, default=5)
ap.add_argument("--seed0", type=int, default=70)
ap.add_argument("--ks", default="5,10")
ap.add_argument("--payload", type=int, default=0)
ap.add_argument("--spring", type=int, default=0)
ap.add_argument("--couple", type=int, default=0)
ap.add_argument("--com", type=int, default=0)
ap.add_argument("--resid", type=int, default=0)
ap.add_argument("--out", required=True)
a = ap.parse_args()
arm = So100Torque(So100Params())
if a.payload:  # prawda różni się od CAD identyfikatora: masa końcówki × 2,5 i środek masy przesunięty o 3 cm
    b = arm.m.body("Fixed_Jaw").id
    arm.m.body_mass[b] *= 2.5
    arm.m.body_ipos[b] += np.array([0.03, 0.0, 0.0])
if a.spring:  # sprężyny w stawach 2 i 3 ciągnące do środka zakresu: 0,3 N·m/rad
    for j in (1, 2):
        arm.m.jnt_stiffness[j] = 0.3
        arm.m.qpos_spring[j] = arm.m.jnt_range[j].mean()


if a.couple:  # „przewód” przechodzący przez dwa stawy: moment -0,3·(q2 + q3 - c) na obu, c = suma środków zakresów
    c_mid = float(arm.m.jnt_range[1].mean() + arm.m.jnt_range[2].mean())

    def _couple(qpos):
        f = np.zeros(6)
        f[1] = f[2] = -0.3 * (qpos[1] + qpos[2] - c_mid)
        return f

    arm.passive = _couple


def static_ff(qt):
    """Prawdziwy moment potrzebny do utrzymania celu w spoczynku (grawitacja + siły bierne obiektu), znormalizowany."""
    d, res = mujoco.MjData(arm.m), []
    for x in qt.double().numpy():
        d.qpos[:], d.qvel[:] = x, 0
        mujoco.mj_forward(arm.m, d)
        res.append(d.qfrc_bias - d.qfrc_passive - (arm.passive(x) if arm.passive is not None else 0))
    return torch.tensor(np.stack(res), dtype=torch.float32) / arm.TAU_MAX


rep = lambda K: K[None].repeat(N_TEST, 1, 1)
g777 = lambda: torch.Generator().manual_seed(777)
q_t = arm.tasks(N_TEST, torch.Generator().manual_seed(9999))[1]

with Profile() as prof:
    t0 = time.perf_counter()
    Kp, _, e1 = grid_tune_pd_shared(arm, g777())
    true_ff = WithFF(arm, static_ff)
    Kg, _, e2 = grid_tune_pd_shared(true_ff, g777())
    out = {"params": vars(a), "odniesienie_pd": test_J_nd(arm, lambda: pid_nd(rep(Kp), arm)), "odniesienie_pd_grawitacja": test_J_nd(true_ff, lambda: pid_nd(rep(Kg), arm)),
           "odniesienie_krawedz": [e1, e2], "odniesienie_K": [[round(K[0, 0].item(), 2), round(K[2, 0].item(), 2)] for K in (Kp, Kg)], "sysid": []}
    print("ODNIESIENIA (siatka na obiekcie)", out["odniesienie_pd"], out["odniesienie_pd_grawitacja"], out["odniesienie_K"], f"({time.perf_counter()-t0:.0f}s)", flush=True)
    for s in range(a.seed0, a.seed0 + a.seeds):
        for k in (int(x) for x in a.ks.split(",")):
            gen = torch.Generator().manual_seed(s)
            q0, qt = arm.tasks(k, gen)
            rec = arm.rollout(arm.explore_ctrl(k, gen), q0, qt, gen, noise=0.15)[2]
            t1 = time.perf_counter()
            ident, info = identify6(rec, So100Params(), com=bool(a.com), resid=bool(a.resid))  # szablon: znane dt, T, limit akcji; opóźnienie i parametry zidentyfikowane
            t_ls = time.perf_counter() - t1
            t1 = time.perf_counter()
            Ki, jm, edge = grid_tune_pd_shared(WithFF(ident, ident.static_ff), g777())
            t_tune = time.perf_counter() - t1
            r = {"seed": s, "epizody": k, "J": test_J_nd(WithFF(arm, ident.static_ff), lambda: pid_nd(rep(Ki), arm)), "J_w_modelu": round(jm, 4), "krawedz": edge,
                 "K": [round(Ki[0, 0].item(), 2), round(Ki[2, 0].item(), 2)], "blad_ff": round((ident.static_ff(q_t) - static_ff(q_t)).abs().mean().item(), 4),
                 "t_ls_s": round(t_ls, 2), "t_strojenie_s": round(t_tune, 1), **info}
            out["sysid"].append(r)
            print("SYSID6", json.dumps(r), flush=True)
            json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)  # zapis po każdym biegu (lekcja z Iteracji 34)
    for k in (int(x) for x in a.ks.split(",")):
        js = [r["J"][0] for r in out["sysid"] if r["epizody"] == k]
        if js:
            print(f"ŚREDNIA k={k}: J {st.mean(js):.4f} (min {min(js)}, max {max(js)})", flush=True)
out["profile"] = prof.report()
json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)
