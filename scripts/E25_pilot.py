"""E25 (PREREG Iteracja 126): audyt możliwości i pilot zero-shot. Zamrożony robot z E23 dostaje nowe przedmioty i mechanizmy; wagi, planista i pchnięcie bez zmian, żadnych ustawień osobno dla zadania.
Ramiona: obraz (cały robot: oczy V3 + model „S3 z”), wspolrzedne (model „S3 V0”, gotowe współrzędne), wzor (przedmiot jedzie o d; bez nauki), losowy, symulator (ten sam planista z prawdziwą fizyką: czy TA przestrzeń działań w ogóle wystarcza).
  python scripts/E25_pilot.py bieg|sondy [--ziarna 540-551] [--kat logs/E25/pilot] [-P 5]"""
import argparse
import json
import os
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import cv2
import mujoco
import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E23_bieg as B  # noqa: E402
import E21_diagnoza as D1  # noqa: E402
import E25_swiaty as S  # noqa: E402
from E21 import *  # noqa: E402,F401,F403

V, P, G, N, T, PP = B.V, B.P, B.G, B.N, B.T, S.PP
Z = N.Z
# zadanie: (przedmiot, rodzaj celu). Cel to zawsze ta sama klasa: położenie ±15 mm i czasem kąt ±10°
ZADANIA = {"klocek przesuń": ("box", "przesun"), "klocek do siebie": ("box", "do siebie"), "klocek obróć": ("box", "obrot"),
           "walec stojący": ("walec", "przesun"), "walec leżący": ("walec lezacy", "przesun"), "piłka": ("pilka", "przesun"), "butelka": ("butelka", "przesun"),
           "pokrętło": ("pokretlo", "obrot"), "szuflada": ("szuflada", "szuflada")}
RAM = ("obraz", "wspolrzedne", "wzor", "losowy", "symulator")
N_KONF, N_SYM, K_OBR = 4, 1, 500.0  # K_OBR: stała wzoru z E9


def cel(rodzaj, r, half):
    u, pi = r.uniform, np.pi
    if rodzaj == "przesun":  # 6–8 cm w losową stronę
        while True:
            st = np.array([u(-0.09, 0.09), u(-0.225, -0.165), u(-pi, pi)]); a, d = u(-pi, pi), u(0.06, 0.08); poz = st[:2] + d * np.array([np.cos(a), np.sin(a)])
            if PP.w_prostokacie(poz, PP.STOL, 0.025):
                break
        c = P.Cel(st, poz, 15.0)
    elif rodzaj == "do siebie":  # podstawa ramienia stoi w y ≈ 0
        st = np.array([u(-0.05, 0.05), u(-0.23, -0.22), u(-pi, pi)]); c = P.Cel(st, np.array([st[0] + u(-0.01, 0.01), st[1] + u(0.055, 0.07)]), 15.0)
    elif rodzaj == "obrot":  # to samo zadanie co w E19
        c = P.zadanie("obrot", r)
    else:  # szuflada: rączka 5 cm dalej od szafki
        c = P.Cel(np.array([*S.SZAFKA, 0.0]), np.array([S.SZAFKA[0] - 0.05, S.SZAFKA[1]]), 15.0)
    n = Z.Cel(**{f.name: getattr(c, f.name) for f in P.dataclasses.fields(P.Cel)}); n.half = np.asarray(half[:2])
    return n


def proba(ram, w, kl, rob, c, s_):
    """Jak B.proba (5 pchnięć rozpoznawczych, potem P.proba), ale sędzia czeka jeszcze 2 s i sprawdza też, czy przedmiot stoi."""
    if rob is not None:
        rob.reset()
    w.rng = np.random.default_rng([*s_, 1])
    if hasattr(w, "wzrok"):
        w.brak = w.klatek = 0; w.ost = None; w.widzi = np.array([0.0, -0.195, 0.0])
    if ram in ("obraz", "wspolrzedne"):
        B.rozpoznaj(w, kl, rob, np.random.default_rng([*s_, 2]))
    if hasattr(w, "wzrok"):
        c.half = np.clip(w.ost["half"], 0.008, 0.045) if w.ost is not None else np.array(PP.PROSTOKAT.half[:2])
    w.rng = np.random.default_rng([*s_, 3])
    o = P.proba("LOSOWY" if ram == "losowy" else ram, rob, w, c, np.random.default_rng([*s_, 4]), 4)
    st0 = w.stan(); mujoco.mj_step(w.m, w.d, 1000); st = w.stan(); p, a = c.bledy(st); pr = w.przechyl() if w.co in ("butelka", "walec", "box") else 0.0
    return dict(sukces=bool(o["sukces"] and c.gotowe(st) and pr < 15), sukces_bez_czekania=o["sukces"], naruszenie=o["naruszenie"], pchniec=o["pchniec"], blad_mm=float(p), blad_st=float(a), przechyl=pr, przesuniecie_po_mm=float(np.hypot(*(st - st0)[:2]) * 1e3),
                start_mm=float(np.hypot(*(c.start[:2] - c.poz)) * 1e3), droga_mm=float(np.hypot(*(st[:2] - c.start[:2])) * 1e3), brak=getattr(w, "brak", None), klatek=getattr(w, "klatek", None))


