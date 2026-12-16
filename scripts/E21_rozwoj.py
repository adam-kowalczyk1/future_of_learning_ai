"""E21, diagnostyka EKSPLORACYJNA rozwoju reprezentacji (PREREG, Dopisek 5 do Iteracji 122). Nie zmienia werdyktów.
  python scripts/E21_rozwoj.py powtorka -P 5   → te same życia CREATE (1000 i 4000), w każdej nauce pomiar: czy czekający kandydat JUŻ przewiduje lepiej w niewidzianych światach
  python scripts/E21_rozwoj.py warianty -P 5   → to samo życie przy łagodniejszym progu dowodu (α = 0,5 i 1)
  python scripts/E21_rozwoj.py blizniaki -P 5  → czy posiadanie pierwszej zmiennej przyspiesza odkrycie następnej
  python scripts/E21_rozwoj.py przestrzen -P 5 → co oznacza cała przestrzeń ukryta (60 nowych światów na model)"""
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
import E21 as G  # noqa: E402
from E21 import *  # noqa: E402,F401,F403

KAT, WY = G.OUT / "bieg", G.OUT / "bieg" / "rozwoj"
KI = slice(3, 6)


def zapisz(f, d):
    f.parent.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(d, default=lambda v: v.item())); os.replace(str(f) + ".tmp", f)
    return f.name


def pelna(s):
    return next(k for k in G.SCEN if k.split()[0] == s)


def zyj_create(X, Y, T_, n, krok, t0=G.T0, przy_nauce=None, stop=None):
    """Pętla życia CREATE z E21.zyj, bez pozostałych uczniów."""
    E, skala0, cz = np.full(n, np.nan), None, 0.0
    for t in range(t0, n + 1, krok):
        P_ = G.Przeszlosc(X[:t], Y[:t])
        c = time.process_time(); T_.ucz(P_); cz += time.process_time() - c
        if przy_nauce:
            przy_nauce(t, T_)
        if t >= n:
            break
        z = min(t + krok, n)
        skala = float(np.nanmean(E[t0:t])) if t > t0 else float(G.blad(P_.e0).mean())
        c = time.process_time(); E[t:z] = T_.przezyj(t, X[t:z], Y[t:z], skala)[0]; cz += time.process_time() - c
        if stop and stop(T_):
            break
    return E, cz


def blad_testu(test, modele):
    """Średni błąd w niewidzianych światach po 5, 10 i 20 pchnięciach (miara główna E21)."""
    o = G.ocena(test, modele, {}, [], K0=next(iter(modele.values())))
    return {k: float(np.mean(v[KI])) for k, v in o.items()}


def powtorka(a):
    s, seed, n = a
    f = WY / f"powt_{s}_{n}_s{seed}.json"
    if f.exists():
        return f.name
    sc, W = pelna(s), []
    X, Y, *_ = G.zycie(sc, seed, n)
    test = G.testy(G.ZEST_SC[sc], seed)

    def przy(t, T_):
        M = {"model": T_.mod, **{f"kandydat {i + 1}": k[0] for i, k in enumerate(T_.kand)}}
        W.append(dict(t=t, K=T_.K, proby=T_.proby, zysk=[k[1].m for k in T_.kand], kapital=[k[1].l for k in T_.kand], blad=blad_testu(test, M)))
    T_ = G.Tworca()
    _, cz = zyj_create(X, Y, T_, n, G.KROK_T if n <= 1000 else 4 * G.KROK_T, przy_nauce=przy)
    st = json.loads((KAT / f"{s}_{n}_s{seed}.json").read_text())
    return zapisz(f, dict(seed=seed, scenariusz=s, n=n, zdarzenia=T_.zdarz, zgodne=T_.zdarz == st["zdarzenia"], K=T_.K, czas_create_s=cz, przebieg=W, koniec=blad_testu(test, {"model": T_.mod})["model"]))


def warianty(a):
    s, seed, alfa = a
    f = WY / f"war_{s}_a{alfa}_s{seed}.json"
    if f.exists():
        return f.name
    G.ALFA = alfa
    sc, W = pelna(s), {}
    X, Y, *_ = G.zycie(sc, seed, 1000)
    test, T_ = G.testy(G.ZEST_SC[sc], seed), G.Tworca()

    def przy(t, T_):
        if t in (200, 500, 1000):
            W[str(t)] = blad_testu(test, {"model": T_.mod})["model"]
    zyj_create(X, Y, T_, 1000, G.KROK_T, przy_nauce=przy)
    G.ALFA = 0.1
    o = json.loads((KAT / f"{s}_1000_s{seed}.json").read_text())["ocena"]
    return zapisz(f, dict(seed=seed, scenariusz=s, alfa=alfa, zdarzenia=T_.zdarz, K=T_.K, blad=W, K0={t: float(np.mean(o[t]["K0"][KI])) for t in W}, CREATE={t: float(np.mean(o[t]["CREATE"][KI])) for t in W}))


# ---------------------------------------------------------------- bliźniacze życia
ROZGRZEWKA, N_BL = 600, 1800


