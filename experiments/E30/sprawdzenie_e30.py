"""Niezależna kontrola najważniejszych liczb E30: osobny kod, liczy trafienia od nowa z odległości końcowej każdego celu i sprawdza budżet, kompletność oraz własną pewność.
  python sprawdzenie_e30.py KATALOG_SERWO KATALOG_SLEDZENIE"""
import collections
import glob
import json
import os
import random
import statistics as st
import sys

BAZA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); bledy = []


def czytaj(kat):
    T = collections.defaultdict(dict)
    for p in glob.glob(os.path.join(BAZA, kat, "s*.json")):
        n = os.path.basename(p)[:-5]; s, w = int(n[1:4]), n[5:]
        for o in json.load(open(p))["okresy"]:
            r = sum(len(c["kroki"]) for c in o["cele"]); (bledy.append((p, o["nazwa"], "budżet", r)) if r != 40 else None); traf = 0
            for c in o["cele"]:
                if c["kroki"]:
                    ost = c["kroki"][-1]["d"]; traf += ost <= 10.0; (bledy.append((p, o["nazwa"], "niespójne d")) if abs(ost - c["d"]) > 1e-9 or (ost <= 10) != c["trafiony"] else None)
            T[w].setdefault(s, []).append((o["nazwa"], traf))
    return T


def porownaj(T, a, b, filtr):
    d = []
    for s in sorted(set(T[a]) & set(T[b])):
        x, y = ([t for n, t in T[w][s] if filtr(n)] for w in (a, b)); d.append(sum(x) / len(x) - sum(y) / len(y))
    random.seed(7); m = sorted(st.median(random.choices(d, k=len(d))) for _ in range(10000)); return f"{a} − {b}: mediana {st.median(d):+.2f} [{m[20]:+.2f}; {m[-21]:+.2f}] n={len(d)}"


if __name__ == "__main__":
    S = czytaj(sys.argv[1]); zm = lambda n: n != "P0"
    for a, b, f in (("B", "Bzap", zm), ("Bjedn", "B", zm), ("Bjedn", "Bhebb", zm), ("B", "Bslepe", zm), ("Wkot", "Wabs", lambda n: ":N" in n), ("Wkotu", "B", zm)):
        print(porownaj(S, a, b, f))
    if len(sys.argv) > 2:
        L = czytaj(sys.argv[2])
        for a, b in (("pew", "stare"), ("pew+Wkotu", "stare"), ("pew+Wkotu", "pew"), ("stare+Wkotu", "stare")):
            print("śledzenie", porownaj(L, a, b, lambda n: True))
    print("pliki/okresy:", {w: (len(v), sum(map(len, v.values()))) for w, v in S.items()}, "niezgodności:", len(bledy), bledy[:3])
