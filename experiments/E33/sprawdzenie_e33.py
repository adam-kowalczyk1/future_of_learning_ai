"""Niezależna kontrola E33: nie importuje e33.py ani e33_analiza.py. Liczy tylko z plików.
1. Kompletność i zgodność z zapisami E31: każda poza (widoczność, długość ruchu, błąd C, liczba widzianych póz) odtworzona wprost z życia.
2. Mediany na robota, przedziały 99% i werdykty własnym kodem.   python sprawdzenie_e33.py"""
import glob
import json
import re

import numpy as np

P = {}
for f in sorted(glob.glob("logs/E33/zycia/*.json")):
    for k, v in json.load(open(f)).items():
        zr, w = k.split("|"); s = int(re.search(r"s(\d+)_C", zr)[1]); n = 0; i = 0
        for io, o in enumerate(json.load(open(zr))["okresy"]):
            nr = 0
            for c in o["cele"]:
                wid, pv = 1, True
                for q in c["kroki"]:
                    nr += 1; r = v[i]; i += 1; d = lambda a, b: ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
                    assert r[0] == io and r[1] == nr and r[2] == wid and r[3] == int(q["vis"]) and r[6] == int(pv and not q["vis"]), (k, i)
                    assert abs(r[5] - d(q["u2"], q["u"])) < 0.06 and abs(r[7] - d(q["pred"], q["u2"])) < 0.006, (k, i)
                    wid += q["vis"]; pv = q["vis"]; n += 1
        assert i == len(v); P.setdefault(w, {}).setdefault(s, []).extend(v)
print({w: (len(d), {len(x) for x in d.values()}) for w, d in P.items()})
assert set(P) == {"G0", "G1"} and all(set(d) == set(range(236, 248)) for d in P.values())


def przedzial(x):
    x = np.asarray(x); r = np.random.default_rng(0); b = [np.median(x[r.integers(0, len(x), len(x))]) for _ in range(10000)]; return np.percentile(b, [0.5, 99.5]).round(3).tolist()


med = lambda L, war, c=4: float(np.median([r[c] for r in L if war(r)])); zas3 = lambda r: not r[3] and r[2] >= 3; R = range(236, 248); G = P["G1"]
x = [med(G[s], zas3) for s in R if sum(map(zas3, G[s])) >= 5]; c = przedzial(x); print("H1", round(np.median(x), 2), c, len(x), "POTWIERDZONE" if c[1] <= 10 else "ODRZUCONE" if c[0] > 10 else "NIEROZSTRZYGNIĘTE")
for n, a, b in (("H2", [med(G[s], lambda r: r[6]) for s in R], [med(G[s], lambda r: r[6], 7) for s in R]), ("H3", [med(G[s], lambda r: not r[3]) for s in R], [med(P["G0"][s], lambda r: not r[3]) for s in R])):
    q = np.array(a) / b; c = przedzial(q); m = np.median(q); print(n, round(m, 3), c, "POTWIERDZONE" if c[1] < 1 and m <= .9 else "ODRZUCONE" if c[0] > .9 else "NIEROZSTRZYGNIĘTE", "mediany", round(np.median(a), 1), round(np.median(b), 1))
