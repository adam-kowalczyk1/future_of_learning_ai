"""E23, bieg główny (PREREG Iteracja 124 i Dopisek 1). Robot dostaje obraz RGB; 1000 własnych interakcji obejmuje pchnięcia, spojrzenia na własną końcówkę i 5 pchnięć rozpoznawczych.
  python scripts/E23_bieg.py zycie -P 4   → dzieciństwo z oczami, własne etykiety, CREATE (CPU)
  python scripts/E23_bieg.py siec         → sieci z własnych zdjęć (1 proces, GPU); czeka na życia
  python scripts/E23_bieg.py test -P 4    → odczyt w nowych warunkach, rozpoznanie zmian, całe próby (CPU); czeka na sieci
  python scripts/E23_bieg.py krzywa       → ile interakcji trzeba, żeby nauczyć się widzieć (1 proces)
Wznawialne: każda część ma własny plik, gotowe są pomijane."""
import argparse
import colorsys
import json
import os
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E23 as V  # noqa: E402
import E21_rozwoj as R  # noqa: E402
import E22_niepewnosc as N  # noqa: E402
import E23_zmiany as ZM  # noqa: E402
from E21 import *  # noqa: E402,F401,F403
from src.learning import samokalibracja as SK_  # noqa: E402

G, P, T, E9, W, K, PR = V.G, V.P, V.T, V.E9, V.W, V.K, V.PR
KAT, KAM = Path(os.environ.get("E23_KAT", V.OUT / "bieg")), "gora"
BUDZET, K_DIAG, SPOJRZEN = 1000, 5, 10
ZYCIA = {  # nazwa: (scenariusz, oczy, samokalibracja, kamera przestawiana)
    "S3 V0": ("S3", "V0", False, False), "S3 V0s": ("S3", "V0s", False, False), "S3 z": ("S3", "V1", True, False), "S3 bez": ("S3", "V1", False, False),
    "S1 z": ("S1", "V1", True, False), "S1 bez": ("S1", "V1", False, False), "S1 ruch z": ("S1", "V1", True, True), "S1 ruch bez": ("S1", "V1", False, True)}
RAM = {  # ramię: (oczy w teście, dzieciństwo, sieć)
    "V0": ("V0", "S3 V0", None), "V0s": ("V0s", "S3 V0s", None), "V1": ("V1", "S3 z", None), "V1s": ("V1s", "S3 z", None), "V2": ("V2", "S3 z", "V2"), "V3": ("V3", "S3 z", "V3"), "V3S": ("V3S", "S3 z", "V3"), "V2N": ("V2N", "S3 z", "V2N"),
    "V1 bez": ("V1", "S3 bez", None), "V3 bez": ("V3", "S3 bez", "V3 bez")}
SIECI = {"V3": ("S3 z", "G"), "V3 bez": ("S3 bez", "G"), "V2": ("S3 z", "W"), "V2N": ("S3 z", "N")}  # sieć: (życie, etykiety: geometria | własny ruch | symulator)
KOMORKI = {"D": list(RAM), "N": ["V1", "V1s", "V2", "V3", "V3S", "V2N", "V1 bez", "V3 bez"], "K": ["V1", "V3", "V1 bez", "V3 bez"]}
N_SW, N_SW_DUZO, DUZO = 8, 24, {("D", "V0"), ("D", "V3")}  # główne porównanie W1 ma trzy razy więcej prób


def plik(seed, nm, r="npz"):
    return KAT / f"s{seed}" / f"{nm.replace(' ', '_')}.{r}"


def zapisz_json(f, d):
    f.parent.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(d, ensure_ascii=False, default=lambda v: v.item() if hasattr(v, "item") else list(v))); os.replace(str(f) + ".tmp", f)


def wyglad(r, co):
    """Nowy wygląd. co: zbiór spośród barwa, światło, kształt, kamera. → (warunki kamery, kształt klocka)"""
    w, ks, hsv = {}, "box", lambda h, s, v: tuple(colorsys.hsv_to_rgb(h, s, v))
    if "światło" in co:
        w.update(jasnosc=r.uniform(0.45, 1.5), kierunek=tuple(r.uniform(-0.5, 0.5, 2)), barwa=tuple(r.uniform(0.65, 1.15, 3)))
    if "barwa" in co:
        w.update(klocek_rgb=hsv(r.uniform(), r.uniform(), r.uniform(0.2, 0.85)), stol_rgb=hsv(r.uniform(), r.uniform(0, 0.3), r.uniform(0.35, 0.85)), faktura=bool(r.random() < 0.5), polysk=float(r.uniform()))
    if "kształt" in co:
        ks = str(r.choice(["box", "owal"])) if len(co) > 1 else str(r.choice(["owal", "trojkat", "szesciokat"]))
    if "kamera" in co:
        w.update(przes_mm=tuple(r.uniform(-4, 4, 3)), obrot_deg=tuple(r.uniform(-0.5, 0.5, 3)))
    return w, ks


