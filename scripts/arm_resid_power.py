"""Analiza Iteracji 83: sama sieć wobec PD dostrojone + sieć na 12 seedach — test istotności różnicy kosztu poza zakresem fizyki
(test permutacyjny różnicy średnich, 100 000 losowań, i test Manna–Whitneya liczony wprost) oraz koszt na każdym ramieniu poza zakresem.
Wynik: logs/arm_resid_power.json"""
import glob
import json

import numpy as np

from_tag = lambda tag, key: np.array([json.load(open(f))["checkpoints"]["600"][key] for f in sorted(glob.glob(f"logs/{tag}_*_s*.json"))])
out = {}
for key in ("out_mean", "out_q90", "in_mean", "servo"):
    a, b = from_tag("r83nn", key), from_tag("r83pd", key)
    rng = np.random.default_rng(0)
    pool, obs = np.concatenate([a, b]), b.mean() - a.mean()
    perm = np.array([(lambda p: p[len(a):].mean() - p[: len(a)].mean())(rng.permutation(pool)) for _ in range(100000)])
    u = sum((x < y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b))  # P(sieć < PD + sieć)
    out[key] = {"nn_mean": round(float(a.mean()), 4), "pd_mean": round(float(b.mean()), 4), "gap_pct": round(float(obs / a.mean() * 100), 2), "n": [len(a), len(b)],
                "p_perm_two_sided": round(float((np.abs(perm) >= abs(obs)).mean()), 4), "prob_nn_better": round(float(u), 3),
                "nn_sd": round(float(a.std(ddof=1)), 4), "pd_sd": round(float(b.std(ddof=1)), 4)}
    print(key, out[key])
pa = np.array([json.load(open(f))["checkpoints"]["600"]["out_per_arm"] for f in sorted(glob.glob("logs/r83nn_*_s*.json"))]).mean(0)
pb = np.array([json.load(open(f))["checkpoints"]["600"]["out_per_arm"] for f in sorted(glob.glob("logs/r83pd_*_s*.json"))]).mean(0)
out["per_arm_nn"], out["per_arm_pd"] = [round(float(x), 4) for x in pa], [round(float(x), 4) for x in pb]
print("koszt na ramionach poza zakresem (sieć):     ", out["per_arm_nn"])
print("koszt na ramionach poza zakresem (PD + sieć):", out["per_arm_pd"])
json.dump(out, open("logs/arm_resid_power.json", "w"), indent=1)
