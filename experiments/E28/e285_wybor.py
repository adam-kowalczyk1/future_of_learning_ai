"""E28.5 część 3: wybór między dwiema przyszłościami (E28-D1) i samodzielne sięganie do celu w obrazie.
EWALUATOR (Swiat: poza, prawda, punkty, rzut): stan startowy, punkt na chwytaku, cel w obrazie, para komend A/B, obie gałęzie z tego samego stanu,
  prawdziwe skutki 2D (piksel punktu) i 3D (położenie chwytaka). Zapis: `uczen` (tylko to, co uczeń dostaje) osobno od `ocena`.
UCZEŃ (modele zamrożone z e285 modele): obraz startowy, enkodery, punkt i cel na obrazie, dwie komendy. Serwo wizualne robi dodatkowo własne ruchy próbne.
  python e285_wybor.py sesja S PARY CELE ZIARNO KATALOG
  python e285_wybor.py decyzje S KATALOG"""
import json
import pickle
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import e285 as X5  # noqa: E402

R = Path(__file__).resolve().parents[2]
KRW = 2 * B.KR  # 1,2 s na wykonanie ruchu (ramię dochodzi do celu)
CHWYTAK = (11, 12, 13)  # gripper, camera_mount, moving_jaw (ciała MuJoCo; tylko ewaluator)
DELTA_VS, H_J = 0.05, 0.02
KOMORKI = [(n, t) for n in (0, 1) for t in (0, 1)]  # (nowe, trudne)


def jpg(I):
    return cv2.imencode(".jpg", I[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tobytes()


def z_jpg(b):
    return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)[..., ::-1]


def dozwolona(c, k, dom):
    return np.abs(c).max() <= dom + 1e-9 and not (c[k[0]] > 0.2 and c[k[1]] > 0.2)


def los_ruch(r, c0, k, dom, ile):
    for _ in range(1000):
        x = c0.copy(); j = r.choice(6, ile, replace=False); x[j] = r.uniform(-dom, dom, ile)
        if dozwolona(x, k, dom):
            return x
    return c0.copy()


def start(r, k, nowe):
    if not nowe:
        return los_ruch(r, np.zeros(6), k, 0.5, 6)
    while True:
        x = r.uniform(-0.95, 0.95, 6)
        if np.abs(x).max() >= 0.65 and dozwolona(x, k, 0.95):
            return x


# ---------- UCZEŃ ----------
@torch.no_grad()
def w5_przyszlosci(M, u0, e0, E1):
    """Jak B.W5_pred dla jednego punktu, ale wiele przyszłych odczytów enkoderów naraz (człon i głębokość punktu wybierane raz, przy e0)."""
    L, Xr, k = M["L"], M["Xr"], M["k"]; T = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32); E1 = np.atleast_2d(E1)
    if len(Xr) == 0:
        return np.repeat(np.asarray(u0, float)[None], len(E1), 0)
    e = T(e0 - M["em"]).expand(len(Xr), 6); X = L.ruch(Xr, e, k); uv = L.rzut(X).numpy(); z = X[:, 2].numpy(); dist = np.linalg.norm(uv - u0, axis=1)
    c = np.flatnonzero(dist < 5) if (dist < 5).any() else np.argsort(dist)[:5]; c = c[z[c] <= 1.03 * z[c].min()]; kk = np.bincount(k[c].numpy()).argmax(); zz = float(np.median(z[c][k[c].numpy() == kk]))
    kq = torch.tensor([kk]); Xq = L.ruch(L.wstecz(T(np.asarray(u0)[None]), torch.tensor([zz])), T((e0 - M["em"])[None]), kq, True)
    n = len(E1); return L.rzut(L.ruch(Xq.expand(n, 3), T(E1 - M["em"]), kq.expand(n))).numpy().astype(float)


def przewiduj(nm, M, u0, e0, E1):
    return w5_przyszlosci(M, u0, e0, E1) if nm.startswith("W5c") else X5.mlp_pred(M, np.repeat(np.asarray(u0, float)[None], len(np.atleast_2d(E1)), 0), e0, np.atleast_2d(E1))