ZEST = {"D": (), "N": ("światło", "barwa", "kształt"), "barwa": ("barwa",), "światło": ("światło",), "kształt": ("kształt",), "K": ("kamera",)}


def etykieta(e, kam):
    """Odczyt geometrii → maska (rzut dopasowanej bryły) i poza na obrazie, jak w V.etykiety_geometrii."""
    h, w = kam.rozm; m = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(m, np.round(W.Geometria(kam, PR.half)._obrys(np.r_[e["x"], e["y"], e["kat"], e["half"]])).astype(np.int32), 1)
    q = kam.rzut_kal(np.array([e["x"], e["y"], 0.0]))
    return cv2.resize(m.astype(np.float32), W.MALY[::-1], interpolation=cv2.INTER_AREA) > 0.5, [q[0] / (w - 1) * 2 - 1, q[1] / (h - 1) * 2 - 1, np.cos(2 * e["kat"]), np.sin(2 * e["kat"])]


def ucz_create(X, Y):
    """Nauka CREATE jak w E21 (co 50), z ostatnią nauką na wszystkich pchnięciach."""
    T_, E, n = G.Tworca(), np.full(len(X), np.nan), len(X)
    for t in (L := [*range(G.T0, n, G.KROK_T), n]):
        P_ = G.Przeszlosc(X[:t], Y[:t]); T_.ucz(P_)
        if t < n:
            z = min(L[L.index(t) + 1], n); sk = float(np.nanmean(E[G.T0:t])) if t > G.T0 else float(G.blad(P_.e0).mean())
            E[t:z] = T_.przezyj(t, X[t:z], Y[t:z], sk)[0]
    return T_


