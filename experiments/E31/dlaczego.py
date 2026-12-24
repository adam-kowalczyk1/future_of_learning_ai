"""E31, po fakcie, tylko opisowo: krzywa uczenia w okresie, przywołania pamięci, cele utknięte.
  python dlaczego.py KATALOG[,KATALOG]"""
import sys
import numpy as np
from e31_analiza import wczytaj, blad, na_robota, ZM
D = wczytaj(sys.argv[1]); kr = lambda o: [k for c in o["cele"] for k in c["kroki"]]; med = lambda x: float(np.median(list(x)))
print("BŁĄD przewidywania / długość ruchu, mediana po robotach, ruchy 1–3 | 4–10 | 11–40")
for okr in (("R0", "R1"), ("X1",), ("X2",), ("U1",)):
    for w in ("C", "D", "E", "Etas", "Dwyr"): print(okr, w, [round(med(na_robota(D, w, okr, lambda o: blad(o, a, b)).values()), 2) for a, b in ((0, 3), (3, 10), (10, 40))])
print("PRZYWOŁANIA: odsetek ruchów z przywołaniem; odsetek okresów z przywołaniem w ruchach 1–5; mediana pierwszego ruchu z przywołaniem")
for w in ("C", "D", "E", "Dtas", "Etas"):
    for okr in (("P0",), ("Z1", "Z2", "Z3", "Z4"), ("R0", "R1"), ("X1",), ("X2",), ("U1",)):
        S = [[k.get("skok", 0) > 0 for k in kr(o[n])] for Z in D[w].values() for o in Z.values() for n in okr]; p = [s.index(True) + 1 for s in S if any(s)]
        print(w, okr[0] + ("…" if len(okr) > 1 else ""), round(float(np.mean([np.mean(s) for s in S])), 3), round(float(np.mean([any(s[:5]) for s in S])), 2), med(p) if p else None)
print("CELE: trafione | nieudane (8 ruchów bez trafienia) | w tym utknięte: ostatnie 3 ruchy przesunęły punkt < 5 px łącznie, a komenda zmieniała się > 0,1 rad")
for w in ("A", "B", "C", "E", "Dwyr"):
    for okr in (("P0", "R0"), ("Z1", "Z3", "R1"), ("Z2", "Z4"), ("X1", "X2"), ("U1",)):
        T = N = U = 0
        for Z in D[w].values():
            for o in Z.values():
                for n in okr:
                    for c in o[n]["cele"]:
                        K = c["kroki"]; T += c["trafiony"]
                        if not c["trafiony"] and len(K) >= 8: N += 1; q = K[-3:]; U += sum(np.hypot(*np.subtract(k["u2"], k["u"])) for k in q) < 5 and sum(np.abs(np.subtract(k["cn"], k["c"])).max() for k in q) > .1
        print(w, okr, T, N, U, f"{U / max(N, 1):.0%}")
