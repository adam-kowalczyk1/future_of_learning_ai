"""E32: pilotaż i bramka (roboty 236–241, opisowo). Cele na okres, różnice par, co robi stop.   python pilot.py [OKRESY: 2 = Z1–Z2 (T i I z E31), 4 = Z1–Z4]"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

L = Path(__file__).resolve().parents[2] / "logs"; n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
D = {}
for f in sorted(glob.glob(str(L / "E32/pilot/s*_*.json"))) + (sorted(glob.glob(str(L / "E31/egzW/s*_C@*.json"))) if n == 2 else []):
    s, w = Path(f).stem.split("_", 1); w = {"C@ideal": "I31", "C@tapir512": "T31", "C@tapir512+": "+31", "C@dis": "dis31"}.get(w, w); D.setdefault(w, {})[int(s[1:])] = json.load(open(f))["okresy"][:n]
G = {w: {s: np.mean([sum(c["trafiony"] for c in o["cele"]) for o in Z]) for s, Z in X.items()} for w, X in D.items()}
for w, X in D.items():
    C = [c for Z in X.values() for o in Z for c in o["cele"]]; K = [k for c in C for k in c["kroki"]]; assert all(sum(c["ruchy"] for c in o["cele"]) == 40 for Z in X.values() for o in Z)
    N = [c for c in C if not c["trafiony"]]; L_ = [np.hypot(*np.subtract(k["u2"], k["u"])) for k in K]; fal = sum(np.hypot(*np.subtract(c["kroki"][-1].get("m", c["kroki"][-1]["u2"]), c["g"])) <= 10 for c in N if c["kroki"])
    print(f"{w:7s} mediana {np.median(list(G[w].values())):.2f} średnia {np.mean(list(G[w].values())):.2f}", [round(float(x), 2) for x in G[w].values()], f"| niewidoczny {1 - np.mean([k['vis'] for k in K]):.0%}, stop {np.mean([k.get('stop', 0) > 0 for k in K]):.0%}, powroty {np.mean([k.get('powrot', False) for k in K]):.0%}, niepewne {1 - np.mean([k.get('zm', True) for k in K]):.0%}, ruch med {np.median(L_):.0f} px, fałszywe {fal}/{fal + len(C) - len(N)}, cele z 8 ruchami bez trafienia {sum(c['ruchy'] == 8 for c in N)}/{len(C)}")
for a, b in (("O", "T31"), ("O0", "T31"), ("O", "O0"), ("O", "I31"), ("OK", "T31"), ("OK", "I31"), ("OK", "O0"), ("S", "T31"), ("S0", "T31"), ("S", "S0"), ("O", "T"), ("O0", "T"), ("S", "T"), ("S0", "T"), ("O", "S"), ("O0", "S0"), ("K", "T"), ("I", "T"), ("I", "O")):
    if a in G and b in G:
        d = [G[a][s] - G[b][s] for s in sorted(set(G[a]) & set(G[b]))]; print(f"{a} − {b}: mediana {np.median(d):+.2f}, średnia {np.mean(d):+.2f}", [round(float(x), 2) for x in d])
