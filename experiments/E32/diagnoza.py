"""E32, przygotowanie projektu: gdzie widzenie w E31 traciło cele. Tylko zapisane wyniki (logs/E31), po fakcie, bez symulatora.   python diagnoza.py > logs/E32/diagnoza.log"""
import glob
import json
from pathlib import Path

import numpy as np

L = Path(__file__).resolve().parents[2] / "logs/E31"
wcz = lambda p: [json.load(open(f)) for f in sorted(glob.glob(str(L / p)))]
norm = lambda a, b: float(np.hypot(*np.subtract(a, b)))
med = lambda x: round(float(np.median(x)), 2)

for v in ("ideal", "tapir512", "tapir512+", "dis"):
    D = wcz(f"egzW/s*_C@{v}.json"); assert len(D) == 6
    C = [c for d in D for o in d["okresy"] for c in o["cele"]]; K = [k for c in C for k in c["kroki"]]; assert len(K) == 480
    print(f"\n== {v}: cele na robota {med([np.mean([sum(c['trafiony'] for c in o['cele']) for o in d['okresy']]) for d in D])}, z tego z punktem widocznym po każdym ruchu "
          f"{med([np.mean([sum(c['trafiony'] and all(k['vis'] for k in c['kroki']) for c in o['cele']) for o in d['okresy']]) for d in D])}; punkt niewidoczny po {1 - np.mean([k['vis'] for k in K]):.0%} ruchów")
    if v == "ideal": continue
    for nm, vis in (("widoczny", True), ("niewidoczny", False)):
        q = [(norm(k["m"], k["u2"]), k["w"]) for k in K if k["vis"] == vis]; e, w = np.array(q).T
        print(f"  punkt {nm}: n {len(e)}, mediana błędu {med(e)} px, błąd > 10 px {np.mean(e > 10):.0%}, model pewny (≥ 0,5) {np.mean(w >= .5):.0%}, z pewnych błędne {np.mean(e[w >= .5] > 10):.0%}")
    r = dict(niewidoczny=0, blad_przy_widocznym=0, bez_bledu=0); T = [c for c in C if not c["trafiony"]]
    for c in T:
        r[next(("niewidoczny" if not k["vis"] else "blad_przy_widocznym" for k in c["kroki"] if not k["vis"] or norm(k["m"], k["u2"]) > 10), "bez_bledu")] += 1
    print("  nietrafione cele", len(T), "pierwsza rzecz, która poszła źle:", r)
    P = [(c["kroki"][i - 1], k) for c in C for i, k in enumerate(c["kroki"]) if k["powrot"]]
    if P: print(f"  cofnięcia {len(P)}, ruchy niepewne {sum(not k['zm'] for k in K)} z {len(K)}, razem bez powtórzeń {sum((not k['zm']) or k['powrot'] for k in K)}; po cofnięciu punkt widoczny {np.mean([k['vis'] for _, k in P]):.0%}, model pewny {np.mean([k['w'] >= .5 for _, k in P]):.0%}")

print("\n== część P (idealny pomiar, 12 robotów, wariant C): utrata widoczności w ruchu, gdy punkt był widoczny")
R, kadr = [], []
for d in wcz("egzP/s*_C.json") + wcz("egzP2/s*_C.json"):
    for o in d["okresy"]:
        for c in o["cele"]:
            pv = True
            for k in c["kroki"]:
                if pv: R.append((norm(k["u2"], k["u"]), not k["vis"]))
                if pv and not k["vis"]: kadr.append(not (0 <= k["u2"][0] < 640 and 0 <= k["u2"][1] < 480))
                pv = k["vis"]
A = np.array(R, float)
for a, b in ((0, 20), (20, 40), (40, 80), (80, 120), (120, 200), (200, 999)):
    m = (A[:, 0] >= a) & (A[:, 0] < b); print(f"  ruch {a}-{b} px: n {m.sum()}, utrata na ruch {A[m, 1].mean():.0%}, na 100 px drogi {100 * A[m, 1].sum() / A[m, 0].sum():.0%}")
print(f"  utrat {len(kadr)}: poza kadrem {np.mean(kadr):.0%}, reszta zasłonięta")

W = {v: np.array([[sum(c["trafiony"] for c in o["cele"]) for o in d["okresy"]] for d in wcz(f"egzW/s*_C@{v}.json")], float) for v in ("tapir512", "tapir512+")}
x = W["tapir512+"] - W["tapir512"]; print(f"\n== moc: różnica tapir512+ − tapir512, odchylenie między robotami przy 2 okresach {x.mean(1).std(ddof=1):.2f}, jednego okresu {x.std(ddof=1):.2f}")
r = np.random.default_rng(1)
for sd in (0.7, 1.0):
    for ef in (0.75, 1.0, 1.5):
        o = {}
        for n in (12, 16):
            d = r.normal(ef, sd, (500, n)); o[n] = np.mean([np.percentile(np.median(y[r.integers(n, size=(2000, n))], 1), 0.5) > 0 and np.median(y) >= 0.5 for y in d])
        print(f"  odch. {sd}, prawdziwy zysk {ef}: szansa POTWIERDZONE (99%) " + ", ".join(f"{n} robotów {p:.0%}" for n, p in o.items()))
s = [int(np.load(f)["czas_sym_s"]) for f in sorted(glob.glob(str(L / "dzieci/dane_*.npz")))]; print("\n== dzieciństwo [s na robota]", s, "mediana", int(np.median(s)))
