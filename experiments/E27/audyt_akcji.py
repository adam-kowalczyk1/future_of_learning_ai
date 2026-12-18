"""E27, faza C: audyt przestrzeni ruchów. 729 kombinacji {−δ, 0, +δ}^6 z reprezentatywnych stanów, trzy amplitudy; do tego ruchy odwracalne, cykliczne, dwie drogi do tego samego miejsca, granice, opóźnienie.
Bez nauki, prawdziwa symulacja (to jest audyt projektanta, nie doświadczenie ucznia). → logs/E27/audyt_akcji.json"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cialo import Cialo  # noqa: E402

K = Path(__file__).resolve().parents[2] / "logs/E27"; c = Cialo(950); r = np.random.default_rng(0); KOMB = np.array(list(itertools.product((-1, 0, 1), repeat=6)), float)
L = c.perm.tolist(); lok = int(np.flatnonzero(c.perm == 2)[0]); ram = int(np.flatnonzero(c.perm == 1)[0]); szcz = int(np.flatnonzero(c.perm == 5)[0])
stany = {"start": np.zeros(6), **{f"losowy{i}": r.uniform(-0.5, 0.5, 6) for i in range(6)}, "blisko granic": np.sign(r.normal(size=6)) * 0.9}
x = np.zeros(6); x[lok] = -c.znak[lok] * (c.mid[2] / c.half[2]); stany["łokieć wyprostowany (osobliwość)"] = np.clip(x, -1, 1)


def skutek(c0, c1):
    c.reset(); e0, y0, z0, o0 = c.wykonaj(c0); e1, y1, z1, o1 = c.wykonaj(c1); return e1 - e0, 1e3 * (y1 - y0), o0 or o1


o = dict(kanaly=dict(lokiec=lok, ramie=ram, szczeka=szcz), stany={})
for nm, s0 in stany.items():
    W = {}
    for d in (0.02, 0.1, 0.3):
        R = [skutek(s0, np.clip(s0 + d * k, -1, 1)) for k in KOMB]; dE = np.array([q[0] for q in R]); dY = np.array([q[1] for q in R]); od = np.array([q[2] for q in R])
        poj = {i: dY[np.flatnonzero((np.abs(KOMB).sum(1) == 1) & (KOMB[:, i] == 1))[0]] for i in range(6)}; suma = np.array([sum(k[i] * poj[i] for i in range(6)) for k in KOMB])
        nl = np.linalg.norm(dY - suma, axis=1)[~od]; zero = np.linalg.norm(dY, axis=1)[~od]
        if len(zero) == 0:
            W[str(d)] = dict(odmowy=int(od.sum())); continue
        W[str(d)] = dict(odmowy=int(od.sum()), ruch_czubka_mm=dict(mediana=float(np.median(zero)), max=float(zero.max())), kanal_bez_wplywu_na_czubek_mm={str(i): round(float(np.linalg.norm(poj[i])), 2) for i in range(6)}, nieaddytywnosc_mm=dict(mediana=float(np.median(nl)), p95=float(np.percentile(nl, 95))), bez_widocznego_skutku=int((zero < 2).sum()), jacobian_rzad=int(np.linalg.matrix_rank(np.array([poj[i] for i in range(6)]), tol=0.5)))
    o["stany"][nm] = W
c.reset(); a = c.wykonaj(np.zeros(6)); s1 = r.uniform(-0.5, 0.5, 6); y = []
for k in range(5):  # odwracalność i cykl
    c.wykonaj(s1); y.append(c.wykonaj(np.zeros(6))[1])
o["odwracalnosc_mm"] = [round(float(1e3 * np.linalg.norm(q - a[1])), 2) for q in y]
A, B = r.uniform(-0.5, 0.5, (2, 6)); T = r.uniform(-0.5, 0.5, 6); c.reset(); c.wykonaj(A); ya = c.wykonaj(T)[1]; c.reset(); c.wykonaj(B); yb = c.wykonaj(T)[1]
o["dwie_drogi_do_tego_samego_polecenia_mm"] = round(float(1e3 * np.linalg.norm(ya - yb)), 2)
c.reset(); x = np.zeros(6); x[ram] = 1.0; e1 = c.wykonaj(x)[0]; x[ram] = 1.5; e2 = c.wykonaj(x)[0]; o["polecenie_poza_zakresem_rad"] = round(float(np.abs(e2 - e1).max()), 4)
d = Cialo(950, "opoznienie"); d.wykonaj(np.zeros(6)); yo = d.wykonaj(s1)[1]; c.reset(); yc = c.wykonaj(s1)[1]; o["opoznienie_0_4s_zmienia_odczyt_mm"] = round(float(1e3 * np.linalg.norm(yo - yc)), 1)
n = 2000; Y = []; odm = 0
for _ in range(n):
    e, y, z, od = c.wykonaj(r.uniform(-1, 1, 6)); odm += od; Y.append(y)
o["losowe_pelny_zakres"] = dict(odmowy_proc=100 * odm / n)
(K / "audyt_akcji.json").write_text(json.dumps(o, indent=1, ensure_ascii=False)); print(json.dumps(o, ensure_ascii=False)[:3000])
