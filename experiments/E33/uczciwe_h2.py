"""E33: H2 na równych warunkach (po wyniku, opisowo): C z enkoderami po ruchu (uczciwe_c.py) wobec G1; iloraz na robota, bootstrap mediany jak w e33_analiza.py."""
import json, sys
import numpy as np
sys.path.insert(0, "experiments/E33"); from e33_analiza import mniejszy
A = {}
for s in range(236, 248):
    c = json.load(open(f"logs/E33/c_enk/s{s}.json")); L = []
    for kat in ("egzP", "egzP2"):
        g = np.array(json.load(open(f"logs/E33/zycia/{kat}_s{s}.json"))[f"logs/E31/{kat}/s{s}_C.json|G1"], float); z = json.load(open(f"logs/E31/{kat}/s{s}_C.json")); q = np.array([k["u2"] for o in z["okresy"] for x in o["cele"] for k in x["kroki"]]); L.append(np.c_[g, np.array(c[kat])[:, 0], (q[:, 0] >= 0) & (q[:, 0] < 640) & (q[:, 1] >= 0) & (q[:, 1] < 480)])
    A[s] = np.concatenate(L)  # 0 okres 1 nr 2 widziane 3 vis 4 G1 5 ruch 6 pierwszy 7 C przed ruchem 8 C z enkoderami 9 w kadrze
for n, w in {"pierwszy raz zasłonięte": lambda a: a[:, 6] == 1, "pierwszy raz, w kadrze": lambda a: (a[:, 6] == 1) & (a[:, 9] == 1), "pierwszy raz, po ≥5 ruchach w świecie (zmiana już zauważona)": lambda a: (a[:, 6] == 1) & (a[:, 1] > 5), "pierwszy raz, po 1 widzianej": lambda a: (a[:, 6] == 1) & (a[:, 2] == 1), "pierwszy raz, po ≥3 widzianych": lambda a: (a[:, 6] == 1) & (a[:, 2] >= 3), "widoczne": lambda a: a[:, 3] == 1, "widoczne po ≥3": lambda a: (a[:, 3] == 1) & (a[:, 2] >= 3)}.items():
    m = lambda c: [np.median(A[s][w(A[s]), c]) for s in A if w(A[s]).any()]; r = mniejszy(m(4), m(8)); print(f"{n}: G1 {r['mediany'][0]} px, C z enkoderami {r['mediany'][1]} px, C przed ruchem {np.median(m(7)):.1f} px | iloraz G1/C {r['iloraz']} {r['ci99']} | przypadków {sum(int(w(A[s]).sum()) for s in A)}")
x = [np.median(a[(a[:, 3] == 0) & (a[:, 2] >= 3) & (a[:, 9] == 1), 4]) for a in A.values()]; from e33_analiza import ponizej; print("H1 tylko w kadrze, opisowo", ponizej(x, 10.0))
