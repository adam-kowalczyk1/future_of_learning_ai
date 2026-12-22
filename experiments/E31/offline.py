"""E31 pilotaż: błąd przewidywania jednego ruchu na zapisanych życiach serwa (bez symulatora). Sprawdza, jaka postać relacji i jaka pamięć w ogóle może pomóc."""
import glob
import json
import sys

import numpy as np

NAZ = ["P0", "Z1", "Z2", "Z3", "Z4", "R0", "R1", "X1", "X2", "U1"]


def wczytaj(wz="logs/E31/pilot/dane/s*_A.json"):
    W = {}
    for f in sorted(glob.glob(wz)):
        J = json.load(open(f)); W[J["robot"]] = [dict(n=o["nazwa"], c=np.array([k["c"] for q in o["cele"] for k in q["kroki"]]), cn=np.array([k["cn"] for q in o["cele"] for k in q["kroki"]]), u=np.array([k["u"] for q in o["cele"] for k in q["kroki"]]), u2=np.array([k["u2"] for q in o["cele"] for k in q["kroki"]]), gi=np.array([q["gi"] for q in o["cele"] for _ in q["kroki"]])) for o in J["okresy"]]
    return W


def cechy(c, cn, u, tryb):
    """a ⊗ ψ(stan): stała, liniowa zależność wpływu od własnej pozy (środek ruchu) i od miejsca w obrazie."""
    a = cn - c; m = (c + cn) / 2; x = (u - [320, 240]) / 200
    psi = dict(J=np.ones((len(a), 1)), Jc=np.c_[np.ones(len(a)), m], Jcu=np.c_[np.ones(len(a)), m, x])[tryb]; return (a[:, :, None] * psi[:, None, :]).reshape(len(a), -1)


def dopasuj(F, Y, s0=200.0, r=10.0):
    A = F.T @ F / r ** 2 + np.eye(F.shape[1]) / s0 ** 2; return np.linalg.solve(A, F.T @ Y / r ** 2)


if __name__ == "__main__":
    W = wczytaj(); print(len(W), "robotów")
    med = lambda e, Y: np.median(np.linalg.norm(e, axis=1)) / np.median(np.linalg.norm(Y, axis=1))
    for tr in ("J", "Jc", "Jcu"):
        for r in (5, 10, 20):
            wew, dom, zle = [], [], []
            for s, O in W.items():
                for i, o in enumerate(O):  # uczenie na pierwszych celach okresu, test na ostatnich dwóch celach tego samego okresu
                    F, Y = cechy(o["c"], o["cn"], o["u"], tr), o["u2"] - o["u"]; t = o["gi"] >= o["gi"].max() - 1; wew.append(med(Y[t] - F[t] @ dopasuj(F[~t], Y[~t], r=r), Y[t]))
                q = lambda i, j: (lambda A, Bb: med((Bb["u2"] - Bb["u"]) - cechy(Bb["c"], Bb["cn"], Bb["u"], tr) @ dopasuj(cechy(A["c"], A["cn"], A["u"], tr), A["u2"] - A["u"], r=r), Bb["u2"] - Bb["u"]))(O[i], O[j])
                dom += [q(0, 5), q(1, 6)]; zle += [q(1, 5), q(2, 5), q(3, 5), q(4, 5)]
            print(tr, "r", r, "| wewnątrz okresu", round(np.median(wew), 2), "| pamięć właściwego świata (P0→R0, Z1→R1)", round(np.median(dom), 2), "| pamięć złego świata", round(np.median(zle), 2))
