"""E23: zapis prawdziwych prób z biegu głównego do podglądu. Reguła z góry: pierwsze ziarno, światy 0 i 1, wszystkie trzy zadania, bez wybierania udanych.
Powtarza próbę i sprawdza, że wynik jest ten sam co w biegu.  python scripts/E23_zapis.py [--seed 540] [--kat logs/E23/bieg] → <kat>/zapis.json"""
import argparse
import json
import pickle
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=540); ap.add_argument("--kat", default="logs/E23/bieg"); ap.add_argument("--swiatow", type=int, default=2); arg = ap.parse_args()
import os  # noqa: E402
os.environ["E23_KAT"] = arg.kat
import E23_bieg as B  # noqa: E402
from E21 import *  # noqa: E402,F401,F403
from E23_zadania import jpg, rama  # noqa: E402

V, P, E9, W, N = B.V, B.P, B.E9, B.W, B.N
CO = [("D", "V3"), ("D", "V2"), ("N", "V3"), ("N", "V1s"), ("N", "V3S"), ("K", "V3"), ("K", "V3 bez")]
K_, JAK = [], 72


def zapisywacz(S, siec):
    def start(w, rob, cel):
        K, st_p, st_pl, plan, g = [], w.pchnij, P.planuj, {}, w.wzrok.geo

        def planuj(model, w_, cel_, st, rng_, H_):
            A, J = st_pl(model, w_, cel_, st, rng_, H_); x = np.array(st)[None]; t = [x[0]]
            for b in A[int(np.argmin(J))]:
                x = E9.nastepny(x, b[None, 0], np.asarray(model(x, *b[None].T))); t.append(x[0])
            plan["tor"] = np.array(t); return A, J

        def pchnij(phi, sk, d, przed=None):
            st = np.asarray(przed); n1 = E9.nastepny(st, phi, np.asarray(rob(st[None], np.array([phi]), np.array([sk]), np.array([d])))[0]); h = cel.half
            A_, B_ = V.PP.punkty_pchniecia(st, phi, sk, d); px = lambda q: g.kam.rzut_kal(np.column_stack([np.atleast_2d(q)[:, :2], np.zeros(len(np.atleast_2d(q)))])).round(1).tolist()
            v = np.sqrt(S.ocen(E9.cechy(st, phi, sk, d, P.SYM)[None], rob)[S.naj][0]) * V.SK; t = np.linspace(0, 6.283, 25); al = st[2] + phi
            el = np.column_stack([n1[0] + v[0] * np.cos(t) * np.cos(al) - v[1] * np.sin(t) * np.sin(al), n1[1] + v[0] * np.cos(t) * np.sin(al) + v[1] * np.sin(t) * np.cos(al)])
            kont = [] if w.ost is None else max(cv2.findContours(w.ost["maska"].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=len)[:, 0].tolist()
            k = dict(widzi=st.tolist(), prawda=w.stan().tolist(), przewiduje=n1.tolist(), ukryte=np.round(rob.c, 2).tolist(), obraz=jpg(w.obraz, JAK), rama=rama(g, [*st, *h]), rama_przew=rama(g, [*n1, *h]), strzalka=px(np.array([A_, B_])), niepewnosc=px(el),
                     niepewnosc_mm=float(np.hypot(*v[:2]) * 1e3), niepewnosc_st=float(np.degrees(v[2])), kontur=kont, plan=px(plan["tor"]), widoczny=w.ost is not None)
            if siec is not None:
                with torch.no_grad():
                    lm, sr, kt, _ = siec(W.wejscie([w.obraz]))
                k["mapa"] = jpg(cv2.applyColorMap((cv2.resize(torch.sigmoid(lm)[0].numpy(), (320, 240)) * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)[..., ::-1], 60)
                k["punkt"] = [float((sr[0, 0] + 1) / 2 * 319), float((sr[0, 1] + 1) / 2 * 239), float(kt[0, 0]), float(kt[0, 1])]
            q = st_p(phi, sk, d, przed=przed)
            k.update(widzi_po=q["po"].tolist(), prawda_po=w.stan().tolist(), obraz_po=jpg(w.obraz, JAK), rama_po=rama(g, [*q["po"], *h]), tor=px(np.array(w.tor)[::6])); K.append(k); return q
        w.pchnij, P.planuj = pchnij, planuj

        def koniec(o):
            del w.pchnij; P.planuj = st_pl
            px = lambda q: g.kam.rzut_kal(np.array([*q, 0.0])).round(1).tolist()
            K_.append(dict(zadanie=o["zadanie"], tryb=o["ram"], komorka=o["komorka"], swiat=o["swiat"], wynik={x: o[x] for x in ("sukces", "naruszenie", "pchniec", "brak")}, kroki=K, strefy=[[px((x, y)) for x, y in ((z[0], max(z[2], -.30)), (z[1], max(z[2], -.30)), (z[1], min(z[3], -.09)), (z[0], min(z[3], -.09)))] for z in cel.zakazane],
                           cel=rama(g, [*cel.poz, cel.kat, *cel.half]) if cel.kat is not None else None, kolo=[px((cel.poz[0] + .015 * np.cos(q), cel.poz[1] + .015 * np.sin(q))) for q in np.linspace(0, 6.283, 25)]))
        return koniec
    return start


torch.set_num_threads(1); seed = arg.seed
zyc = {z: pickle.load(open(B.plik(seed, z, "pkl"), "rb")) for z in ("S3 z", "S3 bez")}; sieci, par, tlo = {s: B.wczytaj_siec(seed, s) for s in B.SIECI}, zyc["S3 z"]["par"][1], V.puste(B.KAM, seed)
S_ = {z: N.Samowiedza(q["mod"], *[np.load(B.plik(seed, z))[a] for a in "XY"]) for z, q in zyc.items()}; mod = {z: q["mod"] for z, q in zyc.items()}
wz = B.SK_.Wzorzec(V.kamera(V.PR, B.KAM, None, seed, droga=0.85), B.KAM, V.swiat(np.zeros(6), 1)[0]); zgodne = 0
for kom, ram in CO:
    stare = json.loads(B.plik(seed, f"proby_{kom}_{ram}", "json").read_text())["wyniki"]
    for j in range(arg.swiatow):
        w, kl, rob, op = B.robot(seed, ram, sieci, par, tlo, kom, j, mod, wz)
        for iz in range(3):
            o = B.proba(ram, kom, seed, j, iz, w, kl, rob, zapisywacz(S_[B.RAM[ram][1]], sieci.get(B.RAM[ram][2]))); s = next(q for q in stare if q["swiat"] == j and q["zadanie"] == o["zadanie"]); K_[-1]["zgodne"] = (o["sukces"], o["pchniec"]) == (s["sukces"], s["pchniec"]); zgodne += K_[-1]["zgodne"]; K_[-1]["warunki"] = op
(Path(arg.kat) / "zapis.json").write_text(json.dumps(K_)); print(f"{len(K_)} prób, zgodnych z biegiem {zgodne}; {(Path(arg.kat) / 'zapis.json').stat().st_size / 1e6:.1f} MB")
