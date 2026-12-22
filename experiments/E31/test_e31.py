"""Sprawdzenia E31: ślad wag = pochodna liczbowa; ruch w 6 kawałkach po 6 klatek = 36 klatek naraz (pętla z obrazem i bez); przetasowanie jest inne niż tożsamość. python test_e31.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e31 as Q  # noqa: E402
import jednostki as J  # noqa: E402

if __name__ == "__main__":
    U = J.C(Q.model(198), None, 198); z = np.zeros(6); U.nowy_cel(np.array([320.0, 240.0]), None); U._start(np.array([320.0, 240.0]), z, z); X = U.X(np.random.default_rng(0).normal(size=(3, 6)) * 0.3); w = np.random.default_rng(1).normal(size=12) * 0.05; I = 1e-5 * np.eye(12)
    F, Y = U.odczyt(X, w); H = U.slad(X, Y); N = np.stack([(U.odczyt(X, w + I[i])[0] - U.odczyt(X, w - I[i])[0]) / 2e-5 for i in range(12)], 2); b = np.abs(H - N).max() / np.abs(N).max(); print("ślad: błąd względny", b); assert b < 1e-5
    assert all((np.random.default_rng([s, 3103]).permutation(12) != np.arange(12)).sum() >= 6 for s in range(198, 248))
    sw = Q.E.Sw(198, 3101); c0, g, _ = Q.E.cel(sw, 60, 0); cn = c0 + 0.15; P = []
    for k in (36, 6, 1):
        sw.reset(c0)
        for _ in range(36 // k):
            o = sw.krok(cn, k)
        P.append(np.r_[sw.punkt()[0], o["enkodery"] * 100])
    sw.w.zamknij(); print("położenie i enkodery po ruchu, krok 36/6/1:", *[p.round(3) for p in P]); assert max(np.abs(P[0][:2] - p[:2]).max() for p in P) < 0.5; print("OK")
