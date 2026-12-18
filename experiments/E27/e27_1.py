"""E27.0–E27.1: dzieciństwo N interakcji → modele M0–M5 (+ model napędów) → zamrożony egzamin. Jedno (ziarno, N) = jeden plik logs/E27/e27_1/s{seed}_n{N}.json.
  python e27_1.py ZIARNA N1,N2,.. [-P 5]"""
import json
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
K = Path(__file__).resolve().parents[2] / "logs/E27"


class Naped:
    """Model napędów odkrywany z danych: odczyt enkoderów po poleceniu = grzbietowa regresja na [1, c, c², c³, poprzedni odczyt]. Wszystkie kanały naraz (uczeń nie wie, który kanał który enkoder)."""

    def _x(s, C, Ep):
        return np.c_[np.ones(len(C)), C, C**2, C**3, Ep]

    def fit(s, C, Ep, E, lam=1e-4):
        X = s._x(C, Ep); s.B = np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ E); return s

    def pred(s, C, Ep):
        return s._x(C, Ep) @ s.B


def miary(P, Y):
    e = 1e3 * np.linalg.norm(P - Y, axis=-1); return dict(srednia=float(e.mean()), mediana=float(np.median(e)), p95=float(np.percentile(e, 95)), sukces_10mm=float((e < 10).mean()))


def jedno(a):
    seed, N, modele = a; f = K / "e27_1" / f"s{seed}_n{N}.json"
    if f.exists():
        return None
    import modele as M
    from cialo import Cialo
    from egzamin import dziecinstwo
    T = pickle.load(open(K / f"egzamin_s{seed}.pkl", "rb")); c = Cialo(seed); D = dziecinstwo(c, N, seed); ok = ~D["O"]; E, Y = D["E"][ok], D["Y"][ok]; nap = Naped().fit(D["C"][ok], D["Ep"][ok], E)
    kol = [int(np.flatnonzero(c.perm == j)[0]) for j in range(6)]; o = dict(seed=seed, N=N, odmowy=int(D["O"].sum()), modele={}, naped={}); Etr = (E - E.mean(0)) / (E.std(0) + 1e-6)
    for t in ("T0", "T1", "T2", "T3"):
        o["naped"][t] = float(np.abs(nap.pred(T[t]["C"], T[t]["E0"]) - T[t]["E"]).mean())
    B0 = {t: np.array([c.prawda(q)[3] for q in T[t]["Q"]]) for t in ("T0", "T1", "T2", "T3")}; o["modele"]["B0"] = {t: miary(B0[t], T[t]["Y"]) for t in B0}
    ods = {t: dict(konfiguracja=np.linalg.norm(((T[t]["E"] - E.mean(0)) / (E.std(0) + 1e-6))[:, None] - Etr[None], axis=-1).min(1), czubek=1e3 * np.linalg.norm(T[t]["Y"][:, None] - Y[None], axis=-1).min(1)) for t in ("T0", "T1", "T2", "T3")}
    o["odleglosc"] = {t: {k: np.round(v, 3).tolist() for k, v in q.items()} for t, q in ods.items()}
    for nm in modele:
        t0 = time.time(); m = (M.M4(kol, seed=seed) if nm == "M4" else M.MODELE[nm](seed=seed) if nm in ("M1", "M3", "M5") else M.MODELE[nm]()).fit(E, Y); tf = time.time() - t0; w = {}
        for t in ("T0", "T1", "T2", "T3"):
            p, u = m.pred(T[t]["E"]); e = 1e3 * np.linalg.norm(p - T[t]["Y"], axis=1); pa, _ = m.pred(nap.pred(T[t]["C"], T[t]["E0"])); w[t] = dict(miary(p, T[t]["Y"]), akcja=miary(pa, T[t]["Y"]), bledy=np.round(e, 2).tolist(), niepewnosc=np.round(u, 5).tolist())
        e4 = T["T4"]["E0"].copy()
        for k in range(5):
            e4 = nap.pred(T["T4"]["CS"][:, k], e4)
        w["T4"] = miary(m.pred(e4)[0], T["T4"]["Y"])
        if len(T["T5"]["Ea"]):
            pa, pb = m.pred(T["T5"]["Ea"])[0], m.pred(T["T5"]["Eb"])[0]; w["T5"] = dict(miary(np.r_[pa, pb], np.r_[T["T5"]["Ya"], T["T5"]["Yb"]]), roznica_przewidywan_mm=float(1e3 * np.linalg.norm(pa - pb, axis=1).mean()), n=len(pa))
        w["czas_s"] = tf; w["kolejnosc"] = [int(x) for x in m.kol] if hasattr(m, "kol") and m.kol is not None else None; w["kolejnosc_prawdziwa"] = kol
        if hasattr(m, "hipotezy"):
            w["hipotezy"] = [([int(x) for x in h], float(v)) for h, v in m.hipotezy]
        o["modele"][nm] = w
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(o, ensure_ascii=False)); tmp.rename(f); return f"s{seed} n{N} " + " ".join(f"{k}:{v['T0']['srednia']:.1f}/{v['T3']['srednia']:.1f}" for k, v in o["modele"].items())


if __name__ == "__main__":
    import argparse
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    p = argparse.ArgumentParser(); p.add_argument("ziarna"); p.add_argument("N"); p.add_argument("-P", type=int, default=5); p.add_argument("--modele", default="M0,M1,M2,M3,M4,M5"); a = p.parse_args(); z0, z1 = map(int, a.ziarna.split("-"))
    L = [(s, n, a.modele.split(",")) for n in map(int, a.N.split(",")) for s in range(z0, z1 + 1)]; t0 = time.time()
    with Pool(a.P) as pool:
        for i, r in enumerate(pool.imap_unordered(jedno, sorted(L, key=lambda q: -q[1])), 1):
            if r:
                print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {r} ({time.time() - t0:.0f} s)", flush=True)
    print("GOTOWE", flush=True)