def zycie(a):
    seed, nm = a
    torch.set_num_threads(1); cv2.setNumThreads(1)
    f, g = plik(seed, nm), plik(seed, nm, "pkl")
    if f.exists() and g.exists():
        return f"{seed} {nm} (było)"
    t0, (sc, tryb, sk, ruch) = time.time(), ZYCIA[nm]
    foto, tlo = nm in ("S3 z", "S3 bez"), V.puste(KAM, seed) if tryb == "V1" else None
    zm, js = ([G.TX, G.DR] if sc == "S3" else []), int(sc[1])
    X, Y, S, E, Z, U, ET, kal, wyg = [], [], [], [], [], [], [], [], []
    ile, b = BUDZET - K_DIAG - (SPOJRZEN if sk else 0), 0  # ostatnie interakcje czekają na nowy świat
    zuzyte = 0
    if sk:
        wz = SK_.Wzorzec(V.kamera(PR, KAM, None, seed, droga=0.85), KAM, V.swiat(np.zeros(6), 1)[0]); zuzyte += SPOJRZEN
    while zuzyte < ile:
        r = np.random.default_rng([seed, 250, js, b])
        L, u = int(r.integers(25, 56)), np.zeros(6); u[zm] = r.uniform(-1, 1, len(zm))
        L = min(L, ile - zuzyte - (SPOJRZEN if sk else 0))
        if L < 1:
            break
        w, k = V.swiat(u, 1_100_000_000 + 10_000 * seed + 1000 * js + b)
        if tryb == "V0s":
            w.stala = w.sigma * np.random.default_rng([seed, 251, b]).standard_normal(3)
        if tryb == "V1":
            war, _ = wyglad(np.random.default_rng([seed, 252, b]), ("kamera",) if ruch else ())
            w.oczy(V.Wzrok("V1", V.kamera(k, KAM, war, 1000 * seed + b, w._droga), tlo))
            if sk:
                q = wz.popraw(w.wzrok.kam, w); zuzyte += SPOJRZEN
                kal.append(None if q is None else dict(mapa_mm=ZM.miara_kam(wz_kam(wz, w.wzrok.kam), q), naped=q["naped"], reszta_px=q["reszta_px"], pozycji=q["pozycji"]))
        st0, o = w.obs, []

        def obs():
            v, p = st0(), w.stan(); o.append([*((v - p)[:2] * 1e3), float(np.degrees(E9.roznica_kata(v[2], p[2], 2)))])
            if tryb == "V1" and w.ost is not None:
                wyg.append([*w.ost["half"], *ZM.W_barwa(w.obraz, w.ost["maska"])])
            if foto:
                Z.append(w.obraz); S.append(w.stan()); ET.append(etykieta(w.ost, w.wzrok.kam) if w.ost is not None and w.ost["pewnosc"] > 0.9 else None)
            return v
        w.obs = obs
        x, y, _ = T.sesja(w, k, np.random.default_rng([seed, 253, js, b]), L)
        X.append(x); Y.append(y / V.SK); U.append(np.tile(u, (L, 1))); E += o; zuzyte += L; b += 1
    X, Y, U = map(np.concatenate, (X, Y, U))
    d = dict(X=X, Y=Y, U=U, E=np.array(E), zuzyte=zuzyte + K_DIAG + (SPOJRZEN if sk else 0), serii=b, wyg=np.array(wyg))
    par = None
    if foto:
        kam = V.kamera(PR, KAM); ok = np.array([e is not None for e in ET]); MG, pG = np.array([e[0] for e in ET if e]), np.array([e[1] for e in ET if e])
        MN, pN = V.etykiety_symulator(np.array(S), kam)
        i = np.flatnonzero(ok); par = W.dostroj([Z[j] for j in i], MG, tlo, kam.maska_ramienia(), seed)
        d.update(Z=np.stack([cv2.resize(z, W.MALY[::-1], interpolation=cv2.INTER_AREA) for z in Z]), S=np.array(S), okG=ok, MG=np.packbits(MG), pG=pG, MN=np.packbits(MN), pN=pN, tlo=tlo)
    T_ = ucz_create(X, Y)
    f.parent.mkdir(parents=True, exist_ok=True)
    pickle.dump(dict(mod=T_.mod, K=T_.K, zdarz=T_.zdarz, kal=kal, par=par, pchniec=len(X), zuzyte=d["zuzyte"], czas_s=time.time() - t0), open(str(g) + ".tmp", "wb")); os.replace(str(g) + ".tmp", g)
    np.savez_compressed(str(f)[:-4] + ".tmp.npz", **d); os.replace(str(f)[:-4] + ".tmp.npz", f)
    return f"{seed} {nm}: pchnięć {len(X)}, interakcji {d['zuzyte']}, osi {T_.K}, {time.time() - t0:.0f} s"


def wz_kam(wz, kam):
    """Kamera z kalibracją z montażu, do policzenia, o ile przesunęła się mapa stołu."""
    c = object.__new__(K.Kamera); c.__dict__.update(kam.__dict__); c.kal = wz.kal0
    q = np.array([[x, y, 0.0] for x in (-0.1, 0.1) for y in (-0.24, -0.15)]); c.H_kal = cv2.findHomography(c.rzut_kal(q), q[:, :2])[0]
    return c


# ---------------------------------------------------------------- sieci (GPU)
def etykiety_ruchu(Z, kam, blok=20):
    """V2: przedmiot = to, co różni się od mediany ok. 60 sąsiednich zdjęć (globalna mediana brała cień własnego ramienia za klocek, gdy napęd słabł). Z [n, 120, 160, 3], bez symulatora."""
    M, p, ok = [], [], []
    for i in range(0, len(Z), blok):
        t = np.median(Z[max(0, i - blok) : i + 2 * blok], 0).astype(np.float32)
        for x in Z[i : i + blok]:
            d = np.abs(cv2.GaussianBlur(x, (0, 0), 0.6).astype(np.float32) - t).sum(-1)
            m = W.najwieksza(cv2.morphologyEx((d > 60).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), 40)
            ok.append(m is not None and m.sum() < 0.15 * m.size)
            if not ok[-1]:
                continue
            yx = np.argwhere(m).astype(np.float32) * 2 + 0.5; q = cv2.perspectiveTransform(yx[None, :, ::-1], kam.H_kal)[0]
            C = np.cov((q - q.mean(0)).T); kt, (h, w) = 0.5 * np.arctan2(2 * C[0, 1], C[0, 0] - C[1, 1]), kam.rozm
            M.append(m.astype(bool)); p.append([yx[:, 1].mean() / (w - 1) * 2 - 1, yx[:, 0].mean() / (h - 1) * 2 - 1, np.cos(2 * kt), np.sin(2 * kt)])
    return np.array(M), np.array(p), np.array(ok)


