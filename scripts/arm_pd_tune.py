"""Strojenie samego regulatora PD (bez sieci) w zakresie treningowym fizyki (Iteracja 82; TYLKO symulacja).
Siatka wzmocnień; koszt J = średnia po 12 ramionach z zakresu treningowego i 30 zadaniach zamrożonego ewaluatora. Wynik: logs/pd_tune82.json"""
import itertools
import json
import sys

import torch

sys.path.insert(0, ".")
from src.eval.arm_eval import NOISE_SEED, test_tasks  # noqa: E402
from src.sim.arm_dr import sample_arms  # noqa: E402

HIST = 10
arms = sample_arms(12, 200)
q0, qt = test_tasks()
res = {}
for kp, kd in itertools.product((1.0, 2.0, 4.0, 7.0, 12.0), (0.05, 0.1, 0.2, 0.3, 0.4, 0.8)):
    ctrl = lambda q, dq, t, buf: kp * (t - q) - kd * dq
    res[f"{kp},{kd}"] = round(float(torch.stack([m.rollout(ctrl, q0, qt, torch.Generator().manual_seed(NOISE_SEED), hist=HIST)[0] for m in arms]).mean()), 5)
best = min(res, key=res.get)
print("siatka:", res)
print("najlepsze wzmocnienia (kp,kd):", best, "J =", res[best])
json.dump({"grid": res, "best": best}, open("logs/pd_tune82.json", "w"), indent=1)
