"""Analiza Iteracji 87: A = sama sieć, B = PD + sieć od początku (obie z Iteracji 85–86, seedy 60–71), C = PD włączane w 40–60% z 2400 kroków.
Testy permutacyjne (dwustronne, 100 000 losowań, stałe ziarno) przy 2400 krokach. Wynik: logs/arm_late.json"""
import glob
import json

import numpy as np

R = {"A": sorted(glob.glob("logs/r85long_*_s*.json") + glob.glob("logs/r86nn_*_s*.json")), "B": sorted(glob.glob("logs/r86pd_*_s*.json")), "C": sorted(glob.glob("logs/r87pdr_*_s*.json"))}
R = {k: [json.load(open(f))["checkpoints"]["2400"] for f in v] for k, v in R.items()}


def perm(a, b, n=100000):
    rng = np.random.default_rng(0)
    pool, obs = np.concatenate([a, b]), b.mean() - a.mean()
    d = np.array([(lambda p: p[len(a):].mean() - p[: len(a)].mean())(rng.permutation(pool)) for _ in range(n)])
    return round(float((np.abs(d) >= abs(obs)).mean()), 4)


out = {"n": {k: len(v) for k, v in R.items()}}
for key in ("out_mean", "out_q90", "in_mean", "grid_d8_b0.45", "servo"):
    v = {k: np.array([r[key] for r in R[k]]) for k in R}
    out[key] = {"means": {k: round(float(x.mean()), 4) for k, x in v.items()}, "sd": {k: round(float(x.std(ddof=1)), 4) for k, x in v.items()}}
    for x, y in (("A", "B"), ("A", "C"), ("B", "C")):
        out[key][f"{y}-{x}"] = {"gap_pct": round(float((v[y].mean() / v[x].mean() - 1) * 100), 2), "p": perm(v[x], v[y])}
    print(key, out[key])
json.dump(out, open("logs/arm_late.json", "w"), indent=1)
