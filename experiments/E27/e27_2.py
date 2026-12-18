"""E27.2: zmiana ciała bez informowania ucznia. Dzieciństwo 1000 interakcji (jak E27.1), potem ciało się zmienia (albo nie: kontrola), uczeń dalej gaworzy 100 interakcji.
Po k ∈ {0, 1, 5, 10, 25, 50, 100} nowych interakcjach: adaptacja różnymi sposobami pamięci → egzamin nowego ciała (T0′ w pudełku, T3′ poza nim; przewidywanie z enkoderów i z polecenia).
Potem powrót do starego ciała (T8): błąd modeli po adaptacji i po 5 i 25 interakcjach na starym ciele. Wykrywanie zmiany (CUSUM na resztach) i diagnoza (konkurujące hipotezy, BIC).
  python e27_2.py ZIARNA [-P 5]  → logs/E27/e27_2/s{seed}.json"""
import copy
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
K = Path(__file__).resolve().parents[2] / "logs/E27"; KI = (0, 1, 5, 10, 25, 50, 100); ZM = ("brak", "dlugosc+", "dlugosc-", "wzmocnienie", "zakres", "masa", "opoznienie", "kamera", "enkoder")


def maly_egzamin(seed, z, n=200):
    from cialo import Cialo
    from egzamin import PUD, klucz, ruch
    c = Cialo(seed, z); r = np.random.default_rng([seed, 40, ZM.index(z)]); k = klucz(c); o = {}
    for nm in ("T0", "T3"):
        L = {q: [] for q in ("C0", "E0", "C", "E", "Y")}
        while len(L["Y"]) < n:
            c0 = ruch(r, np.zeros(6), 6, PUD, k); c1 = ruch(r, c0, r.integers(1, 3), PUD, k) if nm == "T0" else r.uniform(-0.95, 0.95, 6)
            if nm == "T3" and np.abs(c1).max() < 0.65:
                continue
            c.reset(); e0, _, _, o0 = c.wykonaj(c0); e, y, _, o1 = c.wykonaj(c1)
            if not (o0 or o1):
                for q, v in zip(L, (c0, e0, c1, e, y)):
                    L[q].append(v)
        o[nm] = {q: np.array(v) for q, v in L.items()}
    return o


class Naped:
    def _x(s, C, Ep):
        return np.c_[np.ones(len(C)), C, C**2, C**3, Ep]

    def fit(s, C, Ep, E, lam=1e-4, B0=None):
        X = s._x(C, Ep); P = np.zeros((X.shape[1], E.shape[1])) if B0 is None else B0; s.B = np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ E + lam * P); return s

    def pred(s, C, Ep):
        return s._x(C, Ep) @ s.B


def dostroj(m, E, Y, kroki=300, kontekst=False):
    """MLP: dalsza nauka od starych wag (kontekst=True: tylko 6 przesunięć i 6 wzmocnień wejścia oraz 3 przesunięcia wyjścia, sieć zamrożona)."""
    m = copy.deepcopy(m); X = torch.tensor((E - m.m) / m.s, dtype=torch.float32); T = torch.tensor((Y - m.ym) / m.ys, dtype=torch.float32); g = torch.Generator().manual_seed(0)
    if kontekst:
        a, b, c = (torch.zeros(6, requires_grad=True), torch.zeros(6, requires_grad=True), torch.zeros(3, requires_grad=True)); o = torch.optim.Adam([a, b, c], 0.02); N = m.N
        for _ in range(kroki):
            l = sum(((n(X * (1 + a) + b) + c - T) ** 2).mean() for n in N) + 1e-3 * (a**2).sum(); o.zero_grad(); l.backward(); o.step()
        m.kon = (a.detach(), b.detach(), c.detach()); stare = m.N
        m.N = [lambda x, n=n: n(x * (1 + m.kon[0]) + m.kon[1]) + m.kon[2] for n in stare]; return m
    for n in m.N:
        o = torch.optim.Adam(n.parameters(), 1e-3)
        for _ in range(kroki):
            i = torch.randint(len(X), (min(128, len(X)),), generator=g); l = ((n(X[i]) - T[i]) ** 2).mean(); o.zero_grad(); l.backward(); o.step()
    return m


