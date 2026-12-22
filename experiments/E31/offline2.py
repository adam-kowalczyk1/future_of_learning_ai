"""E31 pilotaż, cd.: co warto pamiętać, gdy bazą jest wpływ przewidziany przez model (J0(poza, punkt) z W5c, zakotwiczony)?
Postaci zmiany: R (dodatek), g (wzmocnienie każdego kanału), M (mieszanie dwóch współrzędnych obrazu 2×2), Mg (oba)."""
import pickle
import sys

import numpy as np

import offline as O
import e31 as Q


class M0:
    def __init__(s, r): s.u = Q.P.__dict__ and __import__("e30_serwo").Wkot(Q.model(r), None, r)

    def J(s, u, c): return s.u.jak(u, Q.V.enk(s.u.A, c)[0], c)[0]


def dop(Jx, a, Y, tryb, it=8, lm=0.05, r=10.0):
    """→ (M 2×2, g 6, R 2×6); ściągane do „bez zmian”."""
    M, g, R = np.eye(2), np.ones(6), np.zeros((2, 6)); X = Jx * a[:, None, :]; n = len(a); sc = np.mean((X.sum(2)) ** 2) + 1
    if tryb == "R":
        A = a.T @ a / r ** 2 + np.eye(6) / 150 ** 2; R = np.linalg.solve(A, a.T @ (Y - X.sum(2)) / r ** 2).T
    for _ in range(it if tryb in ("g", "M", "Mg") else 0):
        if "g" in tryb:
            Z = np.einsum("ij,njk->nik", M, X).reshape(-1, 6); s0 = lm * sc * n; g = 1 + np.linalg.solve(Z.T @ Z + s0 * np.eye(6), Z.T @ (Y.reshape(-1) - Z.sum(1)))
        if "M" in tryb:
            Z = X @ g; s0 = lm * sc * n; M = np.eye(2) + np.linalg.solve(Z.T @ Z + s0 * np.eye(2), Z.T @ (Y - Z)).T
    return M, g, R


def przew(Jx, a, th): M, g, R = th; return ((Jx * a[:, None, :]) @ g) @ M.T + a @ R.T


if __name__ == "__main__":
    W = O.wczytaj(); W = {k: v for k, v in W.items()}; bl = lambda e, Y: np.linalg.norm(e, axis=1).mean() / np.linalg.norm(Y, axis=1).mean(); T = {}
    for s, OO in W.items():
        m = M0(s); D = []
        for o in OO:
            a = o["cn"] - o["c"]; k = np.abs(a).max(1) > 1e-6; D.append((np.array([m.J(u, c) for u, c in zip(o["u"][k], o["c"][k])]), a[k], (o["u2"] - o["u"])[k]))
        W[s] = D
    for tr in ("0", "R", "g", "M", "Mg"):
        th = {s: [dop(*d, tr) for d in D] for s, D in W.items()}; ile = lambda i, j: np.median([bl(D[j][2] - przew(*D[j][:2], th[s][i]), D[j][2]) for s, D in W.items()])
        kr = [np.median([bl(D[j][2][n:] - przew(D[j][0][n:], D[j][1][n:], dop(D[j][0][:n], D[j][1][:n], D[j][2][:n], tr)), D[j][2][n:]) for s, D in W.items() for j in range(1, 5)]) for n in (3, 6, 12, 20)]
        print(f"{tr:3s} dom własny {ile(0, 0):.2f} | P0→R0 {ile(0, 5):.2f} | Z1→R1 {ile(1, 6):.2f} | dom→Z1..4 {np.median([ile(0, j) for j in (1, 2, 3, 4)]):.2f} | dopasowane do siebie Z {np.median([ile(j, j) for j in (1, 2, 3, 4)]):.2f} | nauka od zera po 3/6/12/20 ruchach {np.round(kr, 2).tolist()}")
