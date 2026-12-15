"""E18-0, EKSPLORACYJNIE (PREREG Iteracja 118, dopisek 1): czy dźwięk niesie informację o tarciu ponad skutki i obciążenie, niezależnie od tego, czy robot umie jej użyć?
Odczyt z etykietami: regresja grzbietowa log tarcia ze średnich cech po k pchnięciach; kara z walidacji krzyżowej po przedmiotach nauki; wynik na nowych przedmiotach. → logs/E18/odczyt_laczony.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E18_0_pelny as P  # noqa: E402
from E17_4_analiza import ci  # noqa: E402

KARY = 10.0 ** np.arange(0, 5.5, 0.5)
SK = P.SK


def ridge(A, y, B, lam):
    return B @ np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ (y - y.mean())) + y.mean()


def odczyt(Ftr, ytr, Fte, yte):
    m, s = Ftr.mean(0), Ftr.std(0) + 1e-6
    A, B, los = (Ftr - m) / s, (Fte - m) / s, np.random.default_rng(0).permutation(len(ytr)) % 5
    bl = [np.mean([((ridge(A[los != f], ytr[los != f], A[los == f], l) - ytr[los == f]) ** 2).mean() for f in range(5)]) for l in KARY]
    p = ridge(A, ytr, B, KARY[int(np.argmin(bl))])
    return 1 - ((p - yte) ** 2).sum() / ((yte - ytr.mean()) ** 2).sum()


pilot = "--pilot" in sys.argv
wyn = {}
for seed in [P.PILOT] if pilot else P.SEEDY:
    d, n = P.zbierz(seed), P.N_UCZ * P.HIST
    Y = d["Y"] / SK
    F = {"skutki": np.concatenate([d["X"], Y, np.abs(Y), (d["X"][:, 2:4, None] * Y[:, None, :2]).reshape(len(Y), -1)], 1), "serwo": d["serwo"], "idealne": d["idealne"], "slaby": d["slaby"], "silny": d["silny"]}
    for zest in (("skutki",), ("skutki", "serwo"), ("skutki", "serwo", "slaby"), ("skutki", "serwo", "silny"), ("skutki", "slaby"), ("skutki", "silny"), ("slaby",), ("silny",), ("serwo",), ("idealne",)):
        G = np.concatenate([F[z] for z in zest], 1)
        for k in (1, 3, 5, 20):
            A, B = G[:n].reshape(P.N_UCZ, P.HIST, -1)[:, :k].mean(1), G[n:].reshape(P.N_TEST, 2 * P.HIST, -1)[:, :k].mean(1)
            for j, w in enumerate(("tarcie", "masa")):
                ya, yb = d["ob"][:n:P.HIST, j].astype(float), d["ob"][n :: 2 * P.HIST, j].astype(float)
                wyn.setdefault((" + ".join(zest), k, w), []).append(odczyt(A, ya, B, yb))
o = {}
for (z, k, w), v in wyn.items():
    o.setdefault(w, {}).setdefault(z, {})[str(k)] = ci(v)
for w in o:
    for s in ("slaby", "silny"):
        for k in (1, 3, 5, 20):
            o[w].setdefault("zysk z dźwięku " + s, {})[str(k)] = ci(np.array(wyn["skutki + serwo + " + s, k, w]) - np.array(wyn["skutki + serwo", k, w]))
    print(w, *(f"\n   {z:26s}" + " ".join(f"k{k}: {v[0]:+.2f} [{v[1]:+.2f}; {v[2]:+.2f}]" for k, v in q.items()) for z, q in o[w].items()))
Path("logs/E18/odczyt_laczony" + ("_pilot" if pilot else "") + ".json").write_text(json.dumps(dict(n=len(wyn["skutki", 1, "tarcie"]), miara="R² na nowych przedmiotach", odczyt=o), indent=1, ensure_ascii=False))
