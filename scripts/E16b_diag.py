"""E16-1b — diagnostyka odszumionej etykiety wartości doświadczenia (PREREG Iteracja 110). Tylko symulacja, bez światów testowych E16.
Migawka modelu K0 w świecie → 16 kandydatów-bloków po 5 pchnięć (wykonane przy zamrożonym modelu) → K powtórek aktualizacji na tych samych danych (wspólne losowania w powtórce)
→ spadek błędu na sondzie własnej i zadaniowej po 5 i po 20 pchnięciach (15 wspólnej kontynuacji).
  python scripts/E16b_diag.py baza | zbierz [--pilot] | analiza"""
import argparse
import copy
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E16  # noqa: E402
from E16 import E15, E9  # noqa: E402

OUT = Path(os.environ.get("E16B_OUT", "logs/E16b"))
K_POW, T_SNAP = 8, (0, 50, 120, 250)
REGULY = ["los"] * 4 + ["cel"] * 3 + ["maxU"] * 2 + ["maxV"] * 2 + ["maxnov"] * 2 + ["minU"] + ["e160"] * 2
TR_SEEDY, WAL_SEEDY = list(range(200, 212)), list(range(400, 406))


def swiat_diag(rola, seed):
    return E16.swiat_los("tr" if rola == "tr" else "v", seed, seed - (200 if rola == "tr" else 400))


def klon(Ms, k):
    C = copy.deepcopy(Ms)
    C.g = torch.Generator().manual_seed(1000 + k)  # wspólne losowania wsadów i wag przykładów dla wszystkich kandydatów w powtórce k
    C.rng = np.random.default_rng(2000 + k)
    return C


def po_blokach(Ms, bloki, sondy, k):
    """Uczy klon migawki kolejnymi blokami (po 5 przykładów + 60 kroków); zwraca błędy sond po każdym bloku [bloki, sondy]."""
    C, wyn = klon(Ms, k), []
    for b in bloki:
        for F, y in b:
            C.dodaj(F, y)
        C.ucz_mix(E16.KROKI_AD, E16.F_NOWE)
        wyn.append([E16.blad_sondy(C, X, Y) for X, Y in sondy])
    return np.array(wyn)


def blok(pol, n=5, max_prob=20):
    dane = []
    for _ in range(max_prob):
        r = pol.krok()
        if r is not None:
            dane.append(r)
        if len(dane) == n:
            break
    return dane


def migawka(Ms, body, seed, zm, k, wc, par, traj_err, T, rng, sondy, K, reguly):
    """Jedna migawka: kandydaci, wspólna kontynuacja, powtórki. Zwraca słownik tablic."""
    def pol(regula, M=None):
        p = E16.Pol(copy.deepcopy(Ms) if M is None else M, k, wc, rng, regula, par=par)
        p.err, p.t = list(traj_err[-10:]), T
        return p
    cc = []
    p = pol("los")
    for _ in range(3):
        cc.append(blok(p))
    cands, X, sur = [], [], []
    for r in reguly:
        wc.reset()
        p = pol(r)
        b = blok(p)
        cands.append(b); X.append(np.array(p.rec[-len(b):])); sur.append(np.mean(p.err[-len(b):]) if b else np.nan)
    wc.reset()
    ok = [i for i, b in enumerate(cands) if len(b) == 5]
    e_pre = np.array([E16.blad_sondy(Ms, Xs, Ys) for Xs, Ys in sondy])
    v = {n: np.full((len(reguly), K), np.nan) for n in ("own5", "own20", "task5", "task20")}
    base = np.zeros((K, 2))
    for kk in range(K):
        b0 = po_blokach(Ms, cc, sondy, kk)
        base[kk] = b0[2]  # po 15 pchnięciach kontynuacji
        for i in ok:
            e = po_blokach(Ms, [cands[i]] + cc, sondy, kk)
            v["own5"][i, kk], v["task5"][i, kk] = e_pre[0] - e[0, 0], e_pre[1] - e[0, 1]
            v["own20"][i, kk], v["task20"][i, kk] = base[kk, 0] - e[3, 0], base[kk, 1] - e[3, 1]
    Xm = np.array([x.mean(0) if len(x) else np.full(E16.D_WEJ, np.nan) for x in X])
    return dict(X=Xm, sur=np.array(sur), e_pre=e_pre, base=base, **v)


def swiat_zbierz(a):
    rola, body, seed, pilot = a
    torch.set_num_threads(1)
    f = OUT / "diag" / f"{rola}_{body}_s{seed}.npz"
    if f.exists():
        return str(f)
    zm = swiat_diag(rola, seed)
    par = json.loads((Path("logs/E16") / "strojenie" / body / "wynik.json").read_text())["najlepsza"]
    K, reguly, tsn = (2, REGULY[:6], (0, 30)) if pilot else (K_POW, REGULY, T_SNAP)
    Mtr = E16.baza(body, seed)
    Mtr.od = len(Mtr.X)
    w, k = E15.swiat(body, seed, zm, 7000 + 10 * seed + 50)
    wc, kc = E15.swiat(body, seed, zm, 7000 + 10 * seed + 51)
    wt, kt = E15.swiat(body, seed, zm, 7000 + 10 * seed + 52)
    rng = np.random.default_rng([seed, 50, 93])
    Xs, Ys = E16.sonda(wc, kc, np.random.default_rng([seed, 50, 94]), 10 if pilot else 30)
    pt = E16.Pol(copy.deepcopy(Mtr), kt, wt, np.random.default_rng([seed, 50, 95]), "cel")
    tX, tY = [], []
    for _ in range(12 if pilot else 40):
        r = pt.krok()
        if r is not None:
            tX.append(r[0]); tY.append(r[1])
    sondy = [(Xs, Ys), (np.array(tX), np.array(tY))]
    pol = E16.Pol(Mtr, k, w, rng, "cel")
    wyn = {}
    t0 = time.time()
    for t in range(max(tsn) + 1):
        if t in tsn:
            wyn[t] = migawka(Mtr, body, seed, zm, kc, wc, par, pol.err, t, rng, sondy, K, reguly)
        r = pol.krok()
        if r is not None:
            Mtr.dodaj(*r)
        if (t + 1) % E16.CO_UCZ == 0 and len(Mtr.X) > Mtr.od:
            Mtr.ucz_mix(E16.KROKI_AD, E16.F_NOWE)
    arr = {f"{n}_{t}": v_ for t, d in wyn.items() for n, v_ in d.items()}
    f.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(str(f) + ".tmp.npz", T=np.array(sorted(wyn)), zm=zm, czas=time.time() - t0, **arr)
    os.replace(str(f) + ".tmp.npz", f)
    return str(f)


def baza_p(a):
    torch.set_num_threads(1)
    E16.baza(*a)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["baza", "zbierz"])
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("-P", type=int, default=10)
    a = ap.parse_args()
    zad = [(r, b, s) for r, ss in (("tr", TR_SEEDY), ("v", WAL_SEEDY)) for s in ss for b in ("KW", "PR")]
    if a.pilot:
        os.environ["E16B_OUT"] = str(OUT / "pilot")  # dzieci (spawn) czytają zmienną środowiskową
        zad = [z for z in zad if z[2] in (200, 400)]
    with Pool(a.P) as p:
        if a.etap == "baza":
            p.map(baza_p, sorted({(b, s) for _, b, s in zad}))
        else:
            for f in p.imap_unordered(swiat_zbierz, [(r, b, s, a.pilot) for r, b, s in zad]):
                print("gotowe", f, flush=True)
