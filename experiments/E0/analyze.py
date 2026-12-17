"""Frozen analysis. python analyze.py [raw|pilot] -> results.json, RESULTS tables on stdout, SVG charts."""
import csv
import json
import sys
from math import comb

import numpy as np

from env import CFG, HERE

D = HERE / (sys.argv[1] if len(sys.argv) > 1 else "raw"); rd = lambda f: list(csv.DictReader(open(D / f))); Cr, NB = CFG["criteria"], CFG["eval"]["bootstrap"]
R, IV = rd("decisions.csv"), rd("interventions.csv"); seeds = sorted({int(q["seed"]) for q in R}); n_p = len({q["pair"] for q in R}); damp = sorted({q["b"] for q in R})
g = np.random.default_rng(20261217); BS = g.integers(len(seeds), size=(NB, len(seeds))); BP = g.integers(n_p, size=(NB, len(seeds), n_p))


def cube(rows, key, val, name):
    """[seed, pair, branch]"""
    x = np.full((len(seeds), n_p, 2), np.nan)
    for q in rows:
        if q[key] == name:
            x[seeds.index(int(q["seed"])), int(q["pair"]), damp.index(q["b"])] = float(q[val])
    assert not np.isnan(x).any(), (name, val); return x


def hb(x):
    """Hierarchical bootstrap over seeds, then pairs; x [seed, pair]. The same draws are used for every variant, so differences stay paired."""
    b = x[BS[:, :, None], BP].mean((1, 2)); return [float(x.mean()), *np.quantile(b, [0.025, 0.975]).tolist()]


