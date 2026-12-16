"""E23: robot, który dostaje obraz RGB zamiast współrzędnych (tylko symulacja). Etapy: kamera → percepcja (V0–V3) → ten sam CREATE i planista.
  python scripts/E23.py zdjecia|uczenie|ocena|czas --kam gora|nadgarstek --seed 140 [--n 300]   (pilot techniczny)"""
import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path

import cv2
import mujoco
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import E21 as G  # noqa: E402
from E21 import *  # noqa: E402,F401,F403
from src.learning import wzrok as W  # noqa: E402
from src.sim import kamera as K  # noqa: E402
from src.sim import pchanie as PP  # noqa: E402

P, T, O, E9, SK, A = G.P, G.T, G.O, G.P.E9, G.SK, G.A
OUT, PR = Path("logs/E23"), PP.PROSTOKAT
WAR = {"dzieciństwo": {}, "ciemniej": dict(jasnosc=0.45), "jaśniej": dict(jasnosc=1.5), "lampa z boku": dict(kierunek=(-0.5, 0.05)), "ciepłe światło": dict(barwa=(1.15, 0.95, 0.65)), "wzór na stole": dict(faktura=True),
       "kamera przestawiona": dict(przes_mm=(4.0, -3.0, 3.0), obrot_deg=(0.4, -0.3, 0.5)), "czerwony klocek": dict(klocek_rgb=(0.78, 0.18, 0.14)), "szary klocek": dict(klocek_rgb=(0.40, 0.39, 0.37)), "zielony klocek": dict(klocek_rgb=(0.20, 0.55, 0.25)), "błyszczący klocek": dict(polysk=1.0), "ciemny stół": dict(stol_rgb=(0.30, 0.27, 0.25)), "niebieskawy stół": dict(stol_rgb=(0.50, 0.58, 0.68)), "elipsa": dict(ksztalt="elipsa"), "walec": dict(ksztalt="walec")}


class Wzrok:
    """Obraz → poza. tryb: V1 | V2 | V2N | V3 (maska z sieci, pomiar geometrią) | V3S (sama sieć nauczona przez V1, bez reguły barwy, zdjęcia pustego stołu i dopasowania bryły). Stan klocka z symulatora nie wchodzi do tej klasy."""

    def __init__(s, tryb, kam, tlo=None, siec=None, half=PR.half, par=None):
        s.tryb, s.kam, s.tlo, s.siec, s.ramie, s.par = tryb, kam, tlo, siec, kam.maska_ramienia(), par or {}
        s.geo = W.Geometria(kam, half, s.ramie)

    def _wiarygodne(s, e, m):
        """Robot odrzuca odczyt, gdy kontur nie pasuje do żadnego prostopadłościanu o rozsądnych wymiarach: wtedy wie, że nie widzi."""
        return None if e is None or e["blad_px"] > 2.0 or not (0.008 < e["half"][1] <= e["half"][0] + 0.004 < 0.05) else {**e, "maska": m}

    @torch.no_grad()
    def __call__(s, x):
        if s.tryb == "V1":
            m = W.maska_klas(x, s.tlo, s.ramie, **s.par)  # par: V1s
            return s._wiarygodne(s.geo(m), m)
        lm, sr, kt, _ = s.siec(W.wejscie([x]))
        m = cv2.resize(torch.sigmoid(lm)[0].numpy(), s.kam.rozm[::-1]) > 0.5
        if m.sum() < 60:
            return None
        if s.tryb == "V3":
            return s._wiarygodne(s.geo(W.najwieksza(m)), m)
        h, w = s.kam.rozm
        p = cv2.perspectiveTransform(np.array([[[(sr[0, 0] + 1) / 2 * (w - 1), (sr[0, 1] + 1) / 2 * (h - 1)]]], np.float32), s.kam.H_kal)[0, 0]
        return dict(x=float(p[0]), y=float(p[1]), kat=float(torch.atan2(kt[0, 1], kt[0, 0]) / 2), half=np.array(PR.half[:2]), maska=m)