def enk(A, c):
    """Mapa ucznia komenda → spodziewany odczyt enkoderów (e285.mapa_komend)."""
    return np.c_[np.atleast_2d(c), np.ones(len(np.atleast_2d(c)))] @ A


def sledz(D1, g0, g1, u):
    return u + B.probka(D1.calc(g0, g1, None), np.clip(np.atleast_2d(u), 0, [B.W - 1, B.H - 1]).astype(np.float32))


def probne(z, c0, u0, g0, D1):
    """Serwo wizualne: 6 ruchów próbnych o DELTA_VS z c0 i powrót; Jakobian obrazu punktu z własnego śledzenia. 12 interakcji."""
    J = np.zeros((2, 6))
    for j in range(6):
        d = np.zeros(6); d[j] = DELTA_VS if c0[j] < 0.9 else -DELTA_VS
        o = z.krok(c0 + d, KRW); J[:, j] = (sledz(D1, g0, B.szary(o["rgb"][0]), u0)[0] - u0) / d[j]; z.krok(c0, KRW)
    return J


def cem(f, c0, k, dom, r, it=3, n=128, el=16, sd=0.3):
    mu, s = c0.copy(), np.full(6, sd)
    for _ in range(it):
        C = np.clip(mu + s * r.standard_normal((n, 6)), -dom, dom); ok = np.array([dozwolona(c, k, dom) for c in C]); C = C[ok]
        if len(C) < el:
            continue
        e = C[np.argsort(f(C))[:el]]; mu, s = e.mean(0), e.std(0) + 0.02
    return mu if dozwolona(mu, k, dom) else e[0]


def krok_vs(J, u, g, c, k, dom, mx=0.4):
    d = np.linalg.pinv(J) @ (g - u); d *= min(1.0, mx / (np.abs(d).max() + 1e-9))
    for _ in range(8):
        cn = np.clip(c + d, -dom, dom)
        if dozwolona(cn, k, dom):
            return cn
        d /= 2
    return c.copy()


