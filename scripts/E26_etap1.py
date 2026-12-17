"""E26, etap 1 (PREREG Iteracja 127): jeden robot roboczy uczy się jednego modelu ogólnych ruchów. Na tym samym robocie dwa życia po 1000 ruchów: na oślep i z ciekawości.
Ciekawość: z 48 wyobrażonych ruchów (połowa zupełnie nowych, połowa to zmienione własne ruchy, które coś poruszyły) robot wybiera ten, co do którego trzy jego modele najbardziej się nie zgadzają.
  python scripts/E26_etap1.py zycie oslep|ciekawosc ; nauka ; egzamin   [--seed 144] [--kat logs/E26/etap1]"""
import argparse
import collections
import json
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import mujoco
import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E26_dane as D  # noqa: E402
from src.learning import ruch_swiata as M  # noqa: E402

KROK_P = 10  # 0,5 s po pierwszym ruchu


def ucz(a):
    L, jaw, seed, kroki, start, pom = a; torch.set_num_threads(1)
    s = None
    if start is not None:
        s = M.Model(); s.load_state_dict(start)
    return M.ucz(D.paczka(L, jaw), seed, kroki, start=s, pomieszaj=pom)[0].state_dict()


def modele(W):
    o = []
    for w in W:
        m = M.Model(); m.load_state_dict(w); o.append(m.eval())
    return o


