"""E27.3: samodzielne wybieranie eksperymentów przy poznawaniu ciała od zera. 20 losowych interakcji, potem partie po 10 wybieranych reguł, do 200. Kandydaci: 500 losowych poleceń z całego bezpiecznego zakresu.
 A losowe płynne ruchy (1–2 kanały naraz);  B największy dotychczasowy błąd przewidywania w okolicy;  C największa niezgoda zespołu MLP;  D największy postęp (spadek błędu) w okolicy;
 E największa niezgoda 4 konkurujących dopasowań łańcucha (różne starty = różne hipotezy o ciele; kolejność z szybkiego przeglądu 120 kolejności przy 50 i 100 interakcjach; klasa łańcucha od człowieka);
 F niezgoda zespołu ważona bliskością przewidywanego czubka do 30 przyszłych celów spoza pudełka (osobna pula, nie egzamin; zadanie od człowieka);  G D-optymalny plan dla parametrów łańcucha z PRAWDZIWĄ kolejnością (klasyczna identyfikacja: struktura od człowieka).
Ocena przy 50, 100, 200: MLP od zera i łańcuch z prawdziwą kolejnością (4 starty) na danych zebranych daną regułą → egzamin T0, T3.
  python e27_3.py ZIARNA [-P 5] → logs/E27/e27_3/{reg}_s{seed}.json"""
import json
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
K = Path(__file__).resolve().parents[2] / "logs/E27"; REG = ("A", "B", "C", "D", "E", "F", "G"); PUNKTY = (50, 100, 200)