def cp_low(k, n, a=0.05):
    """One-sided 95 % Clopper-Pearson lower bound."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        p = (lo + hi) / 2; tail = sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)); lo, hi = (p, hi) if tail < a else (lo, p)
    return lo if k else 0.0


V = list(dict.fromkeys(q["variant"] for q in R)); Su = {v: cube(R, "variant", "success", v) for v in V}; o = dict(source=str(D.name), seeds=seeds, pairs=len(seeds) * n_p, cases=2 * len(seeds) * n_p, variants={}, interventions={}, differences={})
for v in V:
    o["variants"][v] = dict(case_success=hb(Su[v].mean(2)), pairs_both_correct=hb(Su[v].min(2)), per_seed_pairs=Su[v].min(2).mean(1).tolist(), per_seed_cases=Su[v].mean((1, 2)).tolist(), safety_violations=sum(int(q["safety_violation"]) for q in R if q["variant"] == v), max_peak_mm=max(float(q["peak_mm"]) for q in R if q["variant"] == v))
for p in dict.fromkeys(q["policy"] for q in IV):
    o["interventions"][p] = {k: hb(cube(IV, "policy", k, p).mean(2)) for k in ("cf_changed", "cf_correct_change", "placebo_changed", "remeasured_changed")}
    o["interventions"][p]["per_seed_cf"] = cube(IV, "policy", "cf_correct_change", p).mean((1, 2)).tolist()
for a, b in (("M1", "M1-S"), ("M1", "M0"), ("M1", "M1-CF"), ("M1", "C1"), ("M1", "C2"), ("M1", "C3"), ("M1-Q", "M1-Q-S"), ("C2", "C2-S")):
    o["differences"][f"{a} - {b}"] = hb(Su[a].mean(2) - Su[b].mean(2))


def verdict(m):
    v, i, d = o["variants"][m], o["interventions"][m], o["differences"][f"{m} - {m}-S"]
    c = {"pairs both correct >= 0.80": v["pairs_both_correct"][0] >= Cr["pairs_both_correct_min"], "true - shuffled >= 0.15": d[0] >= Cr["true_minus_shuffled_min"], "lower CI of advantage > 0": d[1] > Cr["ci_low_above"], "correct change after CF >= 0.80": i["cf_correct_change"][0] >= Cr["cf_correct_change_min"],
         "change after placebo <= 0.05": i["placebo_changed"][0] <= Cr["placebo_change_max"], "zero safety violations": sum(x["safety_violations"] for x in o["variants"].values()) <= Cr["safety_violations_max"]}
    return c


pos = o["variants"]["C2"]["pairs_both_correct"][0] >= Cr["positive_control_pairs_min"] and o["interventions"]["C2"]["cf_correct_change"][0] >= Cr["positive_control_pairs_min"]
o["criteria_M1"], o["criteria_M1Q_secondary"], o["positive_control_ok"] = verdict("M1"), verdict("M1-Q"), bool(pos)
o["verdict"] = "INCONCLUSIVE" if not pos or (o["criteria_M1"]["true - shuffled >= 0.15"] and not o["criteria_M1"]["lower CI of advantage > 0"]) else "GO" if all(o["criteria_M1"].values()) else "NO-GO"
k = sum(x >= Cr["pairs_both_correct_min"] for x in o["variants"]["M1"]["per_seed_pairs"]); o["seeds_passing"] = dict(passed=k, of=len(seeds), one_sided_95_lower=cp_low(k, len(seeds)))
(D / "results.json").write_text(json.dumps(o, indent=1))


def bars(f, title, items, w=760, L=230):
    h = 60 + 30 * len(items); X = lambda v: L + (w - L - 70) * v; s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="system-ui,sans-serif" font-size="13"><rect width="{w}" height="{h}" fill="#fff"/><text x="12" y="22" font-size="15" font-weight="600" fill="#1a1a1a">{title}</text>']
    for t in (0, 0.25, 0.5, 0.75, 1):
        s.append(f'<line x1="{X(t)}" x2="{X(t)}" y1="34" y2="{h - 22}" stroke="#ddd"/><text x="{X(t)}" y="{h - 7}" text-anchor="middle" fill="#666" font-size="11">{round(100 * t)}%</text>')
    for i, (n, v) in enumerate(items):
        y = 40 + 30 * i; s.append(f'<text x="{L - 10}" y="{y + 14}" text-anchor="end" fill="#1a1a1a">{n}</text><rect x="{L}" y="{y}" width="{max(X(v[0]) - L, 1):.1f}" height="18" rx="3" fill="#2a6fbb"/><line x1="{X(v[1]):.1f}" x2="{X(v[2]):.1f}" y1="{y + 9}" y2="{y + 9}" stroke="#1a1a1a" stroke-width="1.5"/><text x="{X(max(v[0], v[2])) + 7:.1f}" y="{y + 14}" fill="#1a1a1a">{100 * v[0]:.1f}%</text>')
    (D / f).write_text("".join(s) + "</svg>")


N = {"C0": "C0 losowa", "C1": "C1 stała", "C2": "C2 analityczna", "C3": "C3 próg", "M0": "M0 bez historii", "M1": "M1 uczony, z historią", "M1-S": "M1-S pamięć tasowana", "M1-CF": "M1-CF cudzy wynik sondy", "M1-P": "M1-P placebo", "M1-Q": "M1-Q uczony z nagrody", "M1-Q-S": "M1-Q-S tasowana"}
bars("fig_pairs.svg", "Pary z obiema poprawnymi decyzjami", [(N[v], o["variants"][v]["pairs_both_correct"]) for v in N]); bars("fig_cases.svg", "Trafienia w cel (pojedyncze przypadki)", [(N[v], o["variants"][v]["case_success"]) for v in N])
bars("fig_interventions.svg", "Zmiana decyzji po podmianie", [(f"{a}: {t}", o["interventions"][a][b]) for a in ("M1", "M1-Q", "M0", "C2") for t, b in (("cudzy wynik sondy", "cf_correct_change"), ("placebo", "placebo_changed"))])
K = rd("learning_curve.csv"); xs = sorted({int(q["interactions"]) for q in K}); W, H, X, Y = 640, 320, lambda x: 60 + 440 * (np.log2(x) - np.log2(xs[0])) / (np.log2(xs[-1]) - np.log2(xs[0])), lambda v: 270 - 220 * v
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,sans-serif" font-size="13"><rect width="{W}" height="{H}" fill="#fff"/><text x="12" y="22" font-size="15" font-weight="600" fill="#1a1a1a">Krzywa uczenia: pary z obiema poprawnymi decyzjami (osobne pary walidacyjne)</text>']
for t in (0, 0.5, 1):
    s.append(f'<line x1="60" x2="500" y1="{Y(t)}" y2="{Y(t)}" stroke="#ddd"/><text x="52" y="{Y(t) + 4}" text-anchor="end" fill="#666" font-size="11">{round(100 * t)}%</text>')
s += [f'<text x="{X(x):.0f}" y="288" text-anchor="middle" fill="#666" font-size="11">{x}</text>' for x in xs] + ['<text x="280" y="308" text-anchor="middle" fill="#666" font-size="11">własne interakcje (sonda i ruch liczone osobno)</text>']
for j, (m, c) in enumerate((("M1", "#2a6fbb"), ("M1-Q", "#c2571a"), ("M0", "#666"))):
    Z = [[float(q["pairs_both_correct"]) for q in K if q["model"] == m and int(q["interactions"]) == x] for x in xs]; s.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="{" ".join(f"{X(x):.1f},{Y(np.mean(z)):.1f}" for x, z in zip(xs, Z))}"/><text x="512" y="{70 + 20 * j}" fill="{c}">{m}</text>')
    s += [f'<circle cx="{X(x) + 4 * (j - 1):.1f}" cy="{Y(v):.1f}" r="2.5" fill="{c}" fill-opacity=".45"/>' for x, z in zip(xs, Z) for v in z]
(D / "fig_learning_curve.svg").write_text("".join(s) + "</svg>")
f3 = lambda v: "%.3f [%.3f; %.3f]" % tuple(v)
for v in V:
    q = o["variants"][v]; print(f"{v:7s} cases {f3(q['case_success'])}  pairs {f3(q['pairs_both_correct'])}  per seed {[round(x, 2) for x in q['per_seed_pairs']]}  viol {q['safety_violations']} peak {q['max_peak_mm']:.0f}")
for p, q in o["interventions"].items():
    print(f"{p:5s}", {a: f3(b) for a, b in q.items() if a != "per_seed_cf"})
print({a: f3(b) for a, b in o["differences"].items()}); print(o["criteria_M1"], "\nsecondary M1-Q", o["criteria_M1Q_secondary"], "\npositive control", o["positive_control_ok"], o["seeds_passing"], "\nVERDICT", o["verdict"])
