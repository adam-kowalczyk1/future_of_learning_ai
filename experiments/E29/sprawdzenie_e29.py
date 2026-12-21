"""Niezależne sprawdzenie E29 etap 1 (tylko odczyt): liczba celów osiągniętych liczona od nowa z surowych odległości po każdym ruchu (inny kod niż w e29.py i
e29_analiza.py), budżet 40 interakcji na okres, drugi bootstrap (rng(1), 20 000) dla tez P1, P2, P4, P5."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]; K = R / (sys.argv[1] if len(sys.argv) > 1 else "logs/E29/etap1"); a, b = map(int, sys.argv[2].split("-")) if len(sys.argv) > 2 else (212, 235)


def gz(f):
    Z = pickle.load(open(f, "rb")); out, bud = [], []
    for o in Z["okresy"]:
        n = sum(len(c["kroki"]) for c in o["cele"]); bud.append(n); out.append(sum(1 for c in o["cele"] if c["kroki"] and c["kroki"][-1]["d"] <= 10.0))
    return out, bud


def b2(x):
    r = np.random.default_rng(1); x = np.asarray(x, float); m = np.array([np.median(r.choice(x, len(x))) for _ in range(20000)]); return [float(np.quantile(m, 0.005)), float(np.quantile(m, 0.995))]


W, budzet_ok, rozn = {}, True, 0
for s in range(a, b + 1):
    for v in ("A", "B", "C", "E", "Ebliz"):
        f = K / f"s{s}_{v}.pkl"
        if f.exists():
            g, bud = gz(f); W.setdefault(v, {})[s] = g; budzet_ok &= all(x == 40 for x in bud)
S = [s for s in range(a, b + 1) if all(s in W.get(v, {}) and len(W[v][s]) == 9 for v in ("A", "B", "C", "E", "Ebliz"))]; zm = lambda v: np.array([np.mean(W[v][s][1:5]) for s in S]); ok = lambda v, i: np.array([W[v][s][i] for s in S])
out = dict(roboty=len(S), budzet_40_na_okres=bool(budzet_ok))
if S:
    for nm, d in (("P1 E−A zmiany", zm("E") - zm("A")), ("P2 C−B zmiany", zm("C") - zm("B")), ("P4 E−bliźniak X2", ok("E", 8) - ok("Ebliz", 8)), ("P5 E R0−P0", ok("E", 5) - ok("E", 0))):
        out[nm] = dict(mediana=float(np.median(d)), ci99=b2(d))
    A = json.load(open(K / "analiza.json")) if (K / "analiza.json").exists() else None
    if A:
        out["zgodnosc_median_z_analiza"] = bool(all(abs(out[k]["mediana"] - A["tezy_glowne"][k2]["mediana"]) < 1e-9 for k, k2 in (("P1 E−A zmiany", "P1: E − A (zmiany)"), ("P2 C−B zmiany", "P2: C − B (zmiany)"))))
json.dump(out, open(K / "sprawdzenie.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False))
