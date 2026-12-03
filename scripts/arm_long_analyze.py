"""Analiza Iteracji 86: sama sieć wobec PD dostrojone + sieć przy dłuższym treningu (punkty 600 / 1200 / 2400 kroków), 12 seedów na ramię.
Test permutacyjny różnicy średnich (dwustronny, 100 000 losowań, stałe ziarno). Wynik: logs/arm_long.json"""
import glob
import json

import numpy as np

A = [json.load(open(f))["checkpoints"] for f in sorted(glob.glob("logs/r85long_*_s*.json") + glob.glob("logs/r86nn_*_s*.json"))]
B = [json.load(open(f))["checkpoints"] for f in sorted(glob.glob("logs/r86pd_*_s*.json"))]
out = {"n": [len(A), len(B)]}
for st in ("600", "1200", "2400"):
    out[st] = {}
    for key in ("out_mean", "out_q90", "in_mean", "grid_d8_b0.45", "servo"):
        a, b = np.array([r[st][key] for r in A]), np.array([r[st][key] for r in B])
        rng = np.random.default_rng(0)
        pool, obs = np.concatenate([a, b]), b.mean() - a.mean()
        d = np.array([(lambda p: p[len(a):].mean() - p[: len(a)].mean())(rng.permutation(pool)) for _ in range(100000)])
        out[st][key] = {"nn": round(float(a.mean()), 4), "pd": round(float(b.mean()), 4), "gap_pct": round(float(obs / a.mean() * 100), 2), "p": round(float((np.abs(d) >= abs(obs)).mean()), 4),
                        "nn_sd": round(float(a.std(ddof=1)), 4), "pd_sd": round(float(b.std(ddof=1)), 4)}
    print("kroki", st, {k: (v["nn"], v["pd"], v["gap_pct"], v["p"]) for k, v in out[st].items()})
json.dump(out, open("logs/arm_long.json", "w"), indent=1)