class Wizyjny(P.Sledzony):
    """Świat pchania, w którym robot dostaje tylko to, co wyliczy z obrazu. Sędzia nadal zna prawdę (tor, stan)."""

    def oczy(s, wzrok, czekaj=1.0):
        s.wzrok, s.czekaj, s.brak, s.klatek, s.widzi = wzrok, czekaj, 0, 0, np.array([0.0, -0.195, 0.0])
        return s

    stala, zero, zgiecie, oczy_s = None, None, None, 0.0

    def ik(s, target, q0, iters=200):
        if s.zgiecie is not None:  # robot liczy kinematykę zdrowego ramienia
            j = s.m.body_quat[s.jaw].copy(); s.m.body_quat[s.jaw] = s._prosty
            q, ok = super().ik(target, q0, iters); s.m.body_quat[s.jaw] = j
        else:
            q, ok = super().ik(target, q0, iters)
        return (q if s.zero is None else np.r_[q[:5] + s.zero, q[5:]]), ok

    def zepsuj(s, zero=None, zgiecie=None):
        """Uszkodzenie nieznane robotowi, to samo w fizyce i na zdjęciach."""
        if zgiecie is not None:
            s._prosty, n = s.m.body_quat[s.jaw].copy(), np.zeros(4); mujoco.mju_mulQuat(n, s._prosty, np.asarray(zgiecie, float)); s.m.body_quat[s.jaw] = n
        s.zero, s.zgiecie = zero, zgiecie
        return s

    def obs(s):
        if not hasattr(s, "wzrok"):
            return super().obs() if s.stala is None else s.stan() + s.stala  # V0s: ten sam błąd przez całą serię
        s.obraz = s.wzrok.kam.zdjecie(s); s.klatek += 1; t0 = time.perf_counter()
        s.ost = s.wzrok(s.obraz); s.oczy_s += time.perf_counter() - t0
        if s.ost is None:
            s.brak += 1  # klocka nie widać: robot zostaje przy ostatnim odczycie
        else:
            s.widzi = np.array([s.ost["x"], s.ost["y"], s.ost["kat"]])
        return s.widzi.copy()

    def lezy(s):  # „klocek spadł” = na obrazie jest poza stołem albo go nie ma; bez zaglądania do symulatora
        return super().lezy() if not hasattr(s, "wzrok") else s.ost is not None and bool(PP.w_prostokacie(s.widzi[:2], PP.STOL, -0.004))

    def pchnij(s, phi, sk, d, przed=None):
        """Jak pchanie.pchnij, ale po ruchu robot czeka stały czas, zamiast pytać symulator, czy klocek stanął."""
        if not hasattr(s, "wzrok"):
            return super().pchnij(phi, sk, d, przed=przed)
        s.proby += 1; s.tor = [s.stan()]
        t0, przed = s.d.time, s.obs() if przed is None else przed
        a, b = PP.punkty_pchniecia(przed, phi, sk, d)
        qs, q = [], PP.HOME
        for p in [np.r_[a, PP.Z_UP], np.r_[a, PP.Z_PUSH]] + [np.r_[a + (b - a) * k / 8, PP.Z_PUSH] for k in range(1, 9)] + [np.r_[b, PP.Z_UP]]:
            q, ok = s.ik(p, q)
            if not ok:
                return dict(wykonane=False, przed=przed, po=przed, poza=False, w_lacie=False)
            qs.append(q.copy())
        cur = PP.HOME
        for qn, t in zip(qs, [0.6, 0.3] + [np.linalg.norm(b - a) / PP.SPEED / 8] * 8 + [0.3]):
            cur = s._jedz(cur, qn, t)
        s._jedz(cur, PP.HOME, 0.6)
        mujoco.mj_step(s.m, s.d, int(round(s.czekaj / s.m.opt.timestep)))
        s.czas_sym += s.d.time - t0; s.tor.append(s.stan())
        po = s.obs()
        return dict(wykonane=True, przed=przed, po=po, poza=not s.lezy(), w_lacie=False)


def swiat(u, seed, ksztalt="box"):
    tx, ty, mu, lm, dl, dr = A.fizyka(u)
    k = dataclasses.replace(A.klocek(mu, lm, dl), ksztalt=ksztalt)
    return A.ustaw(Wizyjny(k, seed=seed, lata=False), tx, ty, dr), k


