"""Analiza Iteracji 85: krzywa wymiany „koszt w zakresie – koszt poza zakresem” wzdłuż długości treningu i wagi kary za zmianę momentu.
Wynik: logs/arm_tradeoff.json"""
import glob
import json

import numpy as np

out = {}
runs = [json.load(open(f))["checkpoints"] for f in sorted(glob.glob("logs/r85long_*_s*.json"))]
steps = sorted(int(k) for k in runs[0])
keys = ("in_mean", "out_mean", "out_q90", "one_delay", "one_mass", "grid_d8_b0.45", "servo")
out["long"] = {str(st): {k: round(float(np.mean([r[str(st)][k] for r in runs])), 4) for k in keys} for st in steps}
for st in steps:
    print("kroki", st, out["long"][str(st)])
a, b = str(600), str(steps[-1])
d_in = np.array([r[b]["in_mean"] / r[a]["in_mean"] - 1 for r in runs]) * 100
d_out = np.array([r[b]["out_mean"] / r[a]["out_mean"] - 1 for r in runs]) * 100
out["600_to_last"] = {"in_pct_each": [round(x, 2) for x in d_in], "out_pct_each": [round(x, 2) for x in d_out], "in_pct_mean": round(float(d_in.mean()), 2), "out_pct_mean": round(float(d_out.mean()), 2),
                      "n_in_decrease": int((d_in < 0).sum()), "n_out_increase": int((d_out > 0).sum()), "n": len(runs)}
print("600 →", b, out["600_to_last"])
best = [min(steps, key=lambda st: r[str(st)]["out_mean"]) for r in runs]
out["best_out_step_each"] = best
print("krok o najniższym koszcie poza zakresem w każdym biegu:", best)
for tag, name in (("r85lo", "kara 0,001"), ("r85hi", "kara 0,1")):
    rs = [json.load(open(f))["checkpoints"]["600"] for f in sorted(glob.glob(f"logs/{tag}_*_s*.json"))]
    out[name] = {k: round(float(np.mean([r[k] for r in rs])), 4) for k in keys}
    print(name, "(600 kroków):", out[name])
print("kara 0,01 (600 kroków, te same seedy z długich biegów):", out["long"]["600"])
json.dump(out, open("logs/arm_tradeoff.json", "w"), indent=1)
