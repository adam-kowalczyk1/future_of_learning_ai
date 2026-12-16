"""E21: niezależne sprawdzenie najważniejszych liczb raportu, bez kodu z E21_analiza.py (tylko surowe pliki żyć, biblioteka standardowa i inny rodzaj przedziału: t-Studenta zamiast bootstrapu). Dodatkowo błąd CREATE policzony od zera z zapisanego modelu.
  python scripts/E21_sprawdzenie.py → logs/E21/bieg/sprawdzenie.json"""
import json
import math
import statistics as st
import sys
from pathlib import Path

K, SEED = Path("logs/E21/bieg"), range(480, 504)
T983 = 2.5 + 0.074  # kwantyl t dla 98,3% i 23 stopni swobody (≈ 2,57)
zy = {(s, q): json.load(open(K / f"{s}_1000_s{q}.json")) for s in ("S1", "S2", "S3", "S4", "S5a") for q in SEED}
L = lambda s, q, a: math.log(sum(zy[s, q]["ocena"]["1000"][a][3:6]) / 3) - math.log(zy[s, q]["ocena"]["1000"]["K0"][0])


def prz(x):
    m, e = st.mean(x), T983 * st.stdev(x) / len(x) ** 0.5
    return [100 * (math.exp(v) - 1) for v in (m, m - e, m + e)]


w = dict(T1=prz([(L("S3", q, "CREATE") + L("S4", q, "CREATE")) / 2 for q in SEED]), zbedne=sum(len(zy[s, q]["zdarzenia"]) > 0 for s in ("S1", "S5a") for q in SEED))
SR = {a: st.mean((sum(L(s, q, a) for s in ("S1", "S2", "S3", "S4")) / 4) for q in SEED) for a in ("K0", "K1", "K2", "K3", "K4", "K6")}
naj = min(SR, key=SR.get)
w["T3"] = dict(wobec=naj, zmiana=prz([sum(L(s, q, "CREATE") - L(s, q, naj) for s in ("S1", "S2", "S3", "S4")) / 4 for q in SEED]))
w["pliki_1000"], w["zdarzenia_zgodne_z_K"] = len(list(K.glob("S*_1000_s*.json"))), all(len(r["zdarzenia"]) == r["K_koncowe"] for r in zy.values())
# od zera: zapisany model + ponownie wczytane światy testowe, proste pętle zamiast funkcji ocena()
import pickle  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E21 as G  # noqa: E402

sys.modules["__mp_main__"] = G
rozn = []
for q in (480, 481, 482):
    for s in ("S3", "S4"):
        a = pickle.load(open(K / "modele" / f"{s}_1000_s{q}.pkl", "rb"))["M"]["CREATE"]
        D, e = G.testy({"S3": "dwie", "S4": "cztery"}[s], q), []
        for j in range(12):
            for z in range(2):
                for k in (5, 10, 20):
                    jad = lambda X: np.array([[math.exp(-0.5 * sum(((u - v) / r / a.P.l) ** 2 for u, v, r in zip(x, p, G.SKALA_X))) for p in a.P.X] for x in X])
                    if not a.K:
                        c = np.zeros(0)
                    else:
                        J = jad(D["SX"][j, z][:k]); H = G.RHO * np.einsum("mn,nk,no->mok", J, a.C, a.al) / a.P.sk[:, None]
                        r = np.clip((D["SY"][j, z][:k] - J @ a.al - a.P.m) / a.P.sk, -4, 4)
                        # rozkład po chwili ostatniej zmiany, wprost z definicji
                        lw, ms, lp = [], [], [0.0]
                        ev = lambda i, t: (lambda g, b: (0.5 * b @ np.linalg.solve(g, b) - 0.5 * np.linalg.slogdet(g)[1], np.linalg.solve(g, b)))(np.eye(a.K) + G.TEMP ** 2 * sum(H[v].T @ H[v] for v in range(i, t)), G.TEMP ** 2 * sum(H[v].T @ r[v] for v in range(i, t)))
                        for t in range(1, k + 1):
                            l = [lp[i] + (t - i) * math.log(1 - a.h) + ev(i, t)[0] for i in range(t)]
                            lp.append(np.logaddexp.reduce(l) + math.log(a.h))
                        W = np.array([*l, lp[-1]]); W = np.exp(W - np.logaddexp.reduce(W))
                        c = sum(w_ * ev(i, k)[1] for i, w_ in enumerate(W[:-1]))
                    J = jad(D["X"][j][::6])
                    p = J @ a.al + a.P.m + (G.RHO * np.einsum("mn,nk,no,k->mo", J, a.C, a.al, c) if a.K else 0)
                    e.append(np.minimum(((D["Y"][j][::6] - p) ** 2).sum(1), 50).mean())
        # to samo funkcjami programu, na tych samych co szóstych pchnięciach
        D2 = {**D, "X": D["X"][:, ::6], "Y": D["Y"][:, ::6]}
        rozn.append(abs(float(np.mean(e)) / float(np.mean(G.ocena(D2, {"x": a}, {}, [], K0=a)["x"][3:6])) - 1))
w["model_od_zera_najwieksza_roznica_wzgledna"] = max(rozn)
(K / "sprawdzenie.json").write_text(json.dumps(w, indent=1, ensure_ascii=False))
print(json.dumps(w, indent=1, ensure_ascii=False))