def kamera(k, ktora, war=None, seed=0, droga=1.0):
    return K.Kamera(k, ktora, K.Warunki(**(war or {})), seed, poza=K.POZA[ktora], droga=droga)


def puste(ktora, seed=0):
    """Zdjęcie pustego stołu zrobione przez programistę w warunkach z dzieciństwa (potrzebne tylko V1)."""
    c = kamera(PR, ktora, None, seed + 9)
    w = PP.Pchanie(PR, seed=0, lata=False); w.reset(np.array([0, -5.0, 0]))
    return np.mean([c.zdjecie(w) for _ in range(5)], 0).astype(np.uint8)


def blad(e, st):
    """(mm, stopnie) wobec prawdy; tylko do oceny."""
    return [float(np.hypot(e["x"] - st[0], e["y"] - st[1]) * 1e3), float(abs(np.degrees(E9.roznica_kata(e["kat"], st[2], 2))))]


def zdjecia(kam, seed, n):
    """Własne losowe pchnięcia robota z oczami V1 w stałym świecie; zapisuje zdjęcia przed i po (dla V2 i V3) oraz prawdę (tylko do oceny i V2N)."""
    w, k = swiat(np.zeros(6), seed)
    c = kamera(k, kam, None, seed); w.oczy(Wzrok("V1", c, puste(kam, seed)))
    pol, Z, S, X, Y, st0, n_pr, rng = T.E15.Cwicz(None, k, w, np.random.default_rng([seed, 230]), "los"), [], [], [], [], w.obs, 0, None
    t0 = time.time()

    def obs():
        o = st0(); Z.append(w.obraz); S.append(np.r_[w.stan(), o, w.ost is None]); return o
    w.obs = obs; w.reset()
    while len(X) < n:
        r = pol.krok(); n_pr += 1
        if r is not None:
            X.append(r[0]); Y.append(r[1])
    f = OUT / "pilot" / f"zdjecia_{kam}_s{seed}.npz"
    np.savez_compressed(f, Z=np.array(Z[: 2 * n]), S=np.array(S[: 2 * n]), X=np.array(X), Y=np.array(Y))
    print(kam, "pchnięć", len(X), "prób", n_pr, "zdjęć", len(Z), "niewidocznych", w.brak, f"{time.time() - t0:.0f} s; czas symulacji {w.czas_sym / n_pr:.2f} s/pchnięcie")


def etykiety_wlasne(Z, kam):
    """Bez symulatora: pusty stół = mediana własnych zdjęć; przedmiot = to, co się od niego różni. Środek i oś z momentów maski na płaszczyźnie stołu."""
    t = W.tlo(Z).astype(np.float32); M, p, ok = [], [], []
    for x in Z:
        d = np.abs(cv2.GaussianBlur(x, (0, 0), 1).astype(np.float32) - t).sum(-1)
        m = W.najwieksza(cv2.morphologyEx((d > 60).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), 150)
        ok.append(m is not None and m.sum() < 0.15 * m.size)
        if not ok[-1]:
            continue
        yx = np.argwhere(m).astype(np.float32); s = cv2.perspectiveTransform(yx[None, :, ::-1], kam.H_kal)[0]
        C = np.cov((s - s.mean(0)).T); kt = 0.5 * np.arctan2(2 * C[0, 1], C[0, 0] - C[1, 1])
        h, w = m.shape
        p.append([yx[:, 1].mean() / (w - 1) * 2 - 1, yx[:, 0].mean() / (h - 1) * 2 - 1, np.cos(2 * kt), np.sin(2 * kt)])
        M.append(cv2.resize(m.astype(np.float32), W.MALY[::-1], interpolation=cv2.INTER_AREA) > 0.5)
    return np.array(M), np.array(p), np.array(ok)


