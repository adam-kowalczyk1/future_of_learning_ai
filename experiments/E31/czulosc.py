"""E31, po fakcie: czy werdykty zależą od ziarna bootstrapu (200 ziaren po 10 000) i co mówi przedział z 1 000 000 losowań. Reguły i dane bez zmian.
  python czulosc.py KATALOG[,KATALOG]"""
import sys
import numpy as np
from e31_analiza import wczytaj, roz, na_robota, blad, ZM
D = wczytaj(sys.argv[1]); U = ("U1",); R = ("R0", "R1")
T = dict(J1=("C", "A", ZM), J2=("C", "B", ZM), J3=("C", "A", U), M1=("D", "C", R), M2=("E", "C", R), M4=("E", "D", ("X1", "U1")), M6=("E", "C", ("X2",)), M7=("E", "Etas", (*R, "X1")), M8=("E", "C", ("Z2", "Z3", "Z4", "X2", "U1")), M9=("Dwyr", "C", (*R, "X1", "U1")), M3=("E", "C", R), M5=("E", "C", ("X1",)))
def przedz(d, n, z): r = np.random.default_rng(z); return np.percentile(np.median(np.asarray(d)[r.integers(0, len(d), (n, len(d)))], 1), [0.2, 99.8])
def w(t, m, c):
    if t in ("M3", "M5"): return "P" if c[1] < 1 and m <= .9 else "O" if c[0] > .9 else "N"
    if t == "M8": return "P" if c[0] > -.5 else "O" if c[1] < 0 and m <= -.5 else "N"
    return "P" if c[0] > 0 and m >= .5 else "O" if c[1] < .5 else "N"
for t, (a, b, o) in T.items():
    if t in ("M3", "M5"): x, y = na_robota(D, a, o, blad), na_robota(D, b, o, blad); d = [x[s] / y[s] for s in sorted(x)]
    else: d = roz(D, a, b, o)
    m = float(np.median(d)); c = przedz(d, 1_000_000, 999); v = [w(t, m, przedz(d, 10_000, z)) for z in range(200)]
    print(t, f"mediana {m:+.3f} | milion losowań [{c[0]:+.3f}; {c[1]:+.3f}] {w(t, m, c)} | 200 ziaren:", {k: v.count(k) for k in "PON" if k in v}, "| roboty", np.round(np.sort(d), 2).tolist())