def blizniaki(a):
    """Druga właściwość B zaczyna się zmieniać po 600 pchnięciach, u obu robotów tak samo (te same odcinki, wartości B i losowania pchnięć).
    „ma zmienną”: wcześniej zmieniała się właściwość A i robot ma już jedną oś nauczoną na tych 600 pchnięciach; A zmienia się dalej.
    „nie ma”: A jest stała, robot nie ma żadnej osi. Próg dowodu jest ten sam (jak dla pierwszej osi)."""
    A, B, seed = a
    f = WY / f"bliz_{A}{B}_s{seed}.json"
    if f.exists():
        return f.name
    odc, r, t = [], np.random.default_rng([seed, 232, A, B]), 0
    while t < N_BL:
        kon = ROZGRZEWKA if t < ROZGRZEWKA else N_BL
        L = min(int(r.integers(25, 56)), kon - t)
        odc.append((t, L, r.uniform(-1, 1), r.uniform(-1, 1) if t >= ROZGRZEWKA else 0.0)); t += L
    w, prog = {}, G.prog
    G.prog = lambda j: prog(1)
    for nm, ma in (("ma zmienną", True), ("nie ma", False)):
        X, Y, U = [], [], []
        for i, (t, L, va, vb) in enumerate(odc):
            u = np.zeros(6); u[A], u[B] = va if ma else 0.0, vb
            x, y = G.pchniecia(u, np.random.default_rng([seed, 233, A, B, i]), L, 960_000_000 + 1000 * seed + i)
            X.append(x); Y.append(y); U.append(np.tile(u, (L, 1)))
        X, Y, U = map(np.concatenate, (X, Y, U))
        T_ = G.Tworca()
        T_.mod = G.Osie(int(ma)); T_.mod.ucz(G.Przeszlosc(X[:ROZGRZEWKA], Y[:ROZGRZEWKA]))
        kor = lambda c, v: float(abs(np.corrcoef(c, v)[0, 1])) if np.ptp(c) and np.ptp(v) else 0.0
        o = dict(pierwsza_A=kor(T_.mod.C[:, 0], U[:ROZGRZEWKA, A]) if ma else None)
        zyj_create(X, Y, T_, N_BL, G.KROK_T, t0=ROZGRZEWKA, stop=lambda T__: bool(T__.zdarz))
        o["czas"] = T_.zdarz[0] - ROZGRZEWKA if T_.zdarz else None
        if T_.zdarz:
            c = T_.mod.C[ROZGRZEWKA:, int(ma)] if T_.mod.C.shape[1] > int(ma) else np.zeros(1)
            k = ROZGRZEWKA + len(c)
            o.update(nowa_B=kor(c, U[ROZGRZEWKA:k, B]), nowa_A=kor(c, U[ROZGRZEWKA:k, A]))
        w[nm] = o
    G.prog = prog
    return zapisz(f, dict(seed=seed, A=A, B=B, **w))


# ---------------------------------------------------------------- cała przestrzeń ukryta
def przestrzen(a):
    s, seed, n = a
    f = WY / f"prz_{s}_{n}_s{seed}.json"
    if f.exists():
        return f.name
    sc = pelna(s)
    d, zm, g = pickle.load(open(KAT / "modele" / f"{s}_{n}_s{seed}.pkl", "rb"))["M"], sorted(set(G.SCEN[sc][0])), WY / "dane" / f"{s}_s{seed}.npz"
    if not g.exists():
        rng, U, X, Y = np.random.default_rng([seed, 231, int(s[1])]), [], [], []
        for j in range(60):
            u = np.zeros(6); u[zm] = rng.uniform(-1, 1, len(zm))
            x, y = G.pchniecia(u, rng, 20, 940_000_000 + 1000 * seed + j)
            U.append(u[zm]); X.append(x); Y.append(y)
        G.T.zapisz_npz(g, U=np.array(U), X=np.array(X), Y=np.array(Y))
    D = np.load(g)
    XT = G.testy(G.ZEST_SC[sc], seed)["X"].reshape(-1, 8)
    gH = d["H"].wplywy(XT).reshape(-1, len(zm))
    o = {}
    for nm in ("CREATE", "K2", "K3", "K4", "H"):
        m = d[nm]
        if not m.K:
            continue
        c = np.array([m.c(m.wplywy(x) / m.P.sk[:, None], m.reszta(x, y))[-1] for x, y in zip(D["X"], D["Y"])])
        gm = m.wplywy(XT).reshape(-1, m.K)
        r = gH - gm @ np.linalg.lstsq(gm, gH, rcond=None)[0]
        o[nm] = dict(c=c.round(4).tolist(), pokryty_wplyw=(1 - (r ** 2).sum(0) / (gH ** 2).sum(0)).tolist())
    return zapisz(f, dict(seed=seed, scenariusz=s, n=n, zm=zm, U=D["U"].round(4).tolist(), modele=o))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["powtorka", "warianty", "blizniaki", "przestrzen"]); ap.add_argument("-P", type=int, default=5); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    Z24, Z12 = range(480, 504), range(480, 492)
    L = dict(powtorka=[(s, q, 1000) for q in Z24 for s in ("S2", "S3", "S4")] + [(s, q, 4000) for q in Z12 for s in ("S3", "S4")],
             warianty=[(s, q, al) for q in Z24 for s in ("S1", "S3", "S4", "S5a") for al in (0.5, 1.0)],
             blizniaki=[(A, B, q) for q in Z24 for A, B in ((G.TX, G.DR), (G.DR, G.TX))],
             przestrzen=[(s, q, n) for n, z in ((1000, Z24), (4000, Z12)) for q in z for s in ("S3", "S4")])[a.co]
    if a.test:
        L = L[:1]
    t0 = time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(globals()[a.co], L), 1):
            print(f"{time.strftime('%H:%M:%S')} E21 {a.co} {i}/{len(L)} {f}, {time.time() - t0:.0f} s", flush=True)
