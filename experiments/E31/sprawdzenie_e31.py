"""E31: niezależna kontrola najważniejszych liczb (osobny kod: bez e31_analiza i e30_analiza; trafienie liczone od nowa z surowych ruchów i celu).
  python sprawdzenie_e31.py ANALIZA.json KATALOG[,KATALOG] [KATALOG_RGB]"""
import glob
import json
import random
import statistics as st
import sys


def czytaj(kat):
    D = {}
    for K in kat.split(","):
        for f in glob.glob(f"{K}/s*_*.json"):
            Z = json.load(open(f)); s, w = Z["robot"], Z["wariant"]; D.setdefault((s, w), {})[K] = Z["okresy"]
            for o in Z["okresy"]:
                n = sum(len(c["kroki"]) for c in o["cele"]); assert n == 40, (f, o["nazwa"], n)
                for c in o["cele"]:
                    k = c["kroki"]; d = ((k[-1]["u2"][0] - c["g"][0]) ** 2 + (k[-1]["u2"][1] - c["g"][1]) ** 2) ** 0.5 if k else 1e9; c["moje"] = d <= 10.0; assert abs(d - c["d"]) < 0.05 or not k, f
                    assert c["moje"] == c["trafiony"] or abs(d - 10) < 0.05, f
    return D


def srednia(D, s, w, okr):
    return st.mean(st.mean(sum(c["trafiony"] for c in o["cele"]) for o in O if o["nazwa"].split(":")[0] in okr) for O in D[(s, w)].values())


def porownaj(D, a, b, okr):
    R = sorted({s for s, w in D if w == a} & {s for s, w in D if w == b}); d = [srednia(D, s, a, okr) - srednia(D, s, b, okr) for s in R]; r = random.Random(1); m = sorted(st.median(r.choices(d, k=len(d))) for _ in range(10000)); return st.median(d), m[20], m[-21], len(d)


if __name__ == "__main__":
    W = json.load(open(sys.argv[1])); D = czytaj(sys.argv[2]); print("pliki", sum(len(v) for v in D.values()), "| każdy okres ma 40 ruchów, trafienia policzone od nowa zgodne")
    G = {}
    if len(sys.argv) > 3:
        G = czytaj(sys.argv[3])
    Z = ("Z1", "Z2", "Z3", "Z4", "R0", "R1", "X1", "X2", "U1"); T = dict(J1=("C", "A", Z), J2=("C", "B", Z), J3=("C", "A", ("U1",)), M1=("D", "C", ("R0", "R1")), M2=("E", "C", ("R0", "R1")), M4=("E", "D", ("X1", "U1")), M6=("E", "C", ("X2",)), M7=("E", "Etas", ("R0", "R1", "X1")), M8=("E", "C", ("Z2", "Z3", "Z4", "X2", "U1")), M9=("Dwyr", "C", ("R0", "R1", "X1", "U1")), W1=("C@tapir512+", "C@dis", ("Z1", "Z2")), W2=("C@tapir512+", "C@tapir512", ("Z1", "Z2")), W3=("C@tapir512+", "C@ideal", ("Z1", "Z2")))
    for t, (a, b, okr) in T.items():
        k = next((k for k in W if k.startswith(t + " ")), None)
        if k:
            DD = G if t[0] == "W" else D; m, l, h, n = porownaj(DD, a, b, okr); q = W[k]; ok = abs(m - q["mediana"]) < 0.01 and abs(l - q["ci996"][0]) < 0.35 and abs(h - q["ci996"][1]) < 0.35 and n == q["n"]; print(f"{t}: moje {m:+.3f} [{l:+.2f}; {h:+.2f}] n={n} | raport {q['mediana']:+.3f} {q['ci996']} {q['werdykt']} | {'ZGODNE' if ok else 'NIEZGODNE'}")
    # M3 i M5: iloraz błędów przewidywania w pierwszych 5 ruchach (dopisane po zamrożeniu; kryteriów nie zmienia, tylko liczy to samo drugim kodem)
    def pierwsze(s, w, okr):
        x = []
        for O in D[(s, w)].values():
            y = []
            for o in O:
                if o["nazwa"].split(":")[0] in okr:
                    k = [q for c in o["cele"] for q in c["kroki"]][:5]; odl = lambda a, b: ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5; y.append(sum(min(odl(q["pred"], q["u2"]), 100) for q in k) / sum(odl(q["u"], q["u2"]) for q in k))
            x.append(st.mean(y))
        return st.mean(x)
    for t, okr in (("M3", ("R0", "R1")), ("M5", ("X1",))):
        q = next((W[k] for k in W if k.startswith(t + " ")), None); R = sorted({s for s, w in D if w == "E"} & {s for s, w in D if w == "C"})
        if q:
            m = st.median(pierwsze(s, "E", okr) / pierwsze(s, "C", okr) for s in R); print(f"{t}: moje {m:.3f} n={len(R)} | raport {q['iloraz']} {q['ci996']} {q['werdykt']} | {'ZGODNE' if abs(m - q['iloraz']) < 0.002 else 'NIEZGODNE'}")
