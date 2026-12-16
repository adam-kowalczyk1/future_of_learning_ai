"""Demonstracja jednego robota: obraz RGB → wzrok → model dynamiki z CREATE → planista → nowe zadania, z samokalibracją. Zapis stanów i decyzji, bez rysowania filmu.
Reguły wybrane z góry: pierwsze ziarno biegu E23 (540), życie „S3 z” (z samokalibracją), światy 0–1 w zadaniach, wszystkie trzy zadania, udane i nieudane.
  zycie    powtarza dzieciństwo z biegu i sprawdza, że pchnięcia są te same co do bitu
  etapy    ten sam świat i te same zadania, robot po 0, 10, 50, 100, 250, 500 i 1000 interakcjach (wagi zamrożone na czas zadania)
  zadania  gotowy robot (oczy V3): znany wygląd, nowy wygląd, przestawiona kamera; wynik porównywany z biegiem głównym
  python scripts/DEMO_robot.py zycie|etapy|zadania [--seed 540] [--kat logs/E23/bieg] [--wyj logs/DEMO/540]"""
import argparse
import json
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

ap = argparse.ArgumentParser(); ap.add_argument("co", choices=["zycie", "etapy", "zadania"]); ap.add_argument("--seed", type=int, default=540); ap.add_argument("--kat", default="logs/E23/bieg"); ap.add_argument("--wyj"); ap.add_argument("--szybko", action="store_true")
arg = ap.parse_args()
WYJ = Path(arg.wyj or f"logs/DEMO/{arg.seed}"); ORYG = Path(arg.kat)
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
os.environ["E23_KAT"] = str(WYJ / "robot" if arg.co == "zycie" else ORYG)
import E23_bieg as B  # noqa: E402
from E21 import *  # noqa: E402,F401,F403
from src.sim.nagrywanie import Nagranie  # noqa: E402

V, P, G, N, E9, K, SK_, T = B.V, B.P, B.G, B.N, B.E9, B.K, B.SK_, B.T
FOTO_S, SPOJRZENIE_S = 1.2, 1.0  # ruch do zdjęcia i z powrotem: symulator go nie liczy; na filmie oznaczony jako rekonstrukcja
ETAPY = (0, 10, 50, 100, 250, 500, 1000)


