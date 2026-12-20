"""E28-A (prerejestracja E28_PREREGISTRATION.md, część E): kontrolowalność (K) i przynależność do ciała (B), osobno. H6a–H6g.
UCZEŃ (funkcje `dziecinstwo`, `statystyki`, `mapy`) widzi tylko obserwacje interfejsu: RGB, enkodery, komendy, czas.
EKSPERYMENTATOR (`ocena`) ma osobne łącze: maski segmentacji, cienie wł./wył., teleport pozy — tylko do oceny.
  python e28a.py ZIARNA [--synchron komenda|enkoder] [--ruchy 400]"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R))
from src.sim.so101_zmysly import Swiat  # noqa: E402
sys.path.insert(0, str(R / "experiments/E28"))
from kontrole_e28b import lookat  # noqa: E402
import mujoco  # noqa: E402  (tylko strona eksperymentatora: ustawienie kamery w scenie)

OUT = R / "logs/E28/e28a"
LATA = 8  # łata 8×8 px
ZDARZENIE_CO = 50
FPS, PO = 100, 50  # dopisek 2c: kamera 100 kl./s (rząd docelowej OV9281, ok. 80 kl./s; przy 100 krok fizyki zostaje 5 ms), klatka końcowa po 0,5 s = 50 okresów


# ---------- UCZEŃ ----------
def dziecinstwo(z, swiat_zdarzenie, n, seed, oko=None):
    """Małe ruchy 1–2 kanałów o ±(0,01–0,03); trzy klatki: przed, przejściowa (po 1–4 okresach, losowo), po 0,5 s. Co 50 ruchów zdarzenie świata (lampa)."""
    r = np.random.default_rng([seed, 5]); o = z.krok(z.obserwuj()["komenda"], PO); a0 = o["komenda"].copy(); a = a0.copy(); D = dict(I0=[], I1=[], I2=[], e0=[], e1=[], e2=[], da=[], Iw0=[], Iw1=[])
    for k in range(n):
        if k and k % ZDARZENIE_CO == 0:  # zdarzenie świata: uczeń tylko patrzy
            D["Iw0"].append(z.obserwuj()["rgb"][0]); swiat_zdarzenie(r); D["Iw1"].append(z.krok(a, 1)["rgb"][0])
            z.krok(a, PO - 1)
        if oko is not None and k % 10 == 0:
            oko()  # eksperymentator: zapis, gdzie bywa ramię i jego cień (tylko W-A2); uczniowi nic nie zwraca
        o0 = z.obserwuj(); j = r.choice(6, r.integers(1, 3), replace=False); da = np.zeros(6); da[j] = r.choice([-1, 1], len(j)) * r.uniform(0.02, 0.05, len(j))  # dopisek 1
        a = np.clip(a + da, a0 - 0.3, a0 + 0.3); da = a - o0["komenda"]; t1 = 1  # dopisek 2b: klatka przejściowa po 1 okresie (jak w części E); 2–4 okresy dawały rozjazd stanu tylko 1,2 szumu
        o1 = z.krok(a, t1); o2 = z.krok(a, PO - t1)
        for q, v in (("I0", o0["rgb"][0]), ("I1", o1["rgb"][0]), ("I2", o2["rgb"][0]), ("e0", o0["enkodery"]), ("e1", o1["enkodery"]), ("e2", o2["enkodery"]), ("da", da)):
            D[q].append(v)
    return {q: np.array(v) for q, v in D.items()}


def _szary(I):
    return cv2.cvtColor(I, cv2.COLOR_RGB2GRAY)


DIS = None


def przeplyw(A, B):
    global DIS
    if DIS is None:
        DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); DIS.setUseSpatialPropagation(False); DIS.setVariationalRefinementIterations(0)  # dopisek 1
    return DIS.calc(_szary(A), _szary(B), None)


def _laty(X):
    """[H, W, c] → [H/8, W/8, c] średnie w łatach."""
    H, W = X.shape[:2]; return X[: H // LATA * LATA, : W // LATA * LATA].reshape(H // LATA, LATA, W // LATA, LATA, -1).mean((1, 3))


GABOR = None


def gabor(I):
    """Zespolone odpowiedzi Gabora: 3 skale × 4 orientacje → [H, W, 12] complex."""
    global GABOR
    if GABOR is None:
        GABOR = []
        for lam in (4.0, 8.0, 16.0):
            for th in np.arange(4) * np.pi / 4:
                k = int(2 * lam) | 1; re = cv2.getGaborKernel((k, k), 0.56 * lam, th, lam, 1.0, 0); im = cv2.getGaborKernel((k, k), 0.56 * lam, th, lam, 1.0, np.pi / 2)
                GABOR.append((re - re.mean(), im))
    g = _szary(I).astype(np.float32); return np.stack([cv2.filter2D(g, -1, re) + 1j * cv2.filter2D(g, -1, im) for re, im in GABOR], -1)


def r2(Y, X):
    """R² regresji Y [n, p, d] na X [n, k] (z wyrazem wolnym), osobno dla każdej łaty p; suma po d."""
    Xc = np.c_[np.ones(len(X)), X]; B = np.linalg.lstsq(Xc, Y.reshape(len(Y), -1), rcond=None)[0]; res = Y.reshape(len(Y), -1) - Xc @ B
    res = res.reshape(Y.shape); tot = ((Y - Y.mean(0)) ** 2).sum((0, 2))
    zyw = tot > 1e-8 * tot.max()  # dopisek 2: zero numeryczne (≈1e-27 w float32) to też brak zmienności
    return np.where(tot > 1e-3 * np.median(tot[zyw]) if np.any(zyw) else False, 1 - (res ** 2).sum((0, 2)) / np.maximum(tot, 1e-12), 0.0)  # łata bez zmienności: R² = 0 (poprawka po pilocie 198)


def statystyki(D, seed):
    n = len(D["da"]); fl2, fl1, fa = [], [], []
    for i in range(n):
        fl2.append(_laty(przeplyw(D["I0"][i], D["I2"][i]))); fl1.append(_laty(przeplyw(D["I0"][i], D["I1"][i])))
        g0, g2 = gabor(D["I0"][i]), gabor(D["I2"][i]); w = np.abs(g0) * np.abs(g2)
        fa.append(np.angle(_laty(g2 * np.conj(g0) / (w + 1e-6) * w)))  # faza zmiany, ważona amplitudą
    fl2, fl1, fa = np.array(fl2), np.array(fl1), np.array(fa); P = fl2.shape[1] * fl2.shape[2]; sh = fl2.shape[1:3]
    f = lambda Y: Y.reshape(n, P, -1)
    r = np.random.default_rng([seed, 6]); dap = D["da"][r.permutation(n)]
    de1 = D["e1"] - D["e0"]
    S = dict(k_faza=r2(f(fa), D["da"]), k_przeplyw=r2(f(fl2), D["da"]), k_faza_pomieszane=r2(f(fa), dap), k_przeplyw_pomieszane=r2(f(fl2), dap),
             sigma=r2(f(fl1), de1) - r2(f(fl1), D["da"]))
    nw = [1 - _ncc_laty(a, b) for a, b in zip(D["Iw0"], D["Iw1"])]; S["k_swiat"] = np.mean(nw, 0).reshape(-1) if nw else np.zeros(P)
    return {k: v.reshape(sh) for k, v in S.items()}


def _ncc_laty(A, B):
    a, b = _szary(A).astype(float), _szary(B).astype(float); H, W = a.shape; h, w = H // LATA, W // LATA
    a = a[: h * LATA, : w * LATA].reshape(h, LATA, w, LATA).transpose(0, 2, 1, 3).reshape(h, w, -1); b = b[: h * LATA, : w * LATA].reshape(h, LATA, w, LATA).transpose(0, 2, 1, 3).reshape(h, w, -1)
    a = a - a.mean(-1, keepdims=True); b = b - b.mean(-1, keepdims=True); s = np.sqrt((a ** 2).sum(-1) * (b ** 2).sum(-1))
    return np.where(s > 25 * LATA * LATA, (a * b).sum(-1) / (s + 1e-9), 1.0)  # łaty płaskie (bez struktury) liczone jako niezmienione


def otsu(x):
    v = np.clip(x, 0, 1).astype(np.float32).reshape(-1, 1) * 255; t, _ = cv2.threshold(v.astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); return t / 255


def mapy(S):
    tk = otsu(S["k_faza"]); K = S["k_faza"] > tk; tw = otsu(S["k_swiat"]); B = K & (S["sigma"] > 0) & (S["k_swiat"] <= tw)
    Kp = S["k_przeplyw"] > otsu(S["k_przeplyw"]); Kpom = S["k_faza_pomieszane"] > tk
    return dict(K=K, B=B, K_przeplyw=Kp, K_pomieszane=Kpom), dict(prog_k=float(tk), prog_swiat=float(tw))


# ---------- EKSPERYMENTATOR (tylko ocena) ----------
def kamera_ucznia(w, s, C0=(0.45, 0.115, 0.335)):
    """Dopisek 1/2b: kamera z boku, w połowie drogi od (0,8; 0,25; 0,55) do celu (0,1; −0,02; 0,12), czyli (0,45; 0,115; 0,335); plus nieznane uczniowi przesunięcie ±3 cm i obrót ±4° (ziarno [robot, 28])."""
    lk = np.random.default_rng([s, 28]); C = np.add(C0, lk.uniform(-1, 1, 3) * 0.03); q = lookat(C, (0.1, -0.02, 0.12))
    ax = lk.normal(size=3); ax /= np.linalg.norm(ax); th = np.radians(lk.uniform(-1, 1) * 4.0); nq = np.zeros(4); mujoco.mju_mulQuat(nq, np.r_[np.cos(th / 2), np.sin(th / 2) * ax], q)
    w.kamera(nazwa="front", pos=C, quat=nq)


def maski_oceny(w):
    z = w.zmysly; p = w.prawda(); M = dict(ramie=p["maska_ramienia"], **p["maski"]); seg = p["segmentacja"]
    on = z.obserwuj()["rgb"][0].astype(int); w.cienie(False); off = z.obserwuj()["rgb"][0].astype(int); w.cienie(True)
    q0 = p["q"].copy(); daleko = q0.copy(); daleko[0] += 1.2; daleko[1] = -1.2  # ramię obrócone i podniesione: jego cień i odbicie w innym miejscu
    w.poza(daleko); on2 = z.obserwuj()["rgb"][0].astype(int); w.cienie(False); off2 = z.obserwuj()["rgb"][0].astype(int); w.cienie(True); p2 = w.prawda(); w.poza(q0)
    cien = (np.abs(on - off).max(-1) > 10); cien2 = (np.abs(on2 - off2).max(-1) > 10)
    inne = M["ramie"] | p2["maska_ramienia"] | M.get("trzymany", False) | M.get("wiatrak", False) | M.get("lustro", False)
    M["cien_ramienia"] = cien & ~cien2 & ~inne  # cień obecny przy pozie startowej, znika po odsunięciu ramienia
    if "lustro" in M:
        M["odbicie_ramienia"] = M["lustro"] & (np.abs(on - on2).max(-1) > 10)
    return M


def ocena(w, mapy_ucznia, M, maska_klocka):
    def pix(m):
        return cv2.resize(m.astype(np.uint8), M["ramie"].shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    wyn = {}
    for nazwa, mm in mapy_ucznia.items():
        X = pix(mm); d = {}
        d["IoU_ramie"] = float((X & M["ramie"]).sum() / max((X | M["ramie"]).sum(), 1))
        for el in ("cien_ramienia", "odbicie_ramienia", "trzymany", "wiatrak"):
            if el in M and M[el].sum() > 0:
                d[f"{el}_w_mapie"] = float((X & M[el]).sum() / M[el].sum()); d[f"{el}_px"] = int(M[el].sum())
        if maska_klocka.sum():
            d["klocek_poza_mapa"] = float((~X & maska_klocka).sum() / maska_klocka.sum())
        wyn[nazwa] = d
    return wyn


KAT = ("ramie", "cien_ramienia", "odbicie_ramienia", "trzymany", "wiatrak", "klocek_niezalezny")


def walidacja(D, M, maska_klocka, perm, slad=None):
    """Dopisek 2, W-A1–W-A3: czy pomiar w ogóle może działać (niezależnie od mechanizmu ucznia). Maski tylko do oceny."""
    px = {k: int(M[k].sum()) if k in M else 0 for k in KAT[:-1]}; px["klocek_niezalezny"] = int(maska_klocka.sum())
    zm = np.array([np.abs(a.astype(int) - b.astype(int)).max(-1) > 10 for a, b in zip(D["I0"][:100], D["I2"][:100])])  # piksele zmienione przez ruch
    tlo = ~(M["ramie"] | M.get("cien_ramienia", False) | M.get("odbicie_ramienia", False) | M.get("trzymany", False) | M.get("wiatrak", False) | M.get("lustro", False) | maska_klocka)
    if slad is not None:
        tlo &= ~slad  # dopisek 2c: bez miejsc, które ramię i jego cień zajmowały w dzieciństwie
    zmiana = {k: float(zm[:, M[k]].mean()) for k in KAT[:-1] if k in M and M[k].sum()}; zmiana["tlo_statyczne"] = float(zm[:, tlo].mean())
    ruszone = np.abs(D["da"]) > 1e-6; d1, d2 = (D["e1"] - D["e0"])[ruszone], (D["e2"] - D["e0"])[ruszone]
    sigma_mozliwa = float(np.median(np.abs(d2 - d1)) / (0.002 * np.sqrt(2)))  # rozjazd stanu przejściowego od końcowego w jednostkach szumu enkodera
    ok = dict(W_A1_maski=bool(px["ramie"] >= 15000 and px["cien_ramienia"] >= 500 and px["odbicie_ramienia"] >= 300 and px["trzymany"] >= 200 and px["wiatrak"] >= 200 and px["klocek_niezalezny"] >= 200),
              W_A2_zmiana=bool(zmiana.get("ramie", 0) >= 0.05 and zmiana["tlo_statyczne"] <= 0.01), W_A3_sigma=bool(sigma_mozliwa >= 3))
    return dict(px=px, frakcja_pikseli_zmienionych=zmiana, rozjazd_przejsciowy_w_szumach=sigma_mozliwa, **ok, pomiar_dziala=all(ok.values()))


def punkty_ucznia(I0, mp, M):
    """Wymóg 3: punkty wybrane przez ucznia samodzielnie (narożniki Shi–Tomasi na jego obrazie), ile z nich wpada w jego mapy K i B — w podziale na prawdziwe kategorie (tylko ocena)."""
    c = cv2.goodFeaturesToTrack(_szary(I0), 400, 0.01, 8).reshape(-1, 2).astype(int); u, v = c[:, 0], c[:, 1]
    kat = np.full(len(c), "tlo", object)
    for k in KAT[::-1]:
        if k in M:
            kat[M[k][v, u]] = k
    wyn = {}
    for nm in ("wszystkie", "K", "B"):
        sel = np.ones(len(c), bool) if nm == "wszystkie" else mp[nm][np.minimum(v // LATA, mp[nm].shape[0] - 1), np.minimum(u // LATA, mp[nm].shape[1] - 1)]
        wyn[nm] = {k: int((kat[sel] == k).sum()) for k in ("tlo",) + KAT}
    return wyn


def obrazy(s, synchron, I0, mp, M, klocek):
    """Wymóg 4: obraz ucznia, jego mapy K i B, mapa z przepływu i prawdziwe kategorie (PNG)."""
    H, W = I0.shape[:2]; kaf = [I0]
    for nm in ("K", "B", "K_przeplyw"):
        m = cv2.resize(mp[nm].astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST).astype(bool); x = I0.copy(); x[m] = (0.4 * x[m] + 0.6 * np.array([255, 0, 0])).astype(np.uint8)
        cv2.putText(x, nm, (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2); kaf.append(x)
    x = (I0 * 0.3).astype(np.uint8)
    for k, kol in zip(KAT, ((255, 255, 255), (80, 80, 255), (255, 0, 255), (255, 255, 0), (0, 255, 0), (255, 0, 0))):
        m = klocek if k == "klocek_niezalezny" else M.get(k)
        if m is not None:
            x[m] = kol
    cv2.putText(x, "prawda (tylko ocena)", (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2); kaf.append(x)
    siatka = np.concatenate([np.concatenate(kaf[:3], 1), np.concatenate(kaf[3:] + [np.zeros_like(I0)], 1)], 0)
    OUT.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(OUT / f"s{s}_{synchron}.png"), cv2.cvtColor(cv2.resize(siatka, None, fx=0.5, fy=0.5), cv2.COLOR_RGB2BGR))


def kontrola_syntetyczna():
    """W-A4: kod statystyk na sztucznych obrazach — teksturowany kwadrat przesuwa się o G·Δa, tło stoi. κ wysokie w kwadracie, niskie poza nim."""
    r = np.random.default_rng(0); tlo = (r.random((240, 320, 3)) * 255).astype(np.uint8); tlo = cv2.GaussianBlur(tlo, (5, 5), 1); kw = cv2.GaussianBlur((r.random((64, 64, 3)) * 255).astype(np.uint8), (3, 3), 1)
    G = r.normal(size=(6, 2)) * 20; D = dict(I0=[], I1=[], I2=[], e0=[], e1=[], e2=[], da=[], Iw0=[], Iw1=[]); a = np.zeros(6)
    def kadr(a):
        x = tlo.copy(); p = (np.array([100, 120]) + a @ G).astype(int); x[p[1]:p[1] + 64, p[0]:p[0] + 64] = kw; return x
    for _ in range(150):
        da = np.zeros(6); j = r.choice(6, 2, replace=False); da[j] = r.uniform(-0.05, 0.05, 2); I0 = kadr(a); a = a + da
        for q, v in (("I0", I0), ("I1", kadr(a - 0.5 * da)), ("I2", kadr(a)), ("e0", a - da), ("e1", a - 0.5 * da), ("e2", a), ("da", da)):
            D[q].append(v)
        a = np.clip(a, -1, 1)
    D = {q: np.array(v) for q, v in D.items()}; S = statystyki(D, 0); m = np.zeros((240 // LATA, 320 // LATA), bool); m[16:21, 14:19] = True  # stały środek kwadratu
    return {k: dict(w_kwadracie=float(np.median(S[k][m])), poza=float(np.median(S[k][~m]))) for k in ("k_faza", "k_przeplyw", "k_faza_pomieszane")}


def robot(s, synchron, n):
    scena = dict(lustro=True, trzymany=True, synchron=synchron)
    w = Swiat(robot=s, scena=scena, rozmiar=(480, 640), fps=FPS); z = w.zmysly; t0 = time.time()
    try:
        kamera_ucznia(w, s)
        w.przedmiot(srodek=(0.30, -0.10), promien=0.05, okres=7.0)
        M = maski_oceny(w)
        def zdarzenie(r):
            w.swiatlo(i=1, dir=tuple(np.r_[r.uniform(-0.6, 0.6, 2), -1.0]))
        slad = np.zeros_like(M["ramie"])

        def oko():
            nonlocal slad
            on = z.obserwuj()["rgb"][0].astype(int); w.cienie(False); off = z.obserwuj()["rgb"][0].astype(int); w.cienie(True)
            slad = slad | w.prawda()["maska_ramienia"] | (np.abs(on - off).max(-1) > 10)
        D = dziecinstwo(z, zdarzenie, n, s, oko); tsym = time.time() - t0
        # ślad klocka niezależnego: piksele, w których zmienia się obraz przy nieruchomym ramieniu (eksperymentator: 20 klatek bez komend)
        a = z.obserwuj()["komenda"]; kl = [z.krok(a, 8)["rgb"][0].astype(int) for _ in range(20)]; p = w.prawda()
        ruch = np.zeros(kl[0].shape[:2], bool)
        for i in range(1, len(kl)):
            ruch |= np.abs(kl[i] - kl[i - 1]).max(-1) > 10
        maska_klocka = ruch & ~p["maska_ramienia"] & ~p["maski"].get("wiatrak", False)
        S = statystyki(D, s); mp, progi = mapy(S); wyn = ocena(w, mp, M, maska_klocka); wal = walidacja(D, M, maska_klocka, w.prawda()["perm"], slad)
        pkt = punkty_ucznia(D["I0"][0], mp, dict(M, klocek_niezalezny=maska_klocka))
    finally:
        w.zamknij()
    obrazy(s, synchron, D["I0"][0], mp, M, maska_klocka)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"s{s}_{synchron}.npz", **{k: v for k, v in S.items()}, **{"mapa_" + k: v for k, v in mp.items()}, **{"ocena_" + k: v for k, v in M.items() if isinstance(v, np.ndarray)},
                        I0=D["I0"][0], klocek=maska_klocka)
    o = dict(seed=s, synchron=synchron, ruchy=n, progi=progi, wyniki=wyn, walidacja=wal, punkty_ucznia=pkt, czas_sym_s=round(tsym, 1), czas_s=round(time.time() - t0, 1),
             px=dict(ramie=int(M["ramie"].sum()), klocek=int(maska_klocka.sum())))
    (OUT / f"s{s}_{synchron}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1)); return o


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("ziarna"); p.add_argument("--synchron", default="komenda"); p.add_argument("--ruchy", type=int, default=400); a = p.parse_args()
    if a.ziarna == "syntetyczna":
        print(json.dumps(kontrola_syntetyczna(), indent=1)); sys.exit()
    z0, z1 = map(int, a.ziarna.split("-"))
    for s in range(z0, z1 + 1):
        print(json.dumps(robot(s, a.synchron, a.ruchy), ensure_ascii=False), flush=True)
