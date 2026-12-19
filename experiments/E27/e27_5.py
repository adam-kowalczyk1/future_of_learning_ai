"""E27.5 + E27.6: od wiedzy do działania. Uczeń dostaje kolejno 8 celów (punkt dla czubka), na każdy 24 prawdziwe interakcje. Sukces: czubek < 10 mm od celu.
Model własny: zespół 5 MLP (enkodery → czubek, bez wiedzy o ciele) + model napędów (polecenie → enkodery). Planowanie wyłącznie we własnym modelu (2000 kandydatów + 3 rundy zawężania).
Reguły (A–G z E27.5, E27.6: D6, B6, C6, E6, F6):
 A los w całym zakresie;  Bc CMA-ES na prawdziwych próbach;  C plan zamrożonym modelem z dzieciństwa;  D plan + model douczany po każdej próbie;
 Fj lokalny Jacobian (Broyden) od najlepszej znanej próby;  G prawdziwa kinematyka (uprzywilejowane).
 E27.6: na zmianę eksperyment i próba. D6: eksperyment tam, gdzie model jest niepewny CO DO SKUTKU BLISKIEGO CELOWI (niezgoda × bliskość przewidywania do celu); B6: eksperyment o największej niezgodzie w ogóle;
 C6: eksperyment o największym postępie przewidywania; E6 = D6 bez douczania modelu; F6 = D6 z wynikami eksperymentów przemieszanymi.
Po wszystkich celach: błąd modelu na egzaminie T0/T3 (czy specjalizacja zabiera wiedzę) i ponowna próba pierwszych 4 celów jednym ruchem z planu (czy zachował kompetencję).
  python e27_5.py ZIARNA N0 [-P 5] → logs/E27/e27_5/n{N0}_s{seed}.json"""
import copy
import json
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
K = Path(__file__).resolve().parents[2] / "logs/E27"; REG = ("A", "Bc", "C", "D", "Fj", "G", "D6", "B6", "C6", "E6", "F6"); BUD, NCEL, SUK = 24, 8, 10.0


def pula_celow(seed, n_w, n_z, ziarno):
    """Cele osiągalne z osobnej puli (nie z egzaminu): n_w z pudełka dzieciństwa, n_z spoza niego; wybrane prawdziwą symulacją na osobnej kopii ciała (uprzywilejowane, tylko do zadania)."""
    from cialo import Cialo
    c = Cialo(seed); r = np.random.default_rng([seed, ziarno]); W, Z = [], []
    while len(W) < n_w or len(Z) < n_z:
        x = r.uniform(-0.95, 0.95, 6); w = np.abs(x).max() <= 0.5
        if (w and len(W) >= n_w) or (not w and (len(Z) >= n_z or np.abs(x).max() < 0.65)):
            continue
        c.reset(); e, y, z, o = c.wykonaj(x)
        if not o:
            (W if w else Z).append(y)
    return np.array(W + Z)


def cele(seed, c):
    """8 celów: 4 z obszaru dzieciństwa, 4 spoza (osiągalne). Osobna pula, nie egzamin."""
    T = pickle.load(open(K / f"egzamin_s{seed}.pkl", "rb")); return pula_celow(seed, 4, 4, 50), T