class Kino:
    """Podpina nagrywanie pod robota z E23, nie zmieniając jego kodu ani losowań."""

    def __init__(s, n):
        s.n, s.licznik, s.S, s.start = n, 0, None, 0
        sw, zd, pch, res, pop, pl = V.swiat, K.Kamera.zdjecie, V.Wizyjny.pchnij, V.Wizyjny.reset, SK_.Wzorzec.popraw, P.planuj
        s.oryg = dict(swiat=sw, zdjecie=zd, pchnij=pch, reset=res, popraw=pop, planuj=pl)

        def swiat(u, seed, ksztalt="box"):
            w, k = sw(u, seed, ksztalt); w._fiz = B.V.A.fizyka(u)
            if n._d is not None:
                n.czekaj(2 * n.dt)
            n.scena(w.m, w.d, dict(half=list(k.half), ksztalt=ksztalt, prawda=dict(nachylenie=[float(v) for v in w._fiz[:2]], naped=float(w._droga)))); return w, k

        def zdjecie(kam, w, poza=None):
            x = zd(kam, w, poza)
            q = kam._naprawde(kam.poza if poza is None else poza)
            if w.d is n._d:
                if poza is None:
                    n.zdarzenie("ruch_do_zdjecia", poza=q, czas=FOTO_S); n.czekaj(FOTO_S / 2)
                else:
                    s.licznik += 1; n.zdarzenie("spojrzenie", poza=q, czas=SPOJRZENIE_S, licznik=s.licznik); n.czekaj(SPOJRZENIE_S / 2)
                n.obraz("oko", x, rodzaj="zdjęcie" if poza is None else "spojrzenie", licznik=s.licznik, warunki={a: (list(b) if isinstance(b, tuple) else b) for a, b in vars(kam.w).items()}); n.czekaj((FOTO_S if poza is None else SPOJRZENIE_S) / 2); n.skok()
            return x

        def pchnij(w, phi, sk, d, przed=None):
            g, o = w.wzrok.geo, w.ost; s.licznik += 1
            z = n.zdarzenie("polecenie", licznik=s.licznik, akcja=[float(phi), float(sk), float(d)], widzi=np.asarray(przed), widoczny=o is not None, half=None if o is None else o["half"], kontur=s.kontur(w), H=w.wzrok.kam.H_kal, prawda=w.stan())
            if s.S is not None and s.rob is not None:
                z.update(s.przewidywanie(np.asarray(przed), phi, sk, d))
            r = pch(w, phi, sk, d, przed=przed)
            n.zdarzenie("skutek", licznik=s.licznik, wykonane=r["wykonane"], po=r["po"], widoczny=w.ost is not None, half=None if w.ost is None else w.ost["half"], kontur=s.kontur(w), prawda=w.stan()); return r

        def reset(w, stan=None):
            res(w, stan)
            if w.d is n._d:
                n.czekaj(2 * n.dt); n.zdarzenie("nowe_ustawienie"); n.skok()  # chwila później, żeby nie zastąpić ostatniego stanu poprzedniej próby

        def popraw(wz, kam, w):
            q = pop(wz, kam, w)
            n.zdarzenie("samokalibracja", udana=q is not None, kamera=None if q is None else q["kamera"], naped=None if q is None else q["naped"], reszta_px=None if q is None else q["reszta_px"], mapa_mm=None if q is None else B.ZM.miara_kam(B.wz_kam(wz, kam), q), prawda=dict(przes_mm=list(kam.w.przes_mm), obrot_deg=list(kam.w.obrot_deg), naped=float(w._droga)))
            return q

        def planuj(model, w, cel, st, rng, H):
            A, J = s.los(w, cel, st, rng, H) if s.los else pl(model, w, cel, st, rng, H)
            k = np.argsort(J)[:14]; tor = np.empty((len(k), H + 1, 3)); tor[:, 0] = st
            for h in range(H):
                tor[:, h + 1] = E9.nastepny(tor[:, h], A[k, h, 0], np.asarray(model(tor[:, h], *A[k, h].T)))
            n.zdarzenie("plan", tory=tor.round(4), koszt=J[k].round(1), sekwencji=len(A) * P.ITER if hasattr(P, "ITER") else len(A)); return A, J
        s.nowe, s.los, s.rob = dict(swiat=swiat, zdjecie=zdjecie, pchnij=pchnij, reset=reset, popraw=popraw, planuj=planuj), None, None

    def kontur(s, w):
        import cv2
        if w.ost is None:
            return None
        return max(cv2.findContours(w.ost["maska"].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=len)[:, 0]

    def przewidywanie(s, st, phi, sk, d):
        n1 = E9.nastepny(st, phi, np.asarray(s.rob(st[None], np.array([phi]), np.array([sk]), np.array([d])))[0])
        v = np.sqrt(s.S.ocen(E9.cechy(st, phi, sk, d, P.SYM)[None], s.rob)[s.S.naj][0]) * V.SK
        return dict(przewiduje=n1, niepewnosc=v, ukryte=s.rob.c)  # [m wzdłuż, m w poprzek, rad]

    def ustaw(s, o):
        V.swiat, K.Kamera.zdjecie, V.Wizyjny.pchnij, V.Wizyjny.reset, SK_.Wzorzec.popraw, P.planuj = (o[k] for k in ("swiat", "zdjecie", "pchnij", "reset", "popraw", "planuj"))

    def __enter__(s):
        s.ctx = s.n.sledz(); s.ctx.__enter__(); s.ustaw(s.nowe); return s

    def __exit__(s, *a):
        s.ustaw(s.oryg); return s.ctx.__exit__(*a)


def wiedza(X, Y):
    """To samo CREATE co w biegu, pchnięcie po pchnięciu: przewidywanie przed zobaczeniem skutku, liczba osi, wartości ukrytych zmiennych. Przed setnym pchnięciem bieg nie ma modelu; tu model bez osi uczony po 10, 25, 50 i 75."""
    n, T_ = len(X), G.Tworca(); pr, osi, E = np.zeros((n, 3)), np.zeros(n, int), np.full(n, np.nan); L = [0, 10, 25, 50, 75, *range(G.T0, n, G.KROK_T), n]
    for a, b in zip(L[:-1], L[1:]):
        if a >= G.T0:
            Pz = G.Przeszlosc(X[:a], Y[:a]); T_.ucz(Pz); sk = float(np.nanmean(E[G.T0:a])) if a > G.T0 else float(G.blad(Pz.e0).mean()); M = [T_.mod]; z0 = len(T_.zdarz)
            pr[a:b] = T_.mod.na_biezaco(X[a:b], Y[a:b]); E[a:b], osi[a:b] = T_.przezyj(a, X[a:b], Y[a:b], sk)
            for t in T_.zdarz[z0:]:  # nowa oś działa od chwili przyjęcia
                pr[t + 1 : b] = T_.mod.na_biezaco(X[a:b], Y[a:b])[t + 1 - a :]
        elif a:
            m = G.Osie(0); m.ucz(G.Przeszlosc(X[:a], Y[:a])); pr[a:b] = m.na_biezaco(X[a:b], Y[a:b])
    T_.ucz(G.Przeszlosc(X, Y)); e = (pr - Y) * V.SK
    return T_, pr * V.SK, np.hypot(e[:, 0], e[:, 1]) * 1e3, np.abs(np.degrees(e[:, 2])), osi


def zycie():
    n = Nagranie(dict(co="dzieciństwo", seed=arg.seed, robot="E23, V1 w dzieciństwie, z samokalibracją", foto_s=FOTO_S, spojrzenie_s=SPOJRZENIE_S)); kino = Kino(n); t0 = time.time()
    sw = V.swiat
    with kino:
        B.zycie((arg.seed, "S3 z"))
    a, b = np.load(B.plik(arg.seed, "S3 z")), np.load(ORYG / f"s{arg.seed}" / "S3_z.npz")
    assert np.array_equal(a["X"], b["X"]) and np.array_equal(a["Y"], b["Y"]), "powtórzone dzieciństwo różni się od biegu"
    T_, pr, mm, st, osi = wiedza(a["X"], a["Y"]); q = pickle.load(open(ORYG / f"s{arg.seed}" / "S3_z.pkl", "rb"))
    assert T_.zdarz == q["zdarz"], (T_.zdarz, q["zdarz"])
    MB = n.zapisz(WYJ / "zycie"); w = [z["licznik"] for z in n.zdarzenia if z["typ"] == "polecenie"]
    (WYJ / "wiedza.json").write_text(json.dumps(dict(przewiduje=pr.round(5).tolist(), blad_mm=mm.round(2).tolist(), blad_st=st.round(2).tolist(), osi=osi.tolist(), zdarzenia=T_.zdarz, C=np.round(T_.mod.C, 3).tolist(), U=b["U"][:, [0, 5]].round(3).tolist(), interakcja=w, zgodne_z_biegiem=True, pchniec=len(pr))))
    print(f"dzieciństwo: {len(w)} pchnięć, {kino.licznik} interakcji, osie przyjęte po pchnięciach {T_.zdarz}, zgodne z biegiem; {MB:.0f} MB, {time.time() - t0:.0f} s")


def przygotuj():
    tlo = V.puste(B.KAM, arg.seed); zyc = {z: pickle.load(open(B.plik(arg.seed, z, "pkl"), "rb")) for z in ("S3 z", "S3 bez")}
    return tlo, zyc, SK_.Wzorzec(V.kamera(V.PR, B.KAM, None, arg.seed, droga=0.85), B.KAM, V.swiat(np.zeros(6), 1)[0])


def wykonaj(kino, kom, ram, j, sieci, par, tlo, mod, wz, S, opis):
    """Jeden nowy świat i trzy zadania; robot z zamrożonymi wagami."""
    kino.S, kino.rob = None, None; n, R = kino.n, []; n.zdarzenie("nowy_swiat", komorka=kom, ram=ram, swiat=j, **opis); kino.licznik = 0
    w, kl, rob, op = B.robot(arg.seed, ram, sieci, par, tlo, kom, j, mod, wz); kino.S, kino.rob = S, rob if S else None
    for iz in range(3):
        def zapis(w_, rob_, cel):
            n.zdarzenie("zadanie", zadanie=P.ZADANIA[iz], cel=dict(start=cel.start, poz=cel.poz, kat=cel.kat, tol_mm=cel.tol_mm, tol_deg=cel.tol_deg, zakazane=cel.zakazane, half=cel.half, promien=cel.promien), **opis); kino.licznik = 0
            return lambda o: n.zdarzenie("wynik", **{k: o[k] for k in ("zadanie", "sukces", "naruszenie", "pchniec", "brak")}, **opis)
        R.append(B.proba(ram, kom, arg.seed, j, iz, w, kl, rob, zapis))
    return R


def etapy():
    tlo, zyc, wz = przygotuj(); d = np.load(B.plik(arg.seed, "S3 z")); inter = np.array(json.loads((WYJ / "wiedza.json").read_text())["interakcja"])
    n = Nagranie(dict(co="etapy", seed=arg.seed)); kino, W = Kino(n), {}; par = zyc["S3 z"]["par"][1]; test = B.R.G.testy("dwie", arg.seed)
    for e in ETAPY:
        k = int((inter <= e).sum()) if e < 1000 else len(inter)  # ile pchnięć mieści się w pierwszych e interakcjach (reszta to spojrzenia na końcówkę)
        X, Y = d["X"][:k], d["Y"][:k]
        if k >= G.T0:
            m = B.ucz_create(X, Y).mod if k < len(inter) else zyc["S3 z"]["mod"]
        elif k >= 4:
            m = G.Osie(0); m.ucz(G.Przeszlosc(X, Y))
        else:
            m = None
        S = N.Samowiedza(m, X, Y) if m is not None and k >= 50 else None; kino.los = None if m is not None else (lambda w, cel, st, rng, H: (np.concatenate([P._osiagalne(w, st, rng, 64)[:, None], P.losowe(rng, (64, H - 1))], 1), rng.random(64)))
        mod = {"S3 z": m if m is not None else zyc["S3 z"]["mod"]}  # przy 0 interakcji model nie jest używany: ruchy losuje kino.los
        with kino:
            R = wykonaj(kino, "D", "V1", 0, {}, par, tlo, mod, wz, S, dict(etap=e, pchniec_w_nauce=k, osi=0 if m is None else m.K))
        W[e] = dict(pchniec=k, osi=0 if m is None else m.K, blad_testu=None if m is None else B.R.blad_testu(test, {"m": m})["m"], wyniki=R); print(e, k, [(r["zadanie"], r["sukces"], r["pchniec"]) for r in R], W[e]["blad_testu"], flush=True)
    n.zapisz(WYJ / "etapy"); (WYJ / "etapy.json").write_text(json.dumps(W, default=float))


def zadania():
    tlo, zyc, wz = przygotuj(); sieci = {s: B.wczytaj_siec(arg.seed, s) for s in ("V3", "V3 bez")}; par = zyc["S3 z"]["par"][1]; mod = {z: q["mod"] for z, q in zyc.items()}
    d = {z: np.load(B.plik(arg.seed, z)) for z in zyc}; S = {z: N.Samowiedza(mod[z], d[z]["X"], d[z]["Y"]) for z in zyc}; W, zg = [], 0
    n = Nagranie(dict(co="zadania", seed=arg.seed)); kino = Kino(n)
    for kom, ram, sw in (("D", "V3", 2), ("N", "V3", 2), ("K", "V3 bez", 1), ("K", "V3", 1)):
        st = json.loads(B.plik(arg.seed, f"proby_{kom}_{ram}", "json").read_text())["wyniki"]
        for j in range(sw):
            with kino:
                R = wykonaj(kino, kom, ram, j, sieci, par, tlo, mod, wz, S[B.RAM[ram][1]], dict(etap=1000))
            for r in R:
                s = next(q for q in st if q["swiat"] == j and q["zadanie"] == r["zadanie"]); r["zgodne"] = (s["sukces"], s["pchniec"]) == (r["sukces"], r["pchniec"]); zg += r["zgodne"]; W.append(r)
            print(kom, ram, j, [(r["zadanie"], r["sukces"], r["pchniec"], r["zgodne"]) for r in R], flush=True)
    n.zapisz(WYJ / "zadania"); (WYJ / "zadania.json").write_text(json.dumps(W, default=float)); print(f"zgodnych z biegiem {zg}/{len(W)}")


torch.set_num_threads(1); WYJ.mkdir(parents=True, exist_ok=True); globals()[arg.co]()