# ---------- EWALUATOR ----------
def sesja(s, n_par, n_cel, ziarno, kat):
    O = R / kat; O.mkdir(parents=True, exist_ok=True); ck = O / f"s{s}_pary.pkl"; ckc = O / f"s{s}_cele.pkl"
    P = pickle.load(open(ck, "rb")) if ck.exists() else []; G = pickle.load(open(ckc, "rb")) if ckc.exists() else []
    if len(P) >= n_par and len(G) >= n_cel:
        return
    MOD = pickle.load(open(R / "logs/E28/e285/modele" / f"s{s}.pkl", "rb"))
    w = B.Swiat(robot=s, szum_ziarno=[s, ziarno], rozmiar=(B.H, B.W)); z = w.zmysly; D1 = B.dis(True); t0 = time.time()
    try:
        B.kamera_ucznia(w, s, B.KAMERA); z.krok(z.obserwuj()["komenda"], 90); p0 = w.prawda(); dom = p0["q"].copy(); k = B.klucz(p0["perm"]); kost0 = p0["kostki"].copy()  # 90 klatek (3 s): klocki osiadają, zanim cokolwiek zmierzymy
        sr, pol, perm, znak = (p0["lo"] + p0["hi"]) / 2, (p0["hi"] - p0["lo"]) / 2, p0["perm"], p0["znak"]

        def qc(c):
            q = np.empty(6); q[perm] = sr[perm] + znak * np.clip(c, -1, 1) * pol[perm]; return q

        def reset(c0):
            w.poza(dom); o = z.krok(c0, KRW); return o, w.prawda()

        def tele(c):  # prawdziwa geometria (statyczna): punkt i chwytak przy pozie z komendy c
            w.poza(qc(c)); p = w.rzut(); return p["uv"][0].astype(float), bool(p["widoczny"][0]), w.prawda()["xyz_chwytak"].copy()

        def kotwica(c0, r):
            """Stan startowy + punkt na chwytaku widoczny w obrazie startowym. → (o, prawda, u0) albo None."""
            o, pr = reset(c0); v, u = np.nonzero(pr["maska_ramienia"])
            if len(u) < 50:
                return None
            i = r.choice(len(u), min(60, len(u)), replace=False); uv = np.c_[u[i], v[i]].astype(float); q = w.punkty(uv); ok = np.flatnonzero(q["na_ramieniu"] & np.isin(q["czlon"], CHWYTAK))
            if not len(ok):
                return None
            w.punkty(uv[ok[:1]]); p = w.rzut()
            return (o, pr, p["uv"][0].astype(float)) if p["widoczny"][0] else None

        def cel(c0, r, domn):
            cs = los_ruch(r, c0, k, domn, int(r.integers(2, 5))); g, vis, Xs = tele(cs); return (cs, g, Xs) if vis else None

        def jakobian(c0, u_c0):
            J = np.zeros((2, 6))
            for j in range(6):
                h = H_J if c0[j] < 0.9 else -H_J; c = c0.copy(); c[j] += h; J[:, j] = (tele(c)[0] - u_c0) / h
            return J

        # ----- pary (wybór A/B) -----
        while len(P) < n_par:
            idx = len(P); nowe, trudne = KOMORKI[idx % 4]; domn = 0.95 if nowe else 0.5; t1 = time.time()
            for proba in range(400):
                r = np.random.default_rng([s, ziarno, idx, proba]); c0 = start(r, k, nowe); a = kotwica(c0, r)
                if a is None:
                    continue
                o0, pr0, u0 = a; u_c0, vis0, _ = tele(c0); cg = cel(c0, r, domn)
                if not vis0 or cg is None:
                    continue
                cs, g, Xs = cg; J = jakobian(c0, u_c0); para = None
                for _ in range(40):
                    cA, cB = los_ruch(r, c0, k, domn, int(r.integers(1, 4))), los_ruch(r, c0, k, domn, int(r.integers(1, 4)))
                    (uA, vA, XAo), (uB, vB, XBo) = tele(cA), tele(cB)
                    if not (vA and vB):
                        continue
                    dA, dB = np.linalg.norm(uA - g), np.linalg.norm(uB - g); lA, lB = np.linalg.norm(u_c0 + J @ (cA - c0) - g), np.linalg.norm(u_c0 + J @ (cB - c0) - g)
                    if abs(dA - dB) < 10:
                        continue
                    lin_dobrze = (lA < lB) == (dA < dB)
                    if (trudne and not lin_dobrze and abs(lA - lB) >= 5) or (not trudne and lin_dobrze and abs(lA - lB) >= 5):
                        para = (cA, cB, uA, uB, XAo, XBo, lA, lB); break
                if para is None:
                    continue
                cA, cB, uAo, uBo, XAo, XBo, lA, lB = para
                # uczeń: stan startowy (ten sam ciąg wywołań), obraz i enkodery; serwo wizualne: własne ruchy próbne
                o0, pr0 = reset(c0); u0 = w.rzut()["uv"][0].astype(float); Jvs = probne(z, c0, u0, B.szary(o0["rgb"][0]), D1)  # ruchy próbne serwa przed obrazem ucznia
                o0, pr0 = reset(c0); p = w.rzut(); u0 = p["uv"][0].astype(float); I0 = o0["rgb"][0].copy(); e0 = o0["enkodery"].copy(); q0 = pr0["q"].copy(); X0 = pr0["xyz_chwytak"].copy()
                wyn = {}
                for nm, c in (("A", cA), ("B", cB)):
                    os_, prs = reset(c0); o = z.krok(c, KRW); pp = w.rzut(); pr = w.prawda()
                    wyn[nm] = dict(u=pp["uv"][0].astype(float), vis=bool(pp["widoczny"][0]), X=pr["xyz_chwytak"].copy(), q_blad=float(np.abs(pr["q"] - qc(c)).max()),
                                   start_dq=float(np.abs(prs["q"] - q0).max()), start_dI=int(np.abs(os_["rgb"][0].astype(int) - I0).max()), kostki=float(np.abs(pr["kostki"] - kost0).max()),
                                   obraz=jpg(o["rgb"][0]) if idx < 16 else None)
                ok = all(v["vis"] and v["q_blad"] < 0.15 and v["kostki"] < 0.005 and v["start_dI"] == 0 and v["start_dq"] == 0 for v in wyn.values())  # obie gałęzie z identycznego stanu (obraz co do piksela)
                if not ok:
                    kost0 = w.prawda()["kostki"].copy() if any(v["kostki"] >= 0.005 for v in wyn.values()) else kost0
                    continue
                lab = r.random() < 0.5  # losowa kolejność etykiet: ruch „do celu” nie jest zawsze A
                if lab:
                    cA, cB, uAo, uBo, XAo, XBo, lA, lB = cB, cA, uBo, uAo, XBo, XAo, lB, lA; wyn = {"A": wyn["B"], "B": wyn["A"]}
                P.append(dict(uczen=dict(I0=jpg(I0), e0=e0, c0=o0["komenda"].astype(float), u0=u0, g=g, cA=cA, cB=cB, Jvs=Jvs),
                              ocena=dict(robot=s, idx=idx, proba=proba, nowe=nowe, trudne=trudne, c0=c0, cs=cs, Xs=Xs, X0=X0, J=J, u_c0=u_c0, orakel=dict(A=uAo, B=uBo, XA=XAo, XB=XBo),
                                         lin=dict(A=lA, B=lB), wynik=wyn, czas_s=time.time() - t1)))
                break
            else:
                P.append(dict(uczen=None, ocena=dict(robot=s, idx=idx, nowe=nowe, trudne=trudne, brak=True)))
            pickle.dump(P, open(ck.with_suffix(".tmp"), "wb")); ck.with_suffix(".tmp").replace(ck)
            print(time.strftime("%H:%M:%S"), s, "para", idx, "komórka", (nowe, trudne), "próba", proba, round(time.time() - t1, 1), "s", flush=True)
        # ----- samodzielne sięganie (generowanie ruchu) -----
        while len(G) < n_cel:
            gi = len(G); nowe = gi % 2; domn = 0.95 if nowe else 0.5; t1 = time.time()
            for proba in range(200):
                r = np.random.default_rng([s, ziarno, 10_000 + gi, proba]); c0 = start(r, k, nowe); a = kotwica(c0, r)
                if a is None:
                    continue
                cg = cel(c0, r, domn)
                if cg is not None:
                    break
            cs, g, Xs = cg; ramiona = {}
            for nm in ("W5c", "W1_f", "VS", "ORAKEL", "LOS"):
                o, pr = reset(c0); p = w.rzut(); u_prawda = p["uv"][0].astype(float); u = u_prawda.copy(); e = o["enkodery"].copy(); c = c0.copy(); gg = B.szary(o["rgb"][0])
                rr = np.random.default_rng([s, ziarno, 20_000 + gi]); J = probne(z, c0, u, gg, D1) if nm == "VS" else None; slad = []; n_int = 12 if nm == "VS" else 0
                stan = dict(c=c.copy(), u_ucznia=u.copy(), u=u_prawda.copy(), vis=True, X=pr["xyz_chwytak"].copy(), d2=float(np.linalg.norm(u_prawda - g)), d3=float(np.linalg.norm(pr["xyz_chwytak"] - Xs)), interakcje=n_int)
                for krok_i in range(1 if nm == "LOS" else 4):
                    ob = np.linalg.norm(u - g)  # odległość według własnego śledzenia (ORAKEL: prawdziwa)
                    if nm in ("W5c", "W1_f"):
                        M = MOD["M"][nm]; f = lambda C: np.linalg.norm(przewiduj(nm, M, u, e, enk(MOD["mapa"], C)) - g, axis=1); cn = cem(f, c, k, domn, rr, sd=0.5 if nowe else 0.3); dp = f(cn[None])[0]
                    elif nm == "VS":
                        cn = krok_vs(J, u, g, c, k, domn); dp = np.linalg.norm(u + J @ (cn - c) - g)
                    elif nm == "ORAKEL":  # prawdziwa geometria: prawdziwy Jakobian w obecnej pozie (teleport), krok Newtona z prawdziwego piksela; potem powrót do stanu
                        Jt = jakobian(c, tele(c)[0]); w.poza(pr["q"]); z.krok(c, KRW); cn = krok_vs(Jt, u_prawda, g, c, k, domn); ob = np.linalg.norm(u_prawda - g); dp = np.linalg.norm(u_prawda + Jt @ (cn - c) - g)
                    else:
                        cn = los_ruch(rr, c0, k, domn, int(rr.integers(1, 7))); dp = -np.inf
                    if ob <= 5 or dp > ob - 2:  # wspólna reguła stopu: cel osiągnięty według ucznia albo przewidywany zysk < 2 px → bez ruchu
                        slad += [dict(slad[-1] if slad else stan)] * (4 - krok_i); break
                    u_przed = u.copy()
                    for _ in range(KRW):  # wykonanie z własnym śledzeniem punktu klatka po klatce
                        o = z.krok(cn, 1); g2 = B.szary(o["rgb"][0]); u = sledz(D1, gg, g2, u)[0]; gg = g2
                    p = w.rzut(); pr = w.prawda(); u_prawda = p["uv"][0].astype(float); n_int += 1
                    if nm == "VS" and np.linalg.norm(cn - c) > 1e-6:  # Broyden na własnych obserwacjach (śledzony punkt, wydane komendy)
                        dc = cn - c; J = J + np.outer((u - u_przed) - J @ dc, dc) / (dc @ dc)
                    slad.append(dict(c=cn.copy(), u_ucznia=u.copy(), u=u_prawda.copy(), vis=bool(p["widoczny"][0]), X=pr["xyz_chwytak"].copy(), d2=float(np.linalg.norm(u_prawda - g)),
                                     d3=float(np.linalg.norm(pr["xyz_chwytak"] - Xs)), interakcje=n_int))
                    e = o["enkodery"].copy(); c = cn
                ramiona[nm] = slad
            G.append(dict(uczen=dict(g=g), ocena=dict(robot=s, idx=gi, nowe=nowe, c0=c0, cs=cs, Xs=Xs, ramiona=ramiona, czas_s=time.time() - t1)))
            pickle.dump(G, open(ckc.with_suffix(".tmp"), "wb")); ckc.with_suffix(".tmp").replace(ckc)
            print(time.strftime("%H:%M:%S"), s, "cel", gi, {nm: round(v[-1]["d2"], 1) for nm, v in ramiona.items()}, round(time.time() - t1, 1), "s", flush=True)
    finally:
        w.zamknij()
    print(time.strftime("%H:%M:%S"), s, "sesja", round(time.time() - t0), "s", flush=True)