def jednostka(a):
    seed, kat, kat_rob, n_konf, n_sym = a
    torch.set_num_threads(1); cv2.setNumThreads(1)
    f = Path(kat) / f"s{seed}.json"; R = json.loads(f.read_text()) if f.exists() else []; mam = {(q["ram"], q["zadanie"]) for q in R}
    pl = lambda nm, r: Path(kat_rob) / f"s{seed}" / f"{nm}.{r}"
    zyc = {z: pickle.load(open(pl(z, "pkl"), "rb")) for z in ("S3_z", "S3_V0")}
    siec = V.W.Siec(); siec.load_state_dict(torch.load(pl("siec_V3", "pt"))); siec.eval()
    tlo = V.puste("gora", seed); wz = B.SK_.Wzorzec(V.kamera(V.PR, "gora", None, seed, droga=0.85), "gora", V.swiat(np.zeros(6), 1)[0]); planuj = P.planuj
    for iz, (zad, (co, rodzaj)) in enumerate(ZADANIA.items()):
        for ir, ram in enumerate(RAM):
            if (ram, zad) in mam or (ram == "obraz" and co == "szuflada"):  # oczy maskują szafkę jak własne ramię; szuflada tylko z gotowymi współrzędnymi
                continue
            t0 = time.time()
            for q in range(n_sym if ram == "symulator" else n_konf):
                s_ = [seed, 270, iz, q]; nap = float(np.random.default_rng([*s_, 0]).uniform(-1, 1)); sw = 1_500_000_000 + 1000 * seed + 10 * iz + q
                w, kl = S.swiat(co, nap, sw); c = cel(rodzaj, np.random.default_rng([*s_, 9]), kl.half)
                if ram == "obraz":
                    kam = S.kamera(co, kl, 800 + q, w._droga); w.oczy(V.Wzrok("V3", kam, tlo, siec)); w.reset(); wz.popraw(kam, w)
                rob = N.Robot(zyc["S3_z" if ram == "obraz" else "S3_V0"]["mod"]) if ram in ("obraz", "wspolrzedne") else P.Wzor(K_OBR) if ram in ("wzor", "symulator") else None
                if ram == "symulator":
                    w2, _ = S.swiat(co, nap, sw + 5); P.planuj = lambda model, w_, cel_, st, rng, H: D1.planuj_sym(w2, cel_, st, rng)
                try:
                    R.append(dict(seed=seed, ram=ram, zadanie=zad, konf=q, naped=nap, **proba(ram, w, kl, rob, c, s_)))
                finally:
                    P.planuj = planuj
            R[-1]["czas_s"] = time.time() - t0
            f.parent.mkdir(parents=True, exist_ok=True); Path(str(f) + ".tmp").write_text(json.dumps(R)); os.replace(str(f) + ".tmp", f)
    return f.name


def sonda(a):
    """Co w ogóle może się stać po pchnięciu z tej przestrzeni działań: losowe wykonalne ruchy, bez żadnego celu. Największe uniesienie, przechył na końcu, wysunięcie szuflady."""
    co, n, kat = a; rng, w, o = np.random.default_rng([271, list(S.BRYLY).index(co) if co in S.BRYLY else 99]), S.swiat(co, 0.0, 77)[0], []
    z0 = w.k.half[2]; jedz = w._jedz

    def sledz(*x, **k):
        r = jedz(*x, **k); w.zm = max(w.zm, w.d.qpos[w.bq + 2] - z0); return r
    w._jedz = sledz
    while len(o) < n:
        w.reset(); w.zm = 0.0; p = w.stan(); r = w.pchnij(*P._osiagalne(w, p, rng, 1)[0], przed=p)
        if r["wykonane"]:
            o.append([1e3 * w.zm, 1e3 * (w.d.qpos[w.bq + 2] - z0), w.przechyl(), -1e3 * (w.stan() - p)[0], 1e3 * np.hypot(*(w.stan() - p)[:2])])
    o = np.array(o); (Path(kat)).mkdir(parents=True, exist_ok=True)
    (Path(kat) / f"sonda_{co.replace(' ', '_')}.json").write_text(json.dumps(dict(co=co, n=n, kolumny=["największe uniesienie środka w trakcie [mm]", "uniesienie na końcu [mm]", "przechył na końcu [°]", "ruch w −x [mm]", "przesunięcie [mm]"], dane=o.round(2).tolist())))
    return f"{co}: uniesienie max {o[:, 0].max():.1f} mm (koniec {o[:, 1].max():.1f}), przewrócone {np.mean(o[:, 2] > 60):.2f}, −x max {o[:, 3].max():.0f} mm, stoi i przesunięte > 3 cm: {np.mean((o[:, 2] < 15) & (o[:, 4] > 30)):.2f}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("co", choices=["bieg", "sondy"]); ap.add_argument("--ziarna", default="540-563"); ap.add_argument("--kat", default="logs/E25/pilot"); ap.add_argument("--rob", default="logs/E23/bieg"); ap.add_argument("-P", type=int, default=5); ap.add_argument("--konf", type=int, default=N_KONF); ap.add_argument("--sym", type=int, default=N_SYM); ap.add_argument("--n", type=int, default=500)
    a = ap.parse_args(); t0 = time.time(); z0, z1 = map(int, a.ziarna.split("-"))
    L, fun = ([(s, a.kat, a.rob, a.konf, a.sym) for s in range(z0, z1 + 1)], jednostka) if a.co == "bieg" else ([(c, a.n, a.kat) for c in ("box", *S.BRYLY)], sonda)
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(fun, L), 1):
            print(f"{time.strftime('%H:%M:%S')} E25 {i}/{len(L)} {f}, {time.time() - t0:.0f} s", flush=True)