def jedno(a):
    seed, reg = a; f = K / "e27_3" / f"{reg}_s{seed}.json"
    if f.exists():
        return None
    import modele as M
    from cialo import Cialo
    from e27_2 import Naped, dostroj
    t0 = time.time(); c = Cialo(seed); T = pickle.load(open(K / f"egzamin_s{seed}.pkl", "rb")); r = np.random.default_rng([seed, 60, REG.index(reg)]); kol_p = [int(np.flatnonzero(c.perm == j)[0]) for j in range(6)]
    from e27_5 import pula_celow
    cele = pula_celow(seed, 0, 30, 61); Dd = dict(C=[], E=[], Y=[], Ep=[], bl=[], t=[]); c.reset(); ep = c.wykonaj(np.zeros(6))[0]; out = dict(seed=seed, reg=reg, punkty={}); m = None; hip = None

    def wykonaj(x):
        nonlocal ep
        e, y, z, o = c.wykonaj(x)
        if not o:
            b = float(np.linalg.norm(m.pred(e[None])[0][0] - y)) if m is not None else 0.1
            for q, v in zip(("C", "E", "Y", "Ep", "bl", "t"), (x, e, y, ep, b, len(Dd["t"]))):
                Dd[q].append(v)
        ep = e
    while len(Dd["Y"]) < 20:
        x = c.c.copy(); j = r.choice(6, r.integers(1, 3), replace=False); x[j] = r.uniform(-0.95, 0.95, len(j)); wykonaj(x)
    while len(Dd["Y"]) < PUNKTY[-1]:
        E, Y = np.array(Dd["E"]), np.array(Dd["Y"]); m = M.M1(seed=seed, kroki=800).fit(E, Y) if m is None or len(Y) % 50 < 10 else dostroj(m, E, Y, kroki=200); nap = Naped().fit(np.array(Dd["C"]), np.array(Dd["Ep"]), E, lam=1e-2)
        V = r.uniform(-0.95, 0.95, (500, 6)); Ev = nap.pred(V, np.tile(ep, (500, 1)))
        if reg in ("C", "F"):
            P = np.stack([n(torch.tensor((Ev - m.m) / m.s, dtype=torch.float32)).detach().numpy() for n in m.N]) * m.ys + m.ym; u = np.linalg.norm(P.std(0), axis=1)
            s = u if reg == "C" else u * np.exp(-(np.linalg.norm(P.mean(0)[:, None] - cele[None], axis=-1).min(1) / 0.05) ** 2)
        elif reg in ("B", "D"):
            Zs = (E - E.mean(0)) / (E.std(0) + 1e-6); Zv = (Ev - E.mean(0)) / (E.std(0) + 1e-6); i = np.argsort(np.linalg.norm(Zv[:, None] - Zs[None], axis=-1), 1)[:, :6]; bl, tt = np.array(Dd["bl"]), np.array(Dd["t"])
            if reg == "B":
                s = bl[i].mean(1)
            else:
                o_ = np.argsort(tt[i], 1); bi = np.take_along_axis(bl[i], o_, 1); s = np.abs(bi[:, :3].mean(1) - bi[:, 3:].mean(1))
        elif reg in ("E", "G"):
            if reg == "E" and (hip is None or len(Y) in (50, 100)):
                s5 = M.M5(seed=seed); import itertools
                X = np.c_[np.ones(len(E)), E]; B = np.linalg.lstsq(X, Y, rcond=None)[0][1:]; w = np.linalg.norm(B, axis=1) * E.std(0); sl = int(np.argmin(w)); res = [k for k in range(6) if k != sl]
                sc = sorted(((M._dopasuj(list(p) + [sl], E, Y, starty=1, kroki=300, seed=seed, lbfgs=60)[0], list(p) + [sl]) for p in itertools.permutations(res)), key=lambda q: q[0]); hip = sc[0][1]
            kol = hip if reg == "E" else kol_p
            if reg == "E":
                Ls = [M._dopasuj(kol, E, Y, starty=1, kroki=300, seed=seed + q, lbfgs=60)[1] for q in range(4)]
                with torch.no_grad():
                    P = torch.stack([L(torch.tensor(Ev, dtype=torch.float32)) for L in Ls]).numpy()
                s = np.linalg.norm(P.std(0), axis=1)
            else:  # D-optymalność: przyrost log det(JᵀJ) parametrów łańcucha
                L = M._dopasuj(kol, E, Y, starty=2, kroki=300, seed=seed, lbfgs=60)[1]; par = list(L.parameters())

                def jac(e):
                    out_ = []
                    for k in range(3):
                        g = torch.autograd.grad(L(torch.tensor(e[None], dtype=torch.float32))[0, k], par); out_.append(torch.cat([q.flatten() for q in g]))
                    return torch.stack(out_).numpy()
                F = sum(jac(e).T @ jac(e) for e in E[-60:]) + 1e-6 * np.eye(sum(p.numel() for p in par)); Fi = np.linalg.inv(F); s = np.array([np.linalg.slogdet(np.eye(3) + jac(e) @ Fi @ jac(e).T)[1] for e in Ev[:150]]); V = V[:150]
        else:
            s = None
        for _ in range(10):
            if s is None:
                x = c.c.copy(); j = r.choice(6, r.integers(1, 3), replace=False); x[j] = r.uniform(-0.95, 0.95, len(j))
            else:
                k = int(np.argmax(s)); x = V[k]; s[k] = -np.inf
            wykonaj(x)
            if len(Dd["Y"]) in PUNKTY and str(len(Dd["Y"])) not in out["punkty"]:
                E_, Y_ = np.array(Dd["E"]), np.array(Dd["Y"]); w = {}
                for nm, mm in (("MLP", M.M1(seed=seed, kroki=2000).fit(E_, Y_)), ("łańcuch", M.M4(kol_p, seed=seed, bootstrap=1).fit(E_, Y_))):
                    for t in ("T0", "T3"):
                        w[f"{nm} {t}"] = float(1e3 * np.linalg.norm(mm.pred(T[t]["E"])[0] - T[t]["Y"], axis=1).mean())
                out["punkty"][str(len(Dd["Y"]))] = w
    out["czas_s"] = time.time() - t0; f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(out)); tmp.rename(f); return f"{reg} s{seed} {out['punkty'].get('200')} ({out['czas_s']:.0f} s)"


if __name__ == "__main__":
    import argparse
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    p = argparse.ArgumentParser(); p.add_argument("ziarna"); p.add_argument("-P", type=int, default=5); p.add_argument("--reg", default=",".join(REG)); a = p.parse_args(); z0, z1 = map(int, a.ziarna.split("-"))
    L = [(s, g) for s in range(z0, z1 + 1) for g in a.reg.split(",")]; t0 = time.time()
    with Pool(a.P) as pool:
        for i, w in enumerate(pool.imap_unordered(jedno, L), 1):
            if w:
                print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {w}", flush=True)
    print("GOTOWE", flush=True)