def etykiety_geometrii(Z, kam, tlo):
    """Dla V3: nauczycielem jest klasyczna geometria (V1) na własnych zdjęciach z dzieciństwa; tylko odczyty, którym V1 ufa. Maska = rzut dopasowanego prostopadłościanu."""
    o, (h, w), M, p, ok = Wzrok("V1", kam, tlo), kam.rozm, [], [], []
    for x in Z:
        e = o(x); ok.append(e is not None and e["pewnosc"] > 0.9)
        if not ok[-1]:
            continue
        m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, np.round(o.geo._obrys(np.r_[e["x"], e["y"], e["kat"], e["half"]])).astype(np.int32), 1)
        M.append(cv2.resize(m.astype(np.float32), W.MALY[::-1], interpolation=cv2.INTER_AREA) > 0.5)
        q = kam.rzut_kal(np.array([e["x"], e["y"], 0.0])); p.append([q[0] / (w - 1) * 2 - 1, q[1] / (h - 1) * 2 - 1, np.cos(2 * e["kat"]), np.sin(2 * e["kat"])])
    return np.array(M), np.array(p), np.array(ok)


def etykiety_symulator(S, kam):
    """TYLKO V2N (ramię nadzorowane): prawdziwa poza → maska i środek."""
    M, p = [], []
    geo, (h, w) = W.Geometria(kam, PR.half), kam.rozm
    for s in S[:, :3]:
        m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, np.round(geo._obrys(np.r_[s, PR.half[:2]])).astype(np.int32), 1)
        M.append(cv2.resize(m.astype(np.float32), W.MALY[::-1], interpolation=cv2.INTER_AREA) > 0.5)
        q = kam.rzut_kal(np.array([s[0], s[1], 0.0]))
        p.append([q[0] / (w - 1) * 2 - 1, q[1] / (h - 1) * 2 - 1, np.cos(2 * s[2]), np.sin(2 * s[2])])
    return np.array(M), np.array(p)


def uczenie(kam, seed, n):
    d = np.load(OUT / "pilot" / f"zdjecia_{kam}_s{seed}.npz"); Z, S = d["Z"][: 2 * n], d["S"][: 2 * n]
    c = kamera(PR, kam)
    M, p, ok = etykiety_wlasne(Z, c)
    MN, pN = etykiety_symulator(S, c)
    MG, pG, okG = etykiety_geometrii(Z, c, puste(kam, seed))
    print(kam, "etykiet od geometrii", int(okG.sum()), "IoU %.2f" % np.mean([(a & b).sum() / max((a | b).sum(), 1) for a, b in zip(MG, MN[okG])]))
    iou = [(a & b).sum() / max((a | b).sum(), 1) for a, b in zip(M, MN[ok])]
    print(kam, "zdjęć", len(Z), "z własną etykietą", int(ok.sum()), "zgodność maski z prawdą (IoU, tylko do oceny) %.2f" % np.mean(iou))
    for nm, x, m, q in (("V2", Z[ok], M, p), ("V2N", Z, MN, pN), ("V3", Z[okG], MG, pG)):
        if (OUT / "pilot" / f"{nm}_{kam}_s{seed}.pt").exists():
            continue
        t0 = time.time(); s = W.ucz(x, m, q, seed, 1500, postep=lambda k, L: print("  ", nm, k, round(L, 3), flush=True))
        torch.save(s.state_dict(), OUT / "pilot" / f"{nm}_{kam}_s{seed}.pt")
        print("  ", nm, "nauka %.0f s, parametrów %d" % (time.time() - t0, sum(q_.numel() for q_ in s.parameters())))


def wczytaj_siec(nm, kam, seed):
    nm, s = "V3" if nm == "V3S" else nm, W.Siec(); s.load_state_dict(torch.load(OUT / "pilot" / f"{nm}_{kam}_s{seed}.pt")); return s.eval()