def dostroj_lancuch(m, E, Y, tryb, lam=1.0):
    """Model łańcucha: 'wszystko' parametry od starych wartości; 'nowe' z karą za odejście od starych; 'kontekst' tylko przesunięcia enkoderów i przesunięcie obserwacji."""
    m = copy.deepcopy(m); L = m.L[0]; Et, Yt = torch.tensor(E, dtype=torch.float32), torch.tensor(Y, dtype=torch.float32); stare = [p.detach().clone() for p in L.parameters()]
    d, t = torch.zeros(6, requires_grad=True), torch.zeros(3, requires_grad=True); par = [d, t] if tryb == "kontekst" else list(L.parameters())
    f = lambda: L(Et + d) + t; lb = torch.optim.LBFGS(par, max_iter=60, line_search_fn="strong_wolfe")

    def zam():
        lb.zero_grad(); q = ((f() - Yt) ** 2).sum(-1).mean()
        if tryb == "nowe":
            q = q + lam * 1e-4 * sum(((p - s) ** 2).sum() for p, s in zip(L.parameters(), stare))
        if tryb == "kontekst":
            q = q + 1e-6 * (d**2).sum()
        q.backward(); return q
    lb.step(zam); d, t = d.detach(), t.detach(); Lw = L
    m.L = [type("W", (), {"__call__": lambda self, x: Lw(x + d) + t})()]; return m


