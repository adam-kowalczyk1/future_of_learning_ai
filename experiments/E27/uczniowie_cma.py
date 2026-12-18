"""CMA-ES skopiowany z experiments/FLOWER/uczniowie.py (bez zmian)."""
import numpy as np


class CMA:
    def __init__(s, r, m, sig=0.4, lam=10):
        d = s.d = m.size; s.r, s.m, s.s, s.lam = r, m.ravel().copy(), sig, lam; mu = lam // 2; w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1)); s.w = w / w.sum(); s.mu = 1 / (s.w**2).sum()
        s.cs = (s.mu + 2) / (d + s.mu + 5); s.ds = 1 + s.cs + 2 * max(0, np.sqrt((s.mu - 1) / (d + 1)) - 1); s.cc = (4 + s.mu / d) / (d + 4 + 2 * s.mu / d); s.c1 = 2 / ((d + 1.3) ** 2 + s.mu); s.cm = min(1 - s.c1, 2 * (s.mu - 2 + 1 / s.mu) / ((d + 2) ** 2 + s.mu)); s.C, s.ps, s.pc, s.n, s.B = np.eye(d), np.zeros(d), np.zeros(d), np.sqrt(d) * (1 - 1 / (4 * d) + 1 / (21 * d * d)), []

    def daj(s):
        l, V = np.linalg.eigh(s.C); s.V = V @ np.diag(np.sqrt(np.maximum(l, 1e-12))) @ V.T; return np.clip(s.m + s.s * s.V @ s.r.normal(size=s.d), -1, 1)

    def wez(s, x, e):
        s.B.append((e, x))
        if len(s.B) == s.lam:
            X = np.array([b[1] for b in sorted(s.B, key=lambda b: b[0])[: len(s.w)]]); s.B = []; y = (X - s.m) / s.s; yw = s.w @ y; s.m = s.m + s.s * yw; s.ps = (1 - s.cs) * s.ps + np.sqrt(s.cs * (2 - s.cs) * s.mu) * np.linalg.solve(s.V, yw); s.pc = (1 - s.cc) * s.pc + np.sqrt(s.cc * (2 - s.cc) * s.mu) * yw
            s.C = (1 - s.c1 - s.cm) * s.C + s.c1 * np.outer(s.pc, s.pc) + s.cm * (y.T * s.w) @ y; s.s = min(1.0, s.s * np.exp(s.cs / s.ds * (np.linalg.norm(s.ps) / s.n - 1)))