def wybierz(rob, r, Mo, pamiec, n=48):
    """Ruch, którego skutku robot jest najmniej pewny. Niepewność: rozrzut punktów przedmiotu między trzema modelami, średnio po całym ruchu, obcięty do 5 cm."""
    A = r.uniform(D.LO, D.HI, (n, D.K, 6))
    for i in range(n // 2 if pamiec else 0):
        b = pamiec[r.integers(len(pamiec))]; ma = r.random((D.K, 1)) < 0.5; A[i] = np.clip(b + ma * r.normal(size=b.shape) * (D.HI - D.LO) * 0.15, D.LO, D.HI)
    Q = [rob.polecenia(a) for a in A]; G = [rob.w_powietrzu(q) for q in Q]; c, R = rob.poza(); t = lambda x: torch.tensor(np.broadcast_to(x, (n, *np.shape(x))).copy(), dtype=torch.float32); kt = torch.tensor(np.tile(rob.kt, (n, 1)))
    with torch.no_grad():
        X = torch.stack([M.punkty(*M.rozwin(m, t(c), t(R), t(rob.P), t(rob.N), kt, torch.tensor(np.array(G), dtype=torch.float32), torch.tensor(rob.jaw, dtype=torch.float32)[None]), t(rob.P), kt) for m in Mo])
        u = (X - X.mean(0)).norm(dim=-1).mean(0).clamp(max=0.05).mean((1, 2))
    i = int(torch.nan_to_num(u, nan=-1.0).argmax()); return A[i], Q[i], G[i], float(u[i])


def zycie(tryb, seed, kat, n=1000, seria=20, runda=200, kroki=2000):
    f = Path(kat) / f"zycie_{tryb}_s{seed}.pkl"; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists():
        return
    r, ro, L, W, Mo, t0 = np.random.default_rng([seed, 280, tryb == "oslep"]), np.random.default_rng([seed, 281]), [], [None] * 3, None, time.time()
    with Pool(3) as p:
        while len(L) < n:
            k = len(L)
            if k % seria == 0:  # te same przedmioty w obu życiach
                rob = D.Robot(*D.przedmiot(ro)); rob.poloz(r)
            elif not rob.w_polu():
                rob.poloz(r)
            if tryb == "ciekawosc" and k and k % runda == 0:
                W = p.map(ucz, [(L, rob.jaw, 1000 * seed + j, kroki, W[j], False) for j in range(3)]); Mo = modele(W); print(f"{time.strftime('%H:%M:%S')} {tryb} nauka po {k}, {time.time() - t0:.0f} s", flush=True)
            if Mo is None:
                z = rob.wykonaj(r.uniform(D.LO, D.HI, (D.K, 6)))
            else:
                A, Q, G, u = wybierz(rob, r, Mo, [q["A"] for q in L if q["rodzaj"] != "nietknięty"][-200:]); z = rob.wykonaj(A, Q, G); z["niepewnosc"] = u
            z["rodzaj"] = D.rodzaj(z); z.pop("Gp"); L.append(z)
            if len(L) % 100 == 0:
                print(f"{time.strftime('%H:%M:%S')} {tryb} {len(L)}/{n} {dict(collections.Counter(q['rodzaj'] for q in L[-100:]))}", flush=True)
    pickle.dump(dict(L=L, jaw=rob.jaw, czas_s=time.time() - t0), open(f, "wb"))


def nauka(seed, kat, kroki=6000, P=5):
    Z = {t: pickle.load(open(Path(kat) / f"zycie_{t}_s{seed}.pkl", "rb")) for t in ("oslep", "ciekawosc")}
    L = [(t, j, pom) for t in Z for j in range(3) for pom in ((False, True) if (j, t) == (0, "ciekawosc") else (False,))]
    with Pool(P) as p:
        for (t, j, pom), w in zip(L, p.imap(ucz, [(Z[t]["L"], Z[t]["jaw"], 1000 * seed + 10 + j, kroki, None, pom) for t, j, pom in L])):
            torch.save(w, Path(kat) / f"model_{t}_{j}{'_pom' if pom else ''}_s{seed}.pt"); print(f"{time.strftime('%H:%M:%S')} model {t} {j} {pom}", flush=True)


def egzamin_dane(seed, n_los=800, n_ch=400):
    """Nowe przedmioty i ruchy. Do tego ten sam ruch przy przedmiocie przesuniętym o ok. 1 mm i 1° (granica przewidywalności)."""
    r, q, o = np.random.default_rng([seed, 282]), np.random.default_rng([seed, 283]), {}
    for nm, n in (("losowe", n_los), ("chwyty", n_ch)):
        L, L2 = [], []
        for k in range(n):
            if k % 10 == 0:
                rob = D.Robot(*(D.przedmiot(r) if nm == "losowe" else ("box", (r.uniform(0.015, 0.03), r.uniform(0.01, 0.017), r.uniform(0.012, 0.03)))))
            rob.poloz(r); A = r.uniform(D.LO, D.HI, (D.K, 6)) if nm == "losowe" else D.chwyt_recznie(r); Q = rob.polecenia(A); G = rob.w_powietrzu(Q); m, d, b = rob.w.m, rob.w.d, rob.w.bq; s0 = d.qpos.copy(), d.qvel.copy(), d.ctrl.copy()
            L.append(rob.wykonaj(A, Q, G)); mujoco.mj_resetData(m, d); d.qpos[:], d.qvel[:], d.ctrl[:] = s0; d.qpos[b : b + 2] += q.normal(0, 0.001, 2); a = q.normal(0, np.radians(1)); w, x, y, z = d.qpos[b + 3 : b + 7]
            d.qpos[b + 3 : b + 7] = [w * np.cos(a / 2) - z * np.sin(a / 2), x * np.cos(a / 2) - y * np.sin(a / 2), y * np.cos(a / 2) + x * np.sin(a / 2), z * np.cos(a / 2) + w * np.sin(a / 2)]; mujoco.mj_forward(m, d); L2.append(rob.wykonaj(A, Q, G))
        for z in L + L2:
            z.pop("Gp")
        o[nm] = L, L2, rob.jaw
    return o


def prawda(X):
    """Punkty przedmiotu i chwila pierwszego ruchu (> 2 mm); −1, gdy nic się nie stało."""
    T = M.punkty(X["c"], X["R"], X["P"], X["kt"]); a = (T - T[:, :1]).norm(dim=-1).mean(-1) > 0.002; st = a.float().argmax(1); st[~a.any(1)] = -1; return T, st


@torch.no_grad()
def tor(f, X):
    return M.punkty(*M.rozwin(f, X["c"][:, 0], X["R"][:, 0], X["P"], X["N"], X["kt"], X["G"], X["jaw"]), X["P"], X["kt"])


def bledy(Y, T, st):
    """[mm] po 0,5 s od pierwszego prawdziwego ruchu i na końcu."""
    e = (Y - T).norm(dim=-1).mean(-1) * 1e3; i = torch.where(st >= 0, (st + KROK_P).clamp(max=e.shape[1] - 1), e.shape[1] - 1); return e.gather(1, i[:, None])[:, 0].numpy(), e[:, -1].numpy()


def regula(L, jaw):
    """Najmocniejsza reguła bez nauki: ustawienia z siatki najlepsze na tych samych 1000 przeżyciach, w tej samej mierze co egzamin."""
    Lr = [z for z in L if z["rodzaj"] != "nietknięty"]; X = D.paczka(Lr, jaw); T, st = prawda(X); return M.dostroj(lambda f: bledy(tor(f, X), T, st)[0].mean())


def _regula(a):
    torch.set_num_threads(2); return vars(regula(*a))


def egzamin(seed, kat):
    torch.set_num_threads(5); f = Path(kat); Z = {t: pickle.load(open(f / f"zycie_{t}_s{seed}.pkl", "rb")) for t in ("oslep", "ciekawosc")}
    with Pool(2) as p:
        Re = dict(zip(Z, p.map(_regula, [(Z[t]["L"], Z[t]["jaw"]) for t in Z])))
    g = lambda nm: modele([torch.load(x) for x in sorted(f.glob(f"model_{nm}_s{seed}.pt"))]); Mo = {t: g(f"{t}_[0-9]") for t in Z}; pom = g("ciekawosc_0_pom")[0]
    o = dict(seed=seed, zycia={t: dict(zdarzenia=dict(collections.Counter(q["rodzaj"] for q in Z[t]["L"])), wedlug_200=[dict(collections.Counter(q["rodzaj"] for q in Z[t]["L"][a : a + 200])) for a in range(0, 1000, 200)], czas_s=Z[t]["czas_s"], regula=Re[t]) for t in Z}, proby={})
    for nm, (L, L2, jaw) in egzamin_dane(seed).items():
        X, X2 = D.paczka(L, jaw), D.paczka(L2, jaw); T, st = prawda(X); B = {}
        B["nic"] = bledy(T[:, :1].expand_as(T), T, st); B["granica"] = bledy(prawda(X2)[0], T, st); B["pomieszany"] = bledy(tor(pom, X), T, st)
        for t in Z:
            B[f"regula {t}"] = bledy(tor(M.Regula(**Re[t]), X), T, st); E = [bledy(tor(m, X), T, st) for m in Mo[t]]; B[f"model {t}"] = tuple(np.mean([e[i] for e in E], 0) for i in (0, 1))  # średni błąd trzech modeli, nie błąd średniej
        B["regula z chwytem"] = bledy(tor(M.Regula(**{**Re["ciekawosc"], "chwyt": True}), X), T, st)
        o["proby"][nm] = dict(rodzaj=[D.rodzaj(z) for z in L], ruszyl=(st >= 0).tolist(), **{k: dict(po_05s=np.round(v[0], 2).tolist(), koniec=np.round(v[1], 2).tolist()) for k, v in B.items()})
    (f / f"egzamin_s{seed}.json").write_text(json.dumps(o, ensure_ascii=False)); print("egzamin zapisany")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("co", choices=["zycie", "nauka", "egzamin"]); ap.add_argument("tryb", nargs="?"); ap.add_argument("--seed", type=int, default=144); ap.add_argument("--kat", default="logs/E26/etap1"); ap.add_argument("--n", type=int, default=1000); ap.add_argument("--runda", type=int, default=200); ap.add_argument("--kroki", type=int)
    a = ap.parse_args(); kw = dict(kroki=a.kroki) if a.kroki else {}
    zycie(a.tryb, a.seed, a.kat, a.n, runda=a.runda, **kw) if a.co == "zycie" else nauka(a.seed, a.kat, **kw) if a.co == "nauka" else egzamin(a.seed, a.kat)
