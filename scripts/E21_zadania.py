"""E21, etap 5 (PREREG Iteracja 122): czy samodzielnie utworzone osie pomagają w nowych czynnościach? Modele z biegu E21 (życie S3 i S4, 1000 pchnięć), wagi zamrożone; planista, zadania i sędzia z E19/E20.
Nowe kombinacje właściwości; 5 losowych pchnięć diagnostycznych, dalej rozpoznawanie z pchnięć w zadaniu.
  python scripts/E21_zadania.py [--ziarna 480-503] [--kat logs/E21/bieg] [-P 5]"""
import argparse
import json
import os
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E20 as Z  # noqa: E402
import E21 as G  # noqa: E402
from E21 import *  # noqa: E402,F401,F403  (klasy potrzebne do odczytu modeli)

P, T, O, SK = G.P, G.T, G.O, G.SK
N_ZYCIA = int(os.environ.get("E21_N", 1000))  # 4000: dodatek eksploracyjny (Dopisek 5), wyniki w zadania_4000
N_SW, N_KONF, K_DIAG, RAM = 6, 2, 5, ("K0", "K1", "K2", "K4", "CREATE", "F regresja", "H")
if N_ZYCIA != 1000:
    RAM = ("K0", "K2", "K3", "K4", "CREATE", "H")


class Robot:
    """Model z osiami jako uczeń planisty: zmienia się tylko c."""

    def __init__(s, a, u=None):
        s.a, s.u = a, u
        s.reset()

    def reset(s):
        s.hx, s.hy = [], []
        s.ustaw(np.zeros(s.a.K) if s.u is None else s.u)

    def ustaw(s, c):
        s.w = s.a.al * (1 + G.RHO * (s.a.C @ c))[:, None] if s.a.K else s.a.al  # część wspólna i osie w jednym zestawie wag

    def obserwuj(s, F, y):
        if s.a.K and s.u is None:
            s.hx.append(F); s.hy.append(y / SK)
            x = np.array(s.hx[-O.LMAX:])
            s.ustaw(s.a.c(s.a.wplywy(x) / s.a.P.sk[:, None], s.a.reszta(x, np.array(s.hy[-O.LMAX:])))[-1])

    def __call__(s, st, phi, sk, d):
        x = np.atleast_2d(G.E9.cechy(st, phi, sk, d, 2))
        return (G.jadro(x, s.a.P.X, s.a.P.l) @ s.w + s.a.P.m) * SK


class RobotF(Robot):
    """Klasyka: model bez osi i regresja reszt z zapominaniem."""

    def __init__(s, a, f):
        s.f, s.B = f, np.zeros((9, 3))
        super().__init__(a)

    def reset(s):
        s.hx, s.hy, s.w, s.B = [], [], s.a.al, np.zeros((9, 3))

    def obserwuj(s, F, y):
        s.hx.append(F); s.hy.append(y / SK)
        x = np.array(s.hx)
        s.B = s.f.przebieg(G.fi(x), s.a.reszta(x, np.array(s.hy)), np.eye(9))[-1] * s.a.P.sk

    def __call__(s, st, phi, sk, d):
        return super().__call__(st, phi, sk, d) + G.fi(np.atleast_2d(G.E9.cechy(st, phi, sk, d, 2))) @ s.B * SK


def jednostka(a):
    sc, seed, kat, tory = a
    f = Path(kat) / ("zadania" if N_ZYCIA == 1000 else f"zadania_{N_ZYCIA}") / f"{sc[:2]}_s{seed}.json"
    if f.exists():
        return f.name
    t0, d = time.time(), pickle.load(open(Path(kat) / "modele" / f"{sc[:2]}_{N_ZYCIA}_s{seed}.pkl", "rb"))
    M, zm, R, W = d["M"], sorted(set(G.SCEN[sc][0])), [], {}
    rng = np.random.default_rng([seed, 225, int(sc[1])])
    for j in range(N_SW):
        u = np.zeros(6); u[zm] = rng.uniform(-1, 1, len(zm))
        for arm in RAM:
            w, kl = G.swiat(u, 970_000_000 + 1000 * seed + 10 * int(sc[1]) + j)
            rob = RobotF(M["K0"], d["PR"]["F regresja"]) if arm == "F regresja" else Robot(M[arm], u[zm] if arm == "H" else None)
            for iz, zad in enumerate(P.ZADANIA):
                for q in range(N_KONF):
                    s_ = [seed, 226, int(sc[1]), j, iz, q]
                    cel, tor = Z.zadanie(zad, np.random.default_rng(s_), kl.half), [] if tory and q == 0 else None
                    rob.reset()
                    w.rng = np.random.default_rng([*s_, 1])
                    k = 0 if arm in ("K0", "H") else K_DIAG
                    for x, y in zip(*T.sesja(w, kl, np.random.default_rng([*s_, 2]), k)[:2]) if k else ():
                        rob.obserwuj(x, y)
                    w.rng = np.random.default_rng([*s_, 3])
                    wy = P.proba(arm, rob, w, cel, np.random.default_rng([*s_, 4]), 4, None, tor)
                    R.append(dict(arm=arm, swiat=j, zadanie=zad, konf=q, diag=k, **wy))
                    if tor is not None:
                        W[f"{arm}|{zad}|{j}"] = dict(ruchy=tor, wynik=wy, half=list(map(float, kl.half[:2])), u=u.tolist(), cel=dict(start=cel.start.tolist(), poz=cel.poz.tolist(), tol_mm=cel.tol_mm, kat=cel.kat, zakazane=[list(v) for v in cel.zakazane], promien=cel.promien))
    f.parent.mkdir(parents=True, exist_ok=True)
    if tory:
        (f.parent / f"tory_{f.name}").write_text(json.dumps(W))
    Path(str(f) + ".tmp").write_text(json.dumps(dict(seed=seed, scenariusz=sc, K=M["CREATE"].K, wyniki=R, czas_s=time.time() - t0))); os.replace(str(f) + ".tmp", f)
    return f.name


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ziarna", default="480-503"); ap.add_argument("--kat", default=str(G.OUT / "bieg")); ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args()
    z0, z1 = map(int, a.ziarna.split("-"))
    L, t0 = [(sc, s, a.kat, s == z0) for s in range(z0, z1 + 1) for sc in G.SCEN if sc[:2] in ("S3", "S4")], time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, L), 1):
            print(f"{time.strftime('%H:%M:%S')} E21 zadania {i}/{len(L)} {f}, {time.time() - t0:.0f} s", flush=True)