# ---------- DECYZJE UCZNIÓW (po sesji; czytają wyłącznie p["uczen"]) ----------
UCZNIOWIE = ["W5c", "W5c_300", "W5c_pom", "W5c_bez", "W1_f", "W1_bez", "BEZ_OBRAZU", "BEZ_KOMEND"]


def sigma_wlasna(nm, M, s, dane):
    """Uczeń: mediana błędu własnego przewidywania na 300 własnych interakcjach z dzieciństwa (tory po teście lampy, poruszone); bez prawdy."""
    Z = np.load(R / dane / f"dane_s{s}.npz"); U = np.where((Z["LP"] < 1.0)[:, :, None, None], Z["U"], np.nan); E = Z["E"]
    u0, u1 = U[:, :, :-1], U[:, :, 1:]; ok = ~np.isnan(u0[..., 0]) & ~np.isnan(u1[..., 0]) & (np.linalg.norm(u1 - u0, axis=-1) >= B.RUCH_PX)
    si, pi, ti = np.nonzero(ok); i = np.random.default_rng([s, 61]).permutation(len(si))[:300]; si, pi, ti = si[i], pi[i], ti[i]
    a = (u0[si, pi, ti], E[si, ti], E[si, ti + 1]); P = B.W5_pred(M, *a) if nm.startswith("W5c") else X5.mlp_pred(M, *a)
    return float(np.median(np.linalg.norm(P - u1[si, pi, ti], axis=1)))