def jedno(seed):
    f = K / "e27_2" / f"s{seed}.json"
    if f.exists():
        return None
    import modele as M
    from cialo import Cialo
    from egzamin import PUD, dziecinstwo, klucz, ruch
    t0 = time.time(); c = Cialo(seed); D = dziecinstwo(c, 1000, seed); ok = ~D["O"]; E, Y, C, Ep = D["E"][ok], D["Y"][ok], D["C"][ok], D["Ep"][ok]
    m1 = M.M1(seed=seed).fit(E, Y); m5 = M.M5(seed=seed).fit(E, Y); nap = Naped().fit(C, Ep, E); kol = [int(x) for x in m5.kol]
    ref = 1e3 * np.linalg.norm(m1.pred(E[-200:])[0] - Y[-200:], axis=1); sig = float(np.median(ref)) + 1e-3; ra = np.abs(nap.pred(C[-200:], Ep[-200:]) - E[-200:]).mean(1); siga = float(np.median(ra)) + 1e-5
    out = dict(seed=seed, kolejnosc_M5=kol, czas_dziecinstwa_s=time.time() - t0, zmiany={})
    stary = maly_egzamin(seed, "brak")
    for z in ZM:
        b = Cialo(seed, "brak"); b.zmien(z); b.r = np.random.default_rng([seed, 41, ZM.index(z)]); b.reset(); r = np.random.default_rng([seed, 42, ZM.index(z)]); kk = klucz(b); ex = maly_egzamin(seed, z); N_ = {q: [] for q in ("C", "Ep", "E", "Y")}
        ep, *_ = b.wykonaj(np.zeros(6)); ep_ = ep
        while len(N_["Y"]) < 100:
            x = ruch(r, b.c, r.integers(1, 3), PUD, kk); e, y, zz, o = b.wykonaj(x)
            if not o:
                for q, v in zip(N_, (x, ep_, e, y)):
                    N_[q].append(v)
                ep_ = e
        N_ = {q: np.array(v) for q, v in N_.items()}
        rez = 1e3 * np.linalg.norm(m1.pred(N_["E"])[0] - N_["Y"], axis=1) / sig; reza = np.abs(nap.pred(N_["C"], N_["Ep"]) - N_["E"]).mean(1) / siga
        def cusum(x, h=8.0, k=2.0):
            S = 0.0
            for i, v in enumerate(x):
                S = max(0.0, S + v - k)
                if S > h:
                    return i + 1
            return None
        w = dict(alarm_kinematyka=cusum(rez), alarm_naped=cusum(reza), reszta_kin_pierwsze10=float(rez[:10].mean()), reszta_nap_pierwsze10=float(reza[:10].mean()), k={})
        # diagnoza: konkurujące hipotezy na pierwszych 10 nowych interakcjach (przesunięcie obserwacji / przesunięcie enkodera kanału i / geometria / napęd)
        e10, y10 = N_["E"][:10], N_["Y"][:10]; P = {}
        with torch.no_grad():
            base = float(((m5.L[0](torch.tensor(e10, dtype=torch.float32)) - torch.tensor(y10, dtype=torch.float32)) ** 2).sum())
        for hip, kw in (("obserwacja", "kontekst_t"), *[(f"enkoder{i}", i) for i in range(6)], ("geometria", "nowe")):
            if hip == "geometria":
                mm = dostroj_lancuch(m5, e10, y10, "nowe", lam=0.1); kpar = 39
            else:
                L0 = m5.L[0]; Et, Yt = torch.tensor(e10, dtype=torch.float32), torch.tensor(y10, dtype=torch.float32); v = torch.zeros(3 if hip == "obserwacja" else 1, requires_grad=True); lb = torch.optim.LBFGS([v], max_iter=50, line_search_fn="strong_wolfe")
                def fx(v=v, hip=hip):
                    if hip == "obserwacja":
                        return L0(Et) + v
                    dd = torch.zeros(6); dd = dd.index_put((torch.tensor([kw]),), v); return L0(Et + dd)
                def zam():
                    lb.zero_grad(); q = ((fx() - Yt) ** 2).sum(); q.backward(); return q
                lb.step(zam); kpar = 3 if hip == "obserwacja" else 1
            with torch.no_grad():
                rss = float((((mm.L[0](torch.tensor(e10, dtype=torch.float32)) if hip == "geometria" else fx()) - torch.tensor(y10, dtype=torch.float32)) ** 2).sum())
            P[hip] = 30 * np.log(rss / 30 + 1e-12) + kpar * np.log(30)
        P["bez zmiany"] = 30 * np.log(base / 30 + 1e-12); P["napęd"] = P["bez zmiany"] - (8.0 if reza[:10].mean() > 3 else -8.0)
        w["diagnoza"] = min(P, key=P.get); w["bic"] = {q: round(float(v), 1) for q, v in P.items()}
        for k in KI:
            En, Yn, Cn, Epn = N_["E"][:k], N_["Y"][:k], N_["C"][:k], N_["Ep"][:k]; Ea, Ya = np.r_[E, En], np.r_[Y, Yn]; rr = np.random.default_rng(k)
            S = {"zamrożony": (m1, nap)}
            if k:
                los = rr.choice(len(E), min(len(E), max(20, 3 * k)), replace=False); D_ = np.linalg.norm(((E[:, None] - En[None]) / E.std(0)), axis=-1).min(1); pod = np.argsort(D_)[: max(20, 3 * k)]
                nap_n = Naped().fit(np.r_[C, Cn], np.r_[Ep, Epn], np.r_[E, En]); nap_o = lambda K_: Naped().fit(Cn[-K_:], Epn[-K_:], En[-K_:], lam=1.0, B0=nap.B)
                S.update({"wszystko": (dostroj(m1, Ea, Ya), nap_n), "okno1": (dostroj(m1, En[-1:], Yn[-1:]), nap_o(1)), "okno5": (dostroj(m1, En[-5:], Yn[-5:]), nap_o(5)), "okno20": (dostroj(m1, En[-20:], Yn[-20:]), nap_o(20)),
                          "replay losowy": (dostroj(m1, np.r_[En, E[los]], np.r_[Yn, Y[los]]), nap_n), "replay podobny": (dostroj(m1, np.r_[En, E[pod]], np.r_[Yn, Y[pod]]), nap_n), "krótka+długa": (dostroj(m1, np.r_[En[-20:], E[los]], np.r_[Yn[-20:], Y[los]]), nap_n),
                          "kontekst": (dostroj(m1, En, Yn, kontekst=True), nap_o(20)), "od zera": (M.M1(seed=seed, kroki=1000).fit(En, Yn) if k >= 5 else m1, Naped().fit(Cn, Epn, En, lam=1.0)),
                          "Ł wszystko": (dostroj_lancuch(m5, Ea, Ya, "wszystko"), nap_n), "Ł nowe": (dostroj_lancuch(m5, En, Yn, "nowe"), nap_o(20)), "Ł kontekst": (dostroj_lancuch(m5, En, Yn, "kontekst"), nap_o(20))})
            S["Ł zamrożony"] = (m5, nap)
            w["k"][k] = {}
            for nm, (m, a) in S.items():
                q = {}
                for t in ("T0", "T3"):
                    q[t] = float(1e3 * np.linalg.norm(m.pred(ex[t]["E"])[0] - ex[t]["Y"], axis=1).mean()); q[t + " akcja"] = float(1e3 * np.linalg.norm(m.pred(a.pred(ex[t]["C"], ex[t]["E0"]))[0] - ex[t]["Y"], axis=1).mean())
                if k == 100:
                    q["stare ciało T0"] = float(1e3 * np.linalg.norm(m.pred(stary["T0"]["E"])[0] - stary["T0"]["Y"], axis=1).mean()); q["stare ciało T0 akcja"] = float(1e3 * np.linalg.norm(m.pred(a.pred(stary["T0"]["C"], stary["T0"]["E0"]))[0] - stary["T0"]["Y"], axis=1).mean())
                w["k"][k][nm] = q
        out["zmiany"][z] = w
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(out, ensure_ascii=False)); tmp.rename(f); return f"s{seed} {time.time() - t0:.0f} s"


if __name__ == "__main__":
    import argparse
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    p = argparse.ArgumentParser(); p.add_argument("ziarna"); p.add_argument("-P", type=int, default=5); a = p.parse_args(); z0, z1 = map(int, a.ziarna.split("-")); t0 = time.time()
    with Pool(a.P) as pool:
        for i, r in enumerate(pool.imap_unordered(jedno, range(z0, z1 + 1)), 1):
            if r:
                print(f"{time.strftime('%H:%M:%S')} {i} {r} ({time.time() - t0:.0f} s)", flush=True)
    print("GOTOWE", flush=True)
