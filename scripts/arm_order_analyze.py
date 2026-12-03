"""Analiza Iteracji 84: A = sama sieć, B = PD + sieć od początku, C = PD włączane w 40–60% treningu; 12 seedów na ramię.
Testy permutacyjne (dwustronne, 100 000 losowań, stałe ziarno) dla par B−A, C−A, C−B; siatka opóźnienie × tarcie lepkie.
Wynik: logs/arm_order.json"""
import glob
import json

import numpy as np

tags = {"A": "r84nn", "B": "r84pd", "C": "r84pdr"}
load = lambda tag: [json.load(open(f))["checkpoints"]["600"] for f in sorted(glob.glob(f"logs/{tag}_*_s*.json"))]
R = {k: load(t) for k, t in tags.items()}
vec = lambda arm, key: np.array([r[key] for r in R[arm]])


def perm(a, b, n=100000):
    rng = np.random.default_rng(0)
    pool, obs = np.concatenate([a, b]), b.mean() - a.mean()
    d = np.array([(lambda p: p[len(a):].mean() - p[: len(a)].mean())(rng.permutation(pool)) for _ in range(n)])
    return round(float((np.abs(d) >= abs(obs)).mean()), 4)


out = {"n": {k: len(v) for k, v in R.items()}}
for key in ("out_mean", "out_q90", "in_mean", "servo", "nominal"):
    m = {k: round(float(vec(k, key).mean()), 4) for k in R}
    out[key] = {"means": m, "sd": {k: round(float(vec(k, key).std(ddof=1)), 4) for k in R}}
    for x, y in (("A", "B"), ("A", "C"), ("B", "C")):
        out[key][f"{y}-{x}"] = {"gap_pct": round((m[y] / m[x] - 1) * 100, 2), "p": perm(vec(x, key), vec(y, key))}
    print(key, out[key])
grid = sorted(k for k in R["A"][0] if k.startswith("grid_"))
out["grid"] = {k: {a: round(float(vec(a, k).mean()), 4) for a in R} | {"B-A_pct": round((vec("B", k).mean() / vec("A", k).mean() - 1) * 100, 1), "C-A_pct": round((vec("C", k).mean() / vec("A", k).mean() - 1) * 100, 1)} for k in grid}
for k in grid:
    print(k, out["grid"][k])
json.dump(out, open("logs/arm_order.json", "w"), indent=1)