def decyzje(s, kat, dane):
    O = R / kat; P = pickle.load(open(O / f"s{s}_pary.pkl", "rb")); MOD = pickle.load(open(R / "logs/E28/e285/modele" / f"s{s}.pkl", "rb")); A = MOD["mapa"]
    sig = {nm: sigma_wlasna(nm, MOD["M"][nm], s, dane) for nm in ("W5c", "W1_f")}; wyn = []
    for p in P:
        U, Oc = p["uczen"], p["ocena"]
        if U is None:
            continue
        E2 = np.r_[enk(A, U["cA"]), enk(A, U["cB"])]; pred = {nm: przewiduj(nm, MOD["M"][nm], U["u0"], U["e0"], E2) for nm in UCZNIOWIE}
        pred["ZAMIANA"] = przewiduj("W5c", MOD["M"]["W5c"], U["u0"], U["e0"], E2[::-1])  # interwencja: komendy A i B zamienione na wejściu modelu
        pred["VS"] = np.array([U["u0"] + U["Jvs"] @ (c - U["c0"]) for c in (U["cA"], U["cB"])])
        r = np.random.default_rng([s, 77, Oc["idx"]]); d = {}
        for nm, pr in pred.items():
            dA, dB = np.linalg.norm(pr - U["g"], axis=1); m = dB - dA
            d[nm] = dict(wybor=int(m < 0) if abs(m) > 1e-9 else int(r.random() < 0.5), margines=float(m), pred=pr.tolist())
        d["LOS"] = dict(wybor=int(r.random() < 0.5), margines=0.0)
        oA, oB = Oc["orakel"]["A"], Oc["orakel"]["B"]; m = np.linalg.norm(oB - U["g"]) - np.linalg.norm(oA - U["g"]); d["ORAKEL"] = dict(wybor=int(m < 0), margines=float(m), pred=[oA.tolist(), oB.tolist()])
        m = Oc["lin"]["B"] - Oc["lin"]["A"]; d["LIN_PRAWDA"] = dict(wybor=int(m < 0), margines=float(m))
        wA, wB = Oc["wynik"]["A"], Oc["wynik"]["B"]
        prawda = dict(d0=float(np.linalg.norm(U["u0"] - U["g"])), dA=float(np.linalg.norm(wA["u"] - U["g"])), dB=float(np.linalg.norm(wB["u"] - U["g"])),
                      D0=float(np.linalg.norm(Oc["X0"] - Oc["Xs"])), DA=float(np.linalg.norm(wA["X"] - Oc["Xs"])), DB=float(np.linalg.norm(wB["X"] - Oc["Xs"])),
                      start_dq=max(wA["start_dq"], wB["start_dq"]), start_dI=max(wA["start_dI"], wB["start_dI"]))
        wyn.append(dict(robot=s, idx=Oc["idx"], nowe=Oc["nowe"], trudne=Oc["trudne"], prawda=prawda, uczniowie=d))
    json.dump(dict(robot=s, sigma_wlasna=sig, pary=wyn), open(O / f"s{s}_decyzje.json", "w"), indent=0)
    print(time.strftime("%H:%M:%S"), s, "decyzje", len(wyn), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "sesja":
        sesja(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
    elif sys.argv[1] == "decyzje":
        decyzje(int(sys.argv[2]), sys.argv[3], sys.argv[4])
