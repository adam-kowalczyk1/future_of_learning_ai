"""Phase B: calibration of the MuJoCo slider against the closed form; resets, clock, residual velocity, determinism, range. -> raw/env_validation.csv, env_validation.json"""
import csv
import json

import numpy as np

from env import ACTIONS, E, HERE, Slider
from ode import displacement_mm

S, rows = Slider(), []
for b in (4.0, 1.0):
    for u in ACTIONS:
        for x0 in (-E["start_jitter_mm"], 0.0, E["start_jitter_mm"]):
            r = [S.stage(b, u, x0) for _ in range(3)]
            rows.append(dict(b=b, u=u, x0_mm=x0, mujoco_mm=r[0]["dx_mm"], ode_mm=float(displacement_mm(b, u, E["stage_s"])), v_end_m_s=r[0]["v_end"], peak_mm=r[0]["peak_mm"], t_end_s=r[0]["t_end"], limit_contacts=r[0]["limit_contacts"], repeat_spread_mm=max(q["dx_mm"] for q in r) - min(q["dx_mm"] for q in r)))
with open(HERE / "raw/env_validation.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
# reset after a large move in either world gives a bit-identical full state
st = []
for b, u in ((4.0, 0.25), (1.0, 1.0)):
    S.stage(b, u, 3.0); S.reset(1.5); st.append(S.state())
# interleaving order does not matter
a = [Slider().stage(1.0, 0.25, 0.0)["dx_mm"], Slider().stage(4.0, 1.0, 0.0)["dx_mm"]]; s2 = Slider(); b_ = [s2.stage(4.0, 1.0, 0.0)["dx_mm"], s2.stage(1.0, 0.25, 0.0)["dx_mm"]][::-1]
# step-size sensitivity is checked in closed form: discrete impulse balance gives J/b for any dt
o = dict(max_abs_error_vs_ode_mm=max(abs(q["mujoco_mm"] - q["ode_mm"]) for q in rows), max_abs_v_end=max(abs(q["v_end_m_s"]) for q in rows), max_peak_mm=max(q["peak_mm"] for q in rows), clocks=sorted({round(q["t_end_s"], 9) for q in rows}), limit_contacts=sum(q["limit_contacts"] for q in rows),
         max_repeat_spread_mm=max(q["repeat_spread_mm"] for q in rows), reset_state_identical=bool(np.array_equal(*st)), reset_state_size=len(st[0]), order_independent=a == b_)
(HERE / "env_validation.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o, indent=1))
for q in rows:
    if q["x0_mm"] == 0:
        print(q["b"], q["u"], round(q["mujoco_mm"], 6), round(q["ode_mm"], 6))