def dane_sieci(d, co):
    n = lambda M, ile: np.unpackbits(d[M])[: ile * W.MALY[0] * W.MALY[1]].reshape(ile, *W.MALY).astype(bool)
    if co == "N":
        return d["Z"], n("MN", len(d["Z"])), d["pN"]
    if co == "W":
        M, p, ok = etykiety_ruchu(d["Z"], V.kamera(PR, KAM)); return d["Z"][ok], M, p
    ok = d["ok" + co]
    return d["Z"][ok], n("M" + co, int(ok.sum())), d["p" + co]


def siec(seed, nm):
    f = plik(seed, "siec_" + nm, "pt")
    if f.exists():
        return
    zyc, co = SIECI[nm]
    Z, M, p = dane_sieci(np.load(plik(seed, zyc)), co); t0 = time.time()
    s = W.ucz(Z, M, p, seed, 1500)
    torch.save(s.state_dict(), str(f) + ".tmp"); os.replace(str(f) + ".tmp", f)
    zapisz_json(plik(seed, "siec_" + nm, "json"), dict(zdjec=len(Z), nauka_s=time.time() - t0))
    print(f"{time.strftime('%H:%M:%S')} sieć {seed} {nm}: zdjęć {len(Z)}, {time.time() - t0:.0f} s", flush=True)


def wczytaj_siec(seed, nm):
    s = W.Siec(); s.load_state_dict(torch.load(plik(seed, "siec_" + nm, "pt"))); return s.eval()


def oczy(tryb, kam, tlo, sieci, nsiec, par):
    if tryb == "V1s":
        return V.Wzrok("V1", kam, tlo, par=par)
    return V.Wzrok(tryb, kam, tlo, sieci.get(nsiec))


# ---------------------------------------------------------------- testy
def odczyt(seed, sieci, par, tlo, zest=ZEST, n_war=20, ram=("V1", "V1s", "V2", "V3", "V3S", "V2N")):
    """Błąd odczytu nieruchomego klocka. Każde warunki: 3 położenia. Wszyscy oglądają te same zdjęcia."""
    o = []
    for iz, (nz, co) in enumerate(zest.items()):
        for i in range(2 * n_war if nz == "N" else n_war):
            r = np.random.default_rng([seed, 254, iz, i]); war, ks = wyglad(r, co)
            k = V.dataclasses.replace(PR, ksztalt=ks); w = V.PP.Pchanie(k, seed=seed, lata=False); c = V.kamera(k, KAM, war, 500 + i)
            Wz = {a: oczy(RAM[a][0], c, tlo, sieci, RAM[a][2], par) for a in ram}
            for _ in range(3):
                st = np.array([r.uniform(-0.115, 0.115), r.uniform(-0.245, -0.145), r.uniform(-np.pi, np.pi)]); w.reset(st); x = c.zdjecie(w)
                o.append(dict(zest=nz, warunki=i, ksztalt=ks, **{k_: (np.round(v_, 3).tolist() if isinstance(v_, tuple) else v_) for k_, v_ in war.items()}, blad={a: (None if (e := z(x)) is None else np.round(V.blad(e, st), 3).tolist()) for a, z in Wz.items()}))
    return o


