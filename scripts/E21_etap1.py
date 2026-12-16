"""E21, etap 1 (pomiar w symulatorze, bez uczenia reprezentacji): które z sześciu ukrytych właściwości da się rozróżnić z własnych pchnięć i czy dobrane pchnięcia pomagają bardziej niż losowe?
θ = (nachylenie w osi x, nachylenie w osi y [razem: kąt i kierunek], tarcie, masa, długość klocka, droga napędu). Metoda jak E21_identyfikowalnosc.py, ale TRZY niezależne zestawy szumu: dwa do oceny (iloczyn krzyżowy), trzeci wyłącznie do wyboru pchnięć diagnostycznych.
  python scripts/E21_etap1.py [-P 5] → logs/E21/etap1.json, etap1.npz"""
import dataclasses
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E21_identyfikowalnosc as I  # noqa: E402
from src.sim import dzwiek as D  # noqa: E402

E9 = I.E9
NAZWY = ("nachylenie x", "nachylenie y", "tarcie", "masa", "długość", "napęd")
LO = np.array([-13.0, -13.0, 0.27, np.log(0.5), 0.7, 0.7])  # nachylenie: wektor w kole o promieniu 13° < arctg 0,27 = 15,1°, więc klocek nie zjeżdża sam
HI = np.array([13.0, 13.0, 0.45, np.log(3.0), 1.3, 1.0])
NP, KROK, N, N_BAZ, N_POWT, PRIOR = 6, 0.6, 120, 16, 4, 1 / 3
KS = (1, 2, 5, 10, 20, 40, 100)


def fizyka(u):
    u = np.array(u, float)
    x, y = np.clip(u[:2], -1, 1)
    u[:2] = x * np.sqrt(1 - y * y / 2), y * np.sqrt(1 - x * x / 2)  # kwadrat → koło
    return (LO + HI) / 2 + u * (HI - LO) / 2


def ustaw(w, tx, ty, droga):
    """Wektor nachylenia [°] w osiach stołu i droga napędu."""
    a = np.radians(np.hypot(tx, ty))
    k = np.arctan2(ty, tx)
    w.m.opt.gravity[:] = [9.81 * np.sin(a) * np.cos(k), 9.81 * np.sin(a) * np.sin(k), -9.81 * np.cos(a)]
    w._droga = float(droga)
    return w


def klocek(mu, lm, dl):
    P = E9.PROSTOKAT
    return dataclasses.replace(P, fric=float(mu), mass=P.mass * float(np.exp(lm)), half=(P.half[0] * float(dl), P.half[1], P.half[2]))


def swiat(u, seed):
    tx, ty, mu, lm, dl, dr = fizyka(u)
    return ustaw(D.Nagrywany(klocek(mu, lm, dl), seed=seed, lata=False), tx, ty, dr)


def baza(j):
    I.swiat = swiat  # skutki() i zestaw() z poprzedniego skryptu na nowym świecie
    u0, rng = np.random.default_rng([j, 219]).uniform(-0.4, 0.4, NP), None
    w, rng, P = swiat(np.zeros(NP), 1), np.random.default_rng([j, 220]), []
    while len(P) < N:
        st = w.losowy_stan()
        c = E9.kandydaci(w, st, rng, 64)
        if c is not None:
            P.append((st, c[0][0], c[1][0], c[2][0]))
    JR, JL = np.zeros((3, N, 3, NP)), np.zeros((3, N, 30, NP))
    for a in range(NP):
        e = KROK * np.eye(NP)[a]
        for q in range(3):
            (r1, l1), (r0, l0) = I.skutki(u0 + e, P, True, 100 + 6 * a + 2 * q), I.skutki(u0 - e, P, True, 101 + 6 * a + 2 * q)
            JR[q, ..., a], JL[q, ..., a] = (r1 - r0) / (2 * KROK), (l1 - l0) / (2 * KROK)
    Q = [I.skutki(u0, P, True, 10 + p) for p in range(N_POWT)]
    res = [np.stack([q[i] for q in Q]) - np.stack([q[i] for q in Q]).mean(0) for i in (0, 1)]
    return dict(u0=u0, JR=JR, JL=JL, rR=res[0].reshape(-1, 3), rL=res[1].reshape(-1, 30), X=np.array([E9.cechy(*p, 2) for p in P]))


def psd(F):
    l, V = np.linalg.eigh((F + np.swapaxes(F, -1, -2)) / 2)
    return (V * np.maximum(l, 0)[..., None, :]) @ np.swapaxes(V, -1, -2)


def info(Ja, Jb, Ci):
    """Informacja każdego pchnięcia osobno [n, p, p]; iloczyn krzyżowy dwóch zestawów szumu."""
    return np.einsum("nia,ij,njb->nab", Ja, Ci, Jb)


def opis(F, k=1):
    V = np.linalg.inv(np.eye(NP) / PRIOR + k * F)
    s = np.sqrt(np.diag(V))
    return dict(usuniete=(1 - s / np.sqrt(PRIOR)).tolist(), wymiary=float(NP - np.trace(V) / PRIOR), korelacja=(V / np.outer(s, s)).tolist())


def zachlannie(Fi, k, w=None):
    """k pchnięć dobieranych zachłannie: najmniejsza łączna niepewność (w = None) albo niepewność jednej właściwości. Bez powtórzeń."""
    A, wyb = np.eye(NP) / PRIOR, []
    for _ in range(k):
        V = np.linalg.inv(A + psd(Fi))
        c = np.trace(V, axis1=1, axis2=2) if w is None else V[:, w, w]
        c[wyb] = np.inf
        wyb.append(int(np.argmin(c))); A = A + psd(Fi)[wyb[-1]]
    return wyb


if __name__ == "__main__":
    P = int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 5
    with Pool(P) as p:
        B = p.map(baza, range(N_BAZ), chunksize=1)
    f = N_POWT / (N_POWT - 1)
    CR, CL = I.kow(np.concatenate([b["rR"] for b in B]), f), I.kow(np.concatenate([b["rL"] for b in B]), f)
    np.savez_compressed("logs/E21/etap1.npz", JR=np.stack([b["JR"] for b in B]), JL=np.stack([b["JL"] for b in B]), X=np.stack([b["X"] for b in B]), CR=CR, CL=CL, u0=np.stack([b["u0"] for b in B]))
    print("zapisano etap1.npz", flush=True)