def ocena(kam, seed, n):
    """Błąd pozy na nieruchomych klockach w warunkach z dzieciństwa i nowych."""
    torch.set_num_threads(1)
    rng, o = np.random.default_rng([seed, 231]), {}
    L = [np.array([rng.uniform(-0.115, 0.115), rng.uniform(-0.245, -0.145), rng.uniform(-np.pi, np.pi)]) for _ in range(n)]
    t, sv2, sv2n = puste(kam, seed), wczytaj_siec("V2", kam, seed), wczytaj_siec("V2N", kam, seed)
    for nw, war in WAR.items():
        w = PP.Pchanie(PR, seed=seed, lata=False); c = kamera(PR, kam, war, seed + 1)
        Wz = {"V1": Wzrok("V1", c, t), "V2": Wzrok("V2", c, siec=sv2), "V2N": Wzrok("V2N", c, siec=sv2n), "V3": Wzrok("V3", c, siec=wczytaj_siec("V3", kam, seed))}
        E = {k: [] for k in Wz}
        for st in L:
            w.reset(st); x = c.zdjecie(w)
            for k, v in Wz.items():
                e = v(x); E[k].append([*blad(e, st), 0] if e else [np.nan, np.nan, 1])
        o[nw] = {k: dict(mm=float(np.nanmedian([q[0] for q in v])), mm_p90=float(np.nanquantile([q[0] for q in v], .9)), st=float(np.nanmedian([q[1] for q in v])), st_p90=float(np.nanquantile([q[1] for q in v], .9)), brak=float(np.mean([q[2] for q in v]))) if not all(q[2] for q in v) else dict(brak=1.0) for k, v in E.items()}
        print(f"{kam} {nw:20s}", " | ".join(f"{k} " + (f"{q['mm']:.1f} mm ({q['mm_p90']:.1f}) {q['st']:.1f}° ({q['st_p90']:.0f}) brak {100 * q['brak']:.0f}%" if "mm" in q else "brak 100%") for k, q in o[nw].items()), flush=True)
    (OUT / "pilot" / f"ocena_{kam}_s{seed}.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))


def krzywa(kam, seed, n):
    """Ile własnych pchnięć i ile klatek trzeba, żeby nauczyć się widzieć. Klatki dodatkowe: kolejne zdjęcia tej samej nieruchomej sceny. Nauczyciel: V1. Tyle samo kroków nauki zawsze."""
    d = np.load(OUT / "pilot" / f"zdjecia_{kam}_s{seed}.npz"); S, c, t = d["S"], kamera(PR, kam), puste(kam, seed); w = PP.Pchanie(PR, seed=seed, lata=False)
    f = OUT / "pilot" / f"krzywa_{kam}_s{seed}.json"; o = json.loads(f.read_text()) if f.exists() else {}
    for ip in (10, 50, 100, 250, 500, 1000):
        for kl in (2, 10):
            k = f"{ip}x{kl}"
            if k in o or 2 * ip > len(S):
                continue
            Z = list(d["Z"][: 2 * ip])
            for s_ in S[: 2 * ip] if kl > 2 else ():
                w.reset(np.array(s_[:3])); Z += [c.zdjecie(w) for _ in range(kl // 2 - 1)]
            M, p, ok = etykiety_geometrii(Z, c, t)
            t0 = time.time(); siec = W.ucz(np.array(Z)[ok], M, p, seed, 1500); tn = time.time() - t0
            o[k] = dict(interakcje=ip, klatki=len(Z), nauka_s=tn, wynik=ocen_wzrok(kam, seed, 40, {"V3": siec, "V3S": siec}, ("dzieciństwo", "ciepłe światło", "czerwony klocek", "szary klocek", "lampa z boku", "ciemny stół")))
            f.write_text(json.dumps(o, ensure_ascii=False)); print(k, "nauka %.0f s" % tn, {a: {b: (round(q.get("mm", -1), 1), round(q.get("st", -1), 1), q["brak"]) for b, q in v.items()} for a, v in o[k]["wynik"].items()}, flush=True)


def ocen_wzrok(kam, seed, n, sieci, warunki, tryby=None):
    rng, o = np.random.default_rng([seed, 238]), {}; t = puste(kam, seed)
    L = [np.array([rng.uniform(-0.115, 0.115), rng.uniform(-0.245, -0.145), rng.uniform(-np.pi, np.pi)]) for _ in range(n)]
    th = torch.get_num_threads(); torch.set_num_threads(1)
    for nw in warunki:
        w = PP.Pchanie(PR, seed=seed, lata=False); c = kamera(PR, kam, WAR[nw], seed + 1); Wz = {k: Wzrok(k, c, t, v) for k, v in sieci.items()}; E = {k: [] for k in Wz}
        for st in L:
            w.reset(st); x = c.zdjecie(w)
            for k, v in Wz.items():
                e = v(x); E[k].append(blad(e, st) if e else None)
        o[nw] = {k: dict(brak=float(np.mean([q is None for q in v])), **({} if all(q is None for q in v) else dict(mm=float(np.median([q[0] for q in v if q])), mm_p90=float(np.quantile([q[0] for q in v if q], .9)), st=float(np.median([q[1] for q in v if q])), dobrze=float(np.mean([q is not None and q[0] < 5 and (q[1] < 10 or nw == "walec") for q in v]))))) for k, v in E.items()}
    torch.set_num_threads(th)
    return o


def ocena2(kam, seed, n):
    """Uczeń a nauczyciel: V1, V3, V3S i V2N we wszystkich warunkach; „dobrze” = błąd < 5 mm i < 10°, brak odczytu liczy się jako błąd."""
    o = ocen_wzrok(kam, seed, n, {"V1": None, "V3": wczytaj_siec("V3", kam, seed), "V3S": wczytaj_siec("V3", kam, seed), "V2N": wczytaj_siec("V2N", kam, seed)}, WAR)
    (OUT / "pilot" / f"ocena2_{kam}_s{seed}.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    for k, v in o.items():
        print(f"{k:20s}", " | ".join(f"{a} dobrze {100 * q.get('dobrze', 0):.0f}% ({q.get('mm', -1):.1f} mm, {q.get('st', -1):.1f}°, brak {100 * q['brak']:.0f}%)" for a, q in v.items()), flush=True)


def czas(kam, seed, n=100):
    torch.set_num_threads(1)
    w = PP.Pchanie(PR, seed=seed, lata=False); c = kamera(PR, kam); s = wczytaj_siec("V2", kam, seed)
    Wz = {"V1": Wzrok("V1", c, puste(kam, seed)), "V2": Wzrok("V2", c, siec=s), "V3": Wzrok("V3", c, siec=wczytaj_siec("V3", kam, seed))}
    X, tr = [], []
    for _ in range(n):
        w.reset(); t0 = time.perf_counter(); X.append(c.zdjecie(w)); tr.append(time.perf_counter() - t0)
    o = {"renderowanie (nie dotyczy robota)": 1e3 * float(np.median(tr))}
    for k, v in Wz.items():
        t = []
        for x in X:
            t0 = time.perf_counter(); v(x); t.append(time.perf_counter() - t0)
        o[k] = 1e3 * float(np.median(t))
    o["pamięć sieci MB"] = sum(p.numel() for p in s.parameters()) * 4 / 1e6
    print(kam, {k: round(v, 2) for k, v in o.items()})
    (OUT / "pilot" / f"czas_{kam}.json").write_text(json.dumps(o, ensure_ascii=False))


# ---------------------------------------------------------------- całe życie z oczami
ZAKL = {"stałe warunki": lambda r: {}, "zmienne światło": lambda r: dict(jasnosc=float(r.uniform(0.5, 1.4)), kierunek=(float(r.uniform(-0.5, 0.5)), float(r.uniform(-0.2, 0.5))), barwa=tuple(r.uniform(0.8, 1.15, 3))),
        "przestawiana kamera": lambda r: dict(przes_mm=tuple(r.uniform(-4, 4, 3)), obrot_deg=tuple(r.uniform(-0.5, 0.5, 3)))}


def zycie_oczy(sc, seed, n, tryb, kam, zakl="stałe warunki", kat=None, samokal=False):
    """Jak G.zycie, ale robot dostaje obraz. Warunki obrazu zmieniają się między odcinkami tak jak świat, więc błąd oczu jest stały w odcinku. → X, Y [SK], U, S, błędy oczu [n, 3]"""
    f = (kat or OUT / "pilot") / f"zycie_{sc.split()[0]}_{n}_{tryb}_{kam}_{list(ZAKL).index(zakl)}{'_sk' if samokal else ''}_s{seed}.npz"
    if f.exists():
        d = np.load(f); return d["X"], d["Y"], d["U"], d["S"], d["E"]
    js, siec, tlo = list(G.SCEN).index(sc), None if tryb in ("V0", "V1") else wczytaj_siec(tryb, kam, 140), puste(kam, 140) if tryb != "V0" else None
    rng, X, Y, U, S, E, t, b, brak, kl = np.random.default_rng([seed, 221, js, n]), [], [], [], [], [], 0, 0, 0, 0
    while t < n:
        L = min(int(rng.integers(25, 56)), n - t); u = np.zeros(6); zm = list(G.SCEN[sc][t >= n // 2]); u[zm] = rng.uniform(-1, 1, len(zm))
        w, k = swiat(u, 1_000_000 + 1000 * (20 * seed + js) + b)
        if tryb != "V0":
            w.oczy(Wzrok(tryb, kamera(k, kam, ZAKL[zakl](np.random.default_rng([seed, 234, b])), b, w._droga), tlo, siec))
        if samokal:
            import src.learning.samokalibracja as SK_  # patrzy na własną końcówkę przed każdą serią; 0 pchnięć
            wz = globals().setdefault("_WZ", {}); wz.setdefault(kam, SK_.Wzorzec(kamera(PR, kam, droga=0.85), kam, swiat(np.zeros(6), 1)[0]))
            wz[kam].popraw(w.wzrok.kam, w)
        o, st0 = [], w.obs

        def obs():
            v = st0(); p = w.stan(); o.append([*((v - p)[:2] * 1e3), float(np.degrees(E9.roznica_kata(v[2], p[2], 2)))]); return v
        w.obs = obs
        x, y, _ = T.sesja(w, k, rng, L)
        X.append(x); Y.append(y / SK); U.append(np.tile(u, (L, 1))); S.append(np.full(L, b)); E.append(np.array(o)[-2 * L :][::2][:L]); t += L; b += 1
        brak += getattr(w, "brak", 0); kl += getattr(w, "klatek", 0)
    X, Y, U, S, E = map(np.concatenate, (X, Y, U, S, E))
    np.savez_compressed(f, X=X, Y=Y, U=U, S=S, E=E, brak=brak, klatek=kl)
    return X, Y, U, S, E


def integracja(sc, seed, n, tryb, kam, zakl, samokal=False):
    """Pilot: życie z oczami → ten sam CREATE co w E21 → liczba osi i błąd przewidywania na tych samych światach testowych (ocena w prawdziwych współrzędnych z szumem V0)."""
    torch.set_num_threads(1); import E21_rozwoj as R
    t0 = time.time(); X, Y, U, S, E = zycie_oczy(sc, seed, n, tryb, kam, zakl, samokal=samokal); tz = time.time() - t0
    T_ = G.Tworca(); R.zyj_create(X, Y, T_, n, G.KROK_T)
    test = G.testy(G.ZEST_SC[sc], seed); K0 = G.Osie(0); K0.ucz(G.Przeszlosc(X, Y))
    o = dict(sc=sc.split()[0], seed=seed, tryb=tryb, kam=kam, zakl=zakl, samokal=samokal, osi=T_.K, zdarzenia=T_.zdarz, blad=R.blad_testu(test, {"K0": K0, "CREATE": T_.mod}), oczy_mm=float(np.median(np.hypot(E[:, 0], E[:, 1]))), oczy_mm_p90=float(np.quantile(np.hypot(E[:, 0], E[:, 1]), .9)), oczy_st=float(np.median(np.abs(E[:, 2]))), zycie_s=tz)
    with open(OUT / "pilot" / "integracja.jsonl", "a") as f:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print(o, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["zdjecia", "uczenie", "ocena", "czas", "integracja", "krzywa", "ocena2"]); ap.add_argument("--kam", default="gora"); ap.add_argument("--seed", type=int, default=140); ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--sc", default="S1"); ap.add_argument("--tryb", default="V1"); ap.add_argument("--zakl", default="stałe warunki"); ap.add_argument("--samokal", action="store_true")
    a = ap.parse_args()
    if a.co == "integracja":
        integracja(next(q for q in G.SCEN if q.split()[0] == a.sc), a.seed, a.n, a.tryb, a.kam, a.zakl, a.samokal); sys.exit()
    globals()[a.co](a.kam, a.seed, a.n)