def zmiany(seed, n=2):
    """Co się zmieniło? Progi wyłącznie z własnego dzieciństwa (życie S1 z samokalibracją). 10 spojrzeń i 10 pchnięć."""
    d, q0 = np.load(plik(seed, "S1 z")), pickle.load(open(plik(seed, "S1 z", "pkl"), "rb"))
    X, Y, tlo, ile = d["X"], d["Y"], V.puste(KAM, seed), 10
    m = G.Osie(0); m.ucz(G.Przeszlosc(X, Y)); S = N.Samowiedza(m, X, Y); ez = S.e / m.P.sk
    prog = np.quantile([ZM.stat(ez[i : i + ile], X[i : i + ile]) for i in range(0, len(X) - ile, ile)], 0.975, 0)
    w0, _ = V.swiat(np.zeros(6), 1); c0 = V.kamera(PR, KAM, None, seed, droga=w0._droga); wz = SK_.Wzorzec(c0, KAM, w0)
    Kq = np.array([[q["mapa_mm"], abs(q["naped"]), q["reszta_px"]] for q in q0["kal"] if q])
    pk = np.maximum(np.quantile(Kq, 0.975, 0) * 2, [0.5, 0.02, 0.15])
    D = d["wyg"][:60]; mD = np.median(D, 0); sD = np.maximum(1.5 * np.abs(D - mD).mean(0), [3e-4, 3e-4, 0.02, 0.02])
    out, WAR = [], [*ZM.WARUNKI, ("zgięty chwytak",), ("zero serwa",)]
    for iw, war in enumerate(WAR):
        for r in range(n):
            g, u, wk, ks = np.random.default_rng([seed, 255, iw, r]), np.zeros(6), {}, {}
            if "kamera" in war:
                wk.update(przes_mm=tuple(g.uniform(2, 5, 3) * g.choice([-1, 1], 3)), obrot_deg=tuple(g.uniform(0.2, 0.6, 3) * g.choice([-1, 1], 3)))
            if "ramię" in war:
                u[G.DR] = g.choice([-1, 1]) * g.uniform(0.4, 1.0)
            if "fizyka" in war:
                a = g.uniform(0, 6.283); u[0], u[1] = 0.8 * np.cos(a), 0.8 * np.sin(a)
            if "przedmiot" in war:
                u[G.DL] = g.choice([-1, 1]) * g.uniform(0.6, 1)
            if "zgięty chwytak" in war:
                a, o_ = np.radians(g.uniform(2, 4)), g.normal(size=3); o_ /= np.linalg.norm(o_); ks["zgiecie"] = np.r_[np.cos(a / 2), np.sin(a / 2) * o_]
            if "zero serwa" in war:
                ks["zero"] = np.r_[np.radians(g.choice([-1, 1]) * g.uniform(1, 2.5)), np.zeros(4)]
            w, k = V.swiat(u, 1_200_000_000 + 1000 * seed + 10 * iw + r); w.reset(); c = V.kamera(k, KAM, wk, 900 + r, w._droga); c.zepsuj(**ks); w.zepsuj(**ks); w.oczy(V.Wzrok("V1", c, tlo))
            q, fl, o = wz.popraw(c, w), dict.fromkeys(ZM.RODZ, False), dict(zmiana=list(war), seed=seed)
            if q is not None:
                o["pomiar"] = [ZM.miara_kam(c0, q), q["naped"], q["reszta_px"]]; fl["kamera"], fl["ramię"] = o["pomiar"][0] > pk[0], abs(q["naped"]) > pk[1]
                if fl["ramię"]:
                    w.skala_polecen = 1 / (1 + q["naped"])
            o["nie_wiem"] = bool(q is None or q["reszta_px"] > pk[2])
            E, XX, pol, P_, pr = [], [], T.E15.Cwicz(None, k, w, g, "los"), [], 0
            while len(E) < ile and pr < 40:
                y = pol.krok(); pr += 1
                if w.ost is not None:
                    P_.append([*w.ost["half"], *ZM.W_barwa(w.obraz, w.ost["maska"])])
                if y is not None:
                    XX.append(y[0]); E.append((y[1] / V.SK - m.baza(y[0][None])[0]) / m.P.sk)
            fl["przedmiot"] = bool(not P_ or (np.abs(np.median(P_, 0) - mD) > 4 * sD).any())
            fl["fizyka"] = bool(len(E) < ile or (ZM.stat(np.array(E), np.array(XX)) > prog).any())
            o.update(wniosek={a: bool(b) for a, b in fl.items()}, brak=w.brak, klatek=w.klatek); out.append(o)
    return dict(progi=dict(fizyka=prog.tolist(), samokalibracja=pk.tolist()), wyniki=out)


def rozpoznaj(w, kl, rob, rng):
    """5 losowych pchnięć rozpoznawczych. Nie więcej niż 5 wykonanych poleceń, także gdy robot nie widzi klocka (T.sesja próbowałaby bez końca)."""
    w.reset(); pol, n0 = T.E15.Cwicz(None, kl, w, rng, "los"), w.proby
    for _ in range(4 * K_DIAG):
        r = pol.krok()
        if r is not None:
            rob.obserwuj(*r)
        if w.proby - n0 >= K_DIAG:
            break