def jedno(a):
    seed, N0, reg = a; f = K / "e27_5" / f"n{N0}_{reg}_s{seed}.json"
    if f.exists():
        return None
    import modele as M
    from cialo import Cialo
    from e27_2 import Naped, dostroj
    from egzamin import dziecinstwo
    from uczniowie_cma import CMA
    t0 = time.time(); c = Cialo(seed); D = dziecinstwo(c, N0, seed); ok = ~D["O"]; E, Y, C, Ep = D["E"][ok], D["Y"][ok], D["C"][ok], D["Ep"][ok]; G, T = cele(seed, c); r = np.random.default_rng([seed, 51, REG.index(reg)])
    m = M.M1(seed=seed, kroki=1500).fit(E, Y); nap = Naped().fit(C, Ep, E); m0 = m; wyn = []; dane = dict(E=list(E), Y=list(Y), C=list(C), Ep=list(Ep)); ep = c.wykonaj(c.c)[0]

    def model_y(Cc, e0, mm=None):
        return (mm or m).pred(nap.pred(Cc, np.tile(e0, (len(Cc), 1))))

    def plan(g, e0, mm=None):
        V = r.uniform(-1, 1, (2000, 6))
        for _ in range(3):
            p, _ = model_y(V, e0, mm); s = np.linalg.norm(p - g, axis=1); el = V[np.argsort(s)[:40]]; V = np.clip(np.r_[el, el[r.integers(40, size=960)] + r.normal(0, 0.1, (960, 6))], -1, 1)
        p, _ = model_y(V, e0, mm); return V[int(np.argmin(np.linalg.norm(p - g, axis=1)))]

    def wykonaj(cc, eksp=False):
        nonlocal ep, m, nap
        e, y, z, o = c.wykonaj(cc); yy = y
        if reg == "F6" and eksp and len(dane["Y"]) > 1:
            yy = dane["Y"][r.integers(len(dane["Y"]))]  # podmieniony wynik eksperymentu
        if not o and reg not in ("C", "E6", "A", "Bc", "G"):
            dane["E"].append(e); dane["Y"].append(yy); dane["C"].append(cc); dane["Ep"].append(ep)
        ep = e; return y, o

    def douczy():
        nonlocal m, nap
        if reg in ("C", "E6", "A", "Bc", "G", "Fj"):
            return
        Ea, Ya = np.array(dane["E"]), np.array(dane["Y"]); m = dostroj(m, Ea[-200:], Ya[-200:], kroki=150); nap = Naped().fit(np.array(dane["C"]), np.array(dane["Ep"]), Ea)
    for gi, g in enumerate(G):
        bl, i, best, cma, J, cb = [], 0, None, None, None, None
        while i < BUD:
            if reg in ("D6", "B6", "C6", "E6", "F6") and i % 2 == 0:  # eksperyment poznawczy
                V = r.uniform(-1, 1, (1500, 6)); P = np.stack([n(torch.tensor((nap.pred(V, np.tile(ep, (1500, 1))) - m.m) / m.s, dtype=torch.float32)).detach().numpy() for n in m.N]) * m.ys + m.ym; u = np.linalg.norm(P.std(0), axis=1); mu = P.mean(0)
                if reg == "B6":
                    s = u
                elif reg == "C6":
                    Ea = np.array(dane["E"]); Ee = nap.pred(V, np.tile(ep, (1500, 1))); d = np.linalg.norm((Ee[:, None] - Ea[None][:, -60:]) / Ea.std(0), axis=-1).min(1); s = u / (1 + d)  # postęp ≈ niepewność tam, gdzie świeże dane są blisko
                else:
                    s = u * np.exp(-(np.linalg.norm(mu - g, axis=1) / 0.03) ** 2)
                y, o = wykonaj(V[int(np.argmax(s))], eksp=True); douczy(); i += 1; continue
            if reg == "A":
                cc = r.uniform(-1, 1, 6)
            elif reg == "G":
                q = c.d.qpos.copy(); V = r.uniform(-1, 1, (4000, 6)); Pp = np.array([c.prawda(c.cel(v))[3] for v in V[:400]]); cc = V[int(np.argmin(np.linalg.norm(Pp - g, axis=1)))]
                for sc in (0.1, 0.03, 0.01):
                    W = np.clip(cc + r.normal(0, sc, (200, 6)), -1, 1); Pp = np.array([c.prawda(c.cel(v))[3] for v in W]); cc = W[int(np.argmin(np.linalg.norm(Pp - g, axis=1)))]
            elif reg == "Bc":
                if cma is None:
                    Ya = np.array(dane["Y"]); cma = CMA(r, np.array(dane["C"])[int(np.argmin(np.linalg.norm(Ya - g, axis=1)))], sig=0.15, lam=6)
                cc = cma.daj()
            elif reg == "Fj":
                if J is None:  # lokalny Jacobian z 20 najbliższych znanych prób (regresja liniowa polecenie → czubek)
                    Ca, Ya = np.array(dane["C"]), np.array(dane["Y"]); k = np.argsort(np.linalg.norm(Ya - g, axis=1))[:20]; A = np.c_[np.ones(20), Ca[k]]; B = np.linalg.lstsq(A, Ya[k], rcond=1e-3)[0]; J = B[1:].T; cb, yb = Ca[k[0]], Ya[k[0]]
                cc = np.clip(cb + np.linalg.pinv(J, rcond=0.05) @ (g - yb), -1, 1)
            else:
                cc = plan(g, ep)
            y, o = wykonaj(cc); d_ = 1e3 * np.linalg.norm(y - g) if not o else 999.0; bl.append(d_); i += 1
            if reg == "Bc":
                cma.wez(cc, d_)
            if reg == "Fj" and not o:
                dy = y - yb; dc = cc - cb; J = J + np.outer(dy - J @ dc, dc) / (dc @ dc + 1e-9); cb, yb = (cc, y) if np.linalg.norm(y - g) < np.linalg.norm(yb - g) else (cb, yb)  # Broyden
            douczy()
            if d_ < SUK:
                break
        prob = [k for k, v in enumerate(bl) if v < SUK]; wyn.append(dict(cel=gi, prob_do_sukcesu=(i if prob else None), najlepszy_mm=float(min(bl)) if bl else None, proby=len(bl)))
    w = {}
    for t in ("T0", "T3"):
        w[t] = float(1e3 * np.linalg.norm(m.pred(T[t]["E"])[0] - T[t]["Y"], axis=1).mean()); w[t + " przed"] = float(1e3 * np.linalg.norm(m0.pred(T[t]["E"])[0] - T[t]["Y"], axis=1).mean())
    pow_ = []
    for g in G[:4]:
        cc = plan(g, ep) if reg not in ("A", "Bc", "Fj", "G") else None
        if cc is not None:
            ep, y, _, o = c.wykonaj(cc); pow_.append(float(1e3 * np.linalg.norm(y - g)) if not o else 999.0)
    out = dict(seed=seed, N0=N0, reg=reg, cele=wyn, model=w, powtorka_mm=pow_, czas_s=time.time() - t0)
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(out)); tmp.rename(f); return f"n{N0} {reg} s{seed} sukcesy {sum(q['prob_do_sukcesu'] is not None for q in wyn)}/8 ({time.time() - t0:.0f} s)"


if __name__ == "__main__":
    import argparse
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    p = argparse.ArgumentParser(); p.add_argument("ziarna"); p.add_argument("N0"); p.add_argument("-P", type=int, default=5); p.add_argument("--reg", default=",".join(REG)); a = p.parse_args(); z0, z1 = map(int, a.ziarna.split("-"))
    L = [(s, int(n), g) for n in a.N0.split(",") for s in range(z0, z1 + 1) for g in a.reg.split(",")]; t0 = time.time()
    with Pool(a.P) as pool:
        for i, w in enumerate(pool.imap_unordered(jedno, L), 1):
            if w:
                print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {w}", flush=True)
    print("GOTOWE", flush=True)
