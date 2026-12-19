"""H1 i H2 (prerejestracja experiments/E28/E28_PREREGISTRATION.md, część H). Bez zmian w kodzie E27.
H1: S = regresja grzbietowa na ⊗ⱼ(1, cos eⱼ, sin eⱼ) — liczona jądrem k(e,e') = Πⱼ(1 + cos(eⱼ−e'ⱼ)), co jest dokładnie tym samym iloczynem skalarnym cech (729).
    S2: to samo z (1, cos, sin, cos2, sin2): k = Πⱼ(1 + cos Δ + cos 2Δ). λ z 5-krotnej walidacji krzyżowej na dzieciństwie.
H2: wielomian 2. stopnia (28 wyrazów) wokół średniej enkoderów → J, H → reguła nawiasu Liego → kolejność. G = M4 z tą kolejnością.
  python h12.py e27|so101 ZIARNA [--N 300,1000] [--bez-G]"""
import json
import sys
import time
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
PLAT = sys.argv[1]
sys.path.insert(0, str(R / "experiments/E27"))
if PLAT == "so101":
    sys.path.insert(0, str(R / "experiments/E28/so101"))
import modele as M  # noqa: E402
from cialo import Cialo  # noqa: E402
from egzamin import dziecinstwo  # noqa: E402

EGZ = R / ("logs/E27" if PLAT == "e27" else "logs/E28/so101")
E271 = EGZ / "e27_1"
OUT = R / "logs/NEURON/h12"
LAM = 10.0 ** np.arange(-8, 3)


def jadro(A, B, stopien):
    D = A[:, None, :] - B[None, :, :]
    k = 1 + np.cos(D) + (np.cos(2 * D) if stopien == 2 else 0)
    return np.prod(k, -1)


def ridge_cv(E, Y, stopien, r):
    K = jadro(E, E, stopien); idx = r.permutation(len(E)); f = np.array_split(idx, 5); wyn = []
    for lam in LAM:
        b = 0.0
        for v in f:
            t = np.setdiff1d(idx, v); a = np.linalg.solve(K[np.ix_(t, t)] + lam * np.eye(len(t)), Y[t] - Y[t].mean(0))
            b += ((K[np.ix_(v, t)] @ a + Y[t].mean(0) - Y[v]) ** 2).sum()
        wyn.append(b)
    lam = LAM[int(np.argmin(wyn))]; a = np.linalg.solve(K + lam * np.eye(len(E)), Y - Y.mean(0)); ym = Y.mean(0)
    return (lambda X: jadro(X, E, stopien) @ a + ym), float(lam)


def kwadrat(E, Y, stopien=2):
    """Wielomian 2. (albo 3., wariant wrażliwości) stopnia wokół średniej; pochodne w środku. → J [6,3], H [6,6,3]."""
    m = E.mean(0); X = E - m; n = X.shape[1]; iu = [(i, j) for i in range(n) for j in range(i, n)]
    F = np.c_[np.ones(len(X)), X, np.stack([X[:, i] * X[:, j] for i, j in iu], 1)]
    if stopien == 3:
        F = np.c_[F, np.stack([X[:, i] * X[:, j] * X[:, k] for i in range(n) for j in range(i, n) for k in range(j, n)], 1)]
    C = np.linalg.lstsq(F, Y, rcond=None)[0]; J = C[1:1 + n]; H = np.zeros((n, n, 3))
    for k, (i, j) in enumerate(iu):
        c = C[1 + n + k]
        if i == j:
            H[i, i] = 2 * c
        else:
            H[i, j] = H[j, i] = c
    return J, H


def kolejnosc_lie(J, H):
    n = len(J); nj = np.linalg.norm(J, axis=1); slabe = nj < 0.01 * nj.mean(); a = [i for i in range(n) if not slabe[i]]
    w = {i: np.cross(J[i], H[i, i]) / nj[i] ** 2 for i in a}; wygr = {i: 0.0 for i in a}; marg = {i: 0.0 for i in a}
    for x in range(len(a)):
        for y in range(x + 1, len(a)):
            i, j = a[x], a[y]; di = np.linalg.norm(H[i, j] - np.cross(w[i], J[j])); dj = np.linalg.norm(H[i, j] - np.cross(w[j], J[i]))
            p, q = (i, j) if di < dj else (j, i); wygr[p] += 1; marg[p] += abs(di - dj) / (di + dj + 1e-12); marg[q] -= abs(di - dj) / (di + dj + 1e-12)
    return sorted(a, key=lambda i: (-wygr[i], -marg[i])), [int(i) for i in np.flatnonzero(slabe)]