def proba(ram, kom, seed, j, iz, w, kl, rob, zapis=None):
    s_ = [seed, 257, j, iz]; zad = P.ZADANIA[iz]
    cel = N.Z.zadanie(zad, np.random.default_rng(s_), kl.half); rob.reset()
    w.rng = np.random.default_rng([*s_, 1])
    if hasattr(w, "wzrok"):
        w.brak = w.klatek = 0; w.oczy_s = 0.0; w.ost = None; w.widzi = np.array([0.0, -0.195, 0.0])
    rozpoznaj(w, kl, rob, np.random.default_rng([*s_, 2]))
    if hasattr(w, "wzrok"):  # planista zna tylko obrys, który robot zobaczył
        cel.half = np.clip(w.ost["half"], 0.008, 0.045) if w.ost is not None else np.array(PR.half[:2])
    w.rng = np.random.default_rng([*s_, 3])
    cm = zapis(w, rob, cel) if zapis else None
    wy = P.proba("CREATE", rob, w, cel, np.random.default_rng([*s_, 4]), 4)
    o = dict(komorka=kom, ram=ram, swiat=j, zadanie=zad, **wy)
    if hasattr(w, "wzrok"):
        o.update(brak=w.brak, klatek=w.klatek, oczy_ms=1e3 * w.oczy_s / max(w.klatek, 1))
    if cm:
        cm(o)
    return o


def robot(seed, ram, sieci, par, tlo, kom, j, mod, wz):
    """Nowy świat: fizyka jak w S3, wygląd według komórki; przy samokalibracji jedno dopasowanie (10 spojrzeń) na świat."""
    u = np.zeros(6); u[[G.TX, G.DR]] = np.random.default_rng([seed, 256, j]).uniform(-1, 1, 2)
    war, ks = wyglad(np.random.default_rng([seed, 258, j]), ZEST[kom])
    w, kl = V.swiat(u, 1_300_000_000 + 1000 * seed + j, ks); t, zyc, ns = RAM[ram]
    if t == "V0s":
        w.stala = w.sigma * np.random.default_rng([seed, 259, j]).standard_normal(3)
    elif t != "V0":
        c = V.kamera(kl, KAM, war, 700 + j, w._droga); o = oczy(t, c, tlo, sieci, ns, par); w.oczy(o)
        if zyc.endswith(" z"):
            w.reset(); wz.popraw(c, w)
    return w, kl, N.Robot(mod[zyc]), dict(u=u[[G.TX, G.DR]].tolist(), ksztalt=ks, **{k: np.round(v, 3).tolist() if isinstance(v, tuple) else v for k, v in war.items()})


def test(seed):
    torch.set_num_threads(1); cv2.setNumThreads(1)
    while not all(plik(seed, "siec_" + s, "pt").exists() for s in SIECI):
        time.sleep(20)
    t0, tlo = time.time(), V.puste(KAM, seed)
    zyc = {z: pickle.load(open(plik(seed, z, "pkl"), "rb")) for z in ZYCIA}; sieci, par = {s: wczytaj_siec(seed, s) for s in SIECI}, zyc["S3 z"]["par"][1]
    for nm, fun in (("odczyt", lambda: odczyt(seed, sieci, par, tlo)), ("zmiany", lambda: zmiany(seed))):
        if not plik(seed, nm, "json").exists():
            zapisz_json(plik(seed, nm, "json"), fun())
    mod = {z: q["mod"] for z, q in zyc.items()}; wz = SK_.Wzorzec(V.kamera(PR, KAM, None, seed, droga=0.85), KAM, V.swiat(np.zeros(6), 1)[0])
    if not plik(seed, "przewidywanie", "json").exists():  # ta sama miara co w E21: 12 niewidzianych światów, prawdziwe współrzędne z szumem V0
        import E21 as G1
        zapisz_json(plik(seed, "przewidywanie", "json"), {z: dict(K=q["K"], zdarz=q["zdarz"], pchniec=q["pchniec"], blad=R.blad_testu(G1.testy("dwie" if z.startswith("S3") else "stały", seed), {"CREATE": q["mod"]})["CREATE"]) for z, q in zyc.items()})
    for kom, L in KOMORKI.items():
        for ram in L:
            f = plik(seed, f"proby_{kom}_{ram}", "json")
            if f.exists():
                continue
            o, t1 = [], time.time()
            for j in range(N_SW_DUZO if (kom, ram) in DUZO else N_SW):
                w, kl, rob, op = robot(seed, ram, sieci, par, tlo, kom, j, mod, wz)
                for iz in range(len(P.ZADANIA)):
                    o.append(dict(proba(ram, kom, seed, j, iz, w, kl, rob), **({"warunki": op} if iz == 0 else {})))
            zapisz_json(f, dict(seed=seed, czas_s=time.time() - t1, wyniki=o))
    zapisz_json(plik(seed, "gotowe", "json"), dict(czas_s=time.time() - t0))
    return f"test {seed}: {time.time() - t0:.0f} s"


