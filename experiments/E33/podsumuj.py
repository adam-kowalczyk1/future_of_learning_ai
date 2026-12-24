"""Zbiorcze liczby z plików e33.py.   python podsumuj.py PLIK..."""
import json, sys
import numpy as np
D = {}
for f in sys.argv[1:]:
    for k, v in json.load(open(f)).items(): D.setdefault(k.split("|")[1], []).append(np.array(v, float))
for w, L in D.items():
    A = np.concatenate(L); h = A[:, 3] == 0; md = lambda m, c=4: (round(float(np.median(A[m, c])), 1), int(m.sum())) if m.any() else None; r = lambda m: [round(float(np.median(B[m(B), 4])), 1) if m(B).any() else None for B in L]
    print(f"{w}: żyć {len(L)} | zasłonięte ≥3 {md(h & (A[:, 2] >= 3))}, wszystkie {md(h)}, do 10 px {np.mean(A[h, 4] <= 10):.0%} | na życie: ≥3 {r(lambda B: (B[:, 3] == 0) & (B[:, 2] >= 3))} wszystkie {r(lambda B: B[:, 3] == 0)}")
    print("   zasłonięte wg widzianych póz", {i: md(h & (A[:, 2] == i)) for i in range(1, 6)}, "| widoczne", {i: md(~h & (A[:, 2] == i))[0] for i in range(1, 6)}); print("   zasłonięte wg okresu", [md(h & (A[:, 0] == i)) for i in range(10)], "| ≥3:", [md(h & (A[:, 2] >= 3) & (A[:, 0] == i)) for i in range(10)])
    print("   pierwsze zasłonięcie: geometria", md(A[:, 6] == 1), "C z E31", md(A[:, 6] == 1, 7), "| widoczne: geometria", md(~h), "C", md(~h, 7))