def blad(P, Y):
    return float(1e3 * np.linalg.norm(P - Y, axis=1).mean())


def jeden(s, Ns, z_G):
    import pickle
    T = pickle.load(open(EGZ / f"egzamin_s{s}.pkl", "rb")); c = Cialo(s); kol = [int(np.flatnonzero(c.perm == j)[0]) for j in range(6)]
    o = dict(platforma=PLAT, seed=s, kolejnosc_prawdziwa=kol, N={}); r = np.random.default_rng([s, 133])
    for N in Ns:
        D = dziecinstwo(c, N, s); ok = ~D["O"]; E, Y = D["E"][ok], D["Y"][ok]; w = {}
        J, H = kwadrat(E, Y); kl, sl = kolejnosc_lie(J, H)
        k5 = [x for x in kl if x != kol[5]]  # trafienie = kolejność 5 kanałów ruszających czubek (prerejestracja); chwytak osobno (H2b)
        w["H2"] = dict(kolejnosc=[int(x) for x in kl], slabe=sl, trafiona=k5 == kol[:5], chwytak_slaby=sl == [kol[5]])
        J3, H3 = kwadrat(E, Y, 3); kl3, sl3 = kolejnosc_lie(J3, H3); w["H2_st3"] = dict(kolejnosc=[int(x) for x in kl3], slabe=sl3, trafiona=[x for x in kl3 if x != kol[5]] == kol[:5], chwytak_slaby=sl3 == [kol[5]])
        Jt, Ht = kwadrat(E, r.permutation(Y)); klt, _ = kolejnosc_lie(Jt, Ht); w["H2_pomieszane"] = dict(kolejnosc=[int(x) for x in klt], trafiona=[x for x in klt if x != kol[5]] == kol[:5])
        if N == 1000 or len(Ns) == 1:
            for nm, st in (("S", 1), ("S2", 2)):
                t0 = time.time(); f, lam = ridge_cv(E, Y, st, r); w[nm] = dict(lam=lam, czas_s=time.time() - t0, **{t: blad(f(T[t]["E"]), T[t]["Y"]) for t in ("T0", "T1", "T2", "T3")})
            f, _ = ridge_cv(E, r.permutation(Y), 1, r); w["S_pomieszane"] = {t: blad(f(T[t]["E"]), T[t]["Y"]) for t in ("T0", "T3")}
            if z_G:
                t0 = time.time(); G = M.M4(kl + [i for i in range(6) if i not in kl], seed=s).fit(E, Y); w["G"] = dict(czas_s=time.time() - t0, **{t: blad(G.pred(T[t]["E"])[0], T[t]["Y"]) for t in ("T0", "T1", "T2", "T3")})
            f = E271 / f"s{s}_n{N}.json"
            if f.exists():
                q = json.load(open(f))["modele"]; w["E27"] = {m: dict(T0=q[m]["T0"]["srednia"], T3=q[m]["T3"]["srednia"], czas_s=q[m].get("czas_s"), kolejnosc=q[m].get("kolejnosc")) for m in ("M1", "M4", "M5") if m in q}
        o["N"][N] = w
    OUT.mkdir(parents=True, exist_ok=True); (OUT / f"{PLAT}_s{s}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
    return o


if __name__ == "__main__":
    import argparse
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    p = argparse.ArgumentParser(); p.add_argument("plat"); p.add_argument("ziarna"); p.add_argument("--N", default="300,1000"); p.add_argument("--bez-G", action="store_true"); a = p.parse_args()
    z0, z1 = map(int, a.ziarna.split("-"))
    for s in range(z0, z1 + 1):
        o = jeden(s, [int(x) for x in a.N.split(",")], not a.bez_G)
        print(json.dumps({N: {k: (v if not isinstance(v, dict) else {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()}) for k, v in w.items()} for N, w in o["N"].items()}, ensure_ascii=False), "prawda", o["kolejnosc_prawdziwa"], flush=True)