def krzywa(seed):
    d = np.load(plik(seed, "S3 bez")); n = int(d["okG"].sum()); ok = np.cumsum(d["okG"]) - 1
    M = np.unpackbits(d["MG"])[: n * W.MALY[0] * W.MALY[1]].reshape(n, *W.MALY).astype(bool); tlo, c, w = d["tlo"], V.kamera(PR, KAM, None, seed), V.PP.Pchanie(PR, seed=seed, lata=False); o1 = V.Wzrok("V1", c, tlo)
    par = pickle.load(open(plik(seed, "S3 z", "pkl"), "rb"))["par"][1]
    for ip in (10, 50, 100, 250, 500, 990):
        for kl in (2, 10):
            f = plik(seed, f"krzywa_{ip}x{kl}", "json")
            if f.exists():
                continue
            i = [j for j in range(min(2 * ip, len(d["Z"]))) if d["okG"][j]]; Z, m, p = list(d["Z"][i]), [M[ok[j]] for j in i], [d["pG"][ok[j]] for j in i]
            for s in d["S"][: 2 * ip] if kl > 2 else ():  # dodatkowe klatki tej samej nieruchomej sceny
                w.reset(s)
                for _ in range(kl // 2 - 1):
                    x = c.zdjecie(w); e = o1(x)
                    if e is not None and e["pewnosc"] > 0.9:
                        a, b = etykieta(e, c); Z.append(cv2.resize(x, W.MALY[::-1], interpolation=cv2.INTER_AREA)); m.append(a); p.append(b)
            t0 = time.time(); s = W.ucz(np.array(Z), np.array(m), np.array(p), seed, 1500); tn = time.time() - t0; torch.set_num_threads(1)
            zapisz_json(f, dict(interakcje=ip, klatki=len(Z), nauka_s=tn, odczyt=odczyt(seed, {"V3": s}, par, tlo, {k: ZEST[k] for k in ("D", "N")}, 10, ("V3", "V3S"))))
            print(f"{time.strftime('%H:%M:%S')} krzywa {seed} {ip}x{kl}: {len(Z)} zdjęć, {tn:.0f} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["zycie", "siec", "test", "krzywa"]); ap.add_argument("-P", type=int, default=4); ap.add_argument("--ziarna", default="540-563"); ap.add_argument("--kat")
    a = ap.parse_args(); KAT = Path(a.kat) if a.kat else KAT; os.environ["E23_KAT"] = str(KAT); z0, z1 = map(int, a.ziarna.split("-")); Z_, t0 = range(z0, z1 + 1), time.time()
    if a.co == "siec":
        for s in Z_:
            for nm, (zyc, _) in SIECI.items():
                while not plik(s, zyc).exists():
                    time.sleep(10)
                siec(s, nm)
    elif a.co == "krzywa":
        for s in Z_:
            krzywa(s)
    else:
        L = [(s, z) for s in Z_ for z in sorted(ZYCIA, key=lambda z: z not in ("S3 z", "S3 bez"))] if a.co == "zycie" else list(Z_)
        if a.co == "zycie":
            L.sort(key=lambda q: q[1] not in ("S3 z", "S3 bez"))  # najpierw życia potrzebne sieciom
        with Pool(5 if a.co == "test" and a.P > 1 else min(a.P, 5)) as p:  # testy ruszają, gdy GPU skończyło sieci, więc wolno 5
            for i, f in enumerate(p.imap_unordered(globals()[a.co], L, chunksize=1), 1):
                print(f"{time.strftime('%H:%M:%S')} E23 {a.co} {i}/{len(L)} {f}, {time.time() - t0:.0f} s", flush=True)
