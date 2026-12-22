"""E31 pilotaż: ta sama relacja drugiego poziomu bez geometrii: 12 swobodnych wag (Y = X + A(X − środek) + b) zamiast obrotu i przesunięcia. Porównanie na tych samych danych."""
import sys

import numpy as np

import offline5 as G

S, bl, ks = G.S, G.bl, G.F.ks; F = 500.0


def pr12(q, X, f, sr): A = q[:9].reshape(3, 3); Y = X + (X - sr) @ A.T + q[9:]; return f * Y[:, :2] / np.maximum(Y[:, 2:], 0.05) + [320, 240]


def gn(P, q0, X1, X2, u, u2, f, sr, sq, starty, it=8, sp=25.0, sn=12.0):
    naj = (1e18, q0); d = u2 - u; Y = np.r_[(d / sn).ravel(), (u / sp).ravel()]; n = len(q0); I = np.eye(n) * 1e-3; g = lambda q: (lambda a, b: np.r_[((b - a) / sn).ravel(), (a / sp).ravel()])(P(q, X1, f, sr), P(q, X2, f, sr))
    for q in starty:
        q = q.copy()
        for _ in range(it):
            r = Y - g(q); w = 1 / (1 + (r / 3) ** 2); J = np.stack([(g(q + h) - g(q - h)) / 2e-3 for h in I], 1); q = q + np.clip(np.linalg.solve((J * w[:, None]).T @ J + np.diag(1 / sq ** 2), (J * w[:, None]).T @ r - (q - q0) / sq ** 2), -.3, .3)
        r = Y - g(q); c = (np.log1p((r / 3) ** 2) * 9).sum() + (((q - q0) / sq) ** 2).sum(); naj = min(naj, (c, q), key=lambda x: x[0])
    return naj[1]


md = lambda v: round(float(np.median(v)), 2)
for naz, P, n, sqs in (("obrót 6", G.pr, 6, [np.r_[np.full(3, .5), np.full(3, .15)]]), ("wagi 12", pr12, 12, [np.r_[np.full(9, a), np.full(3, b)] for a, b in ((.1, .1), (.25, .1), (.4, .15))])):
    for sq in sqs:
        for sp in (25.0, 1e4):
            z0 = np.zeros(n); st = lambda q0: [q0]; fit = lambda s, i, m=None, q0=z0: gn(P, q0, *[z[:m] for z in S[s]["d"][i]], S[s]["f"], S[s]["sr"], sq, st(q0), sp=sp)
            bw = lambda s, i, q, a=0: (lambda X1, X2, u, u2: bl((u2 - u)[a:] - (P(q, X2, S[s]["f"], S[s]["sr"]) - P(q, X1, S[s]["f"], S[s]["sr"]))[a:], (u2 - u)[a:]))(*S[s]["d"][i])
            H = {s: fit(s, 0) for s in S}; K = {(s, i): fit(s, i, None, H[s]) for s in S for i in ks[s]}
            print(naz, "sd", sq[0], "położenie", sp < 1e3, "| dom", md([bw(s, 0, H[s]) for s in S]), "R0", md([bw(s, 5, H[s]) for s in S]), "| kamera z domu", md([bw(s, i, H[s]) for s, i in K]), "dopas.", md([bw(s, i, q) for (s, i), q in K.items()]), "po 1/3/6/12/20", [md([bw(s, i, fit(s, i, m, H[s]), m) for s, i in K]) for m in (1, 3, 6, 12, 20)], "| Z1→R1", md([bw(s, 6, K[s, 1]) for s in S if (s, 1) in K]), "vs dom", md([bw(s, 6, H[s]) for s in S if (s, 1) in K]), "| K→X1", md([min(bw(s, 7, K[s, i]) for i in ks[s]) for s in S]), "vs dom", md([bw(s, 7, H[s]) for s in S]), flush=True)
