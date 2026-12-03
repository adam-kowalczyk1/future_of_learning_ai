"""Analiza Iteracji 81: czy sygnał po krótkim treningu przewiduje ranking struktur po pełnym treningu poza zakresem fizyki.
Sygnał z JEDNEGO seeda, prawda z DRUGIEGO (zgodność liczona w obie strony i uśredniana). Wynik: logs/arm_screen.json"""
import glob
import itertools
import json

import numpy as np

runs = {}
for f in glob.glob("logs/s81_*_s*.json"):
    j = json.load(open(f))
    runs[(j["struct"], j["seed"])] = j
structs = sorted({s for s, _ in runs})
seeds = sorted({d for _, d in runs})
full = max(int(k) for k in next(iter(runs.values()))["checkpoints"])


def tau(x, y):
    c = sum(np.sign(x[i] - x[j]) * np.sign(y[i] - y[j]) for i, j in itertools.combinations(range(len(x)), 2))
    return float(c) / (len(x) * (len(x) - 1) / 2)


def col(seed, step, key):
    return np.array([runs[(s, seed)]["checkpoints"][str(step)][key] for s in structs])


out = {"n_structs": len(structs), "seeds": seeds}
for truth in ("out_mean", "servo"):
    out[truth] = {"truth_seed_agreement": round(tau(col(seeds[0], full, truth), col(seeds[1], full, truth)), 3)}
    for step in sorted(int(k) for k in next(iter(runs.values()))["checkpoints"] if int(k) < full):
        r = {}
        for sig in ("in_mean", "out_q90", "out_mean", "out_worst_arm"):
            ts, rec = [], []
            for a, b in ((seeds[0], seeds[1]), (seeds[1], seeds[0])):
                x, y = col(a, step, sig), col(b, full, truth)
                ts.append(tau(x, y))
                rec.append(len(set(np.argsort(x)[:4]) & set(np.argsort(y)[:4])) / 4)
            r[sig] = {"tau": round(float(np.mean(ts)), 3), "tau_each": [round(t, 3) for t in ts], "top4_recall": round(float(np.mean(rec)), 3)}
        out[truth][f"step{step}"] = r
        print(truth, "krok", step, {k: (v["tau"], v["top4_recall"]) for k, v in r.items()})
    print(truth, "zgodność prawdy między seedami:", out[truth]["truth_seed_agreement"])
tab = [(runs[(s, seeds[0])]["desc"], [round(float(np.mean([runs[(s, d)]["checkpoints"][str(full)][k] for d in seeds])), 4) for k in ("in_mean", "out_mean", "servo")]) for s in structs]
for d, v in sorted(tab, key=lambda t: t[1][1]):
    print(d, "pełny trening: w zakresie / poza zakresem / serwo:", v)
out["full_training_table"] = [{"desc": d, "in_mean": v[0], "out_mean": v[1], "servo": v[2]} for d, v in tab]
json.dump(out, open("logs/arm_screen.json", "w"), indent=1, ensure_ascii=False)
