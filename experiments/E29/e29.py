"""E29 etap 1: czy robot nauczy się poprawiać własne błędy ruchowe (projekt: E29_PROJEKT.md; kryteria: E29_PREREGISTRATION.md).
EWALUATOR (klasa Sw, funkcje swiaty, cel, zycie, sondy): zmiany kamery i napędów bez zapowiedzi, punkt na chwytaku i cel w obrazie, prawdziwe
  położenia tylko do oceny. Zmiana napędów po stronie ewaluatora: wykonana komenda = g ⊙ c + b (zamrożony symulator bez zmian).
UCZEŃ (klasy UA…UE): widzi tylko obraz (własne śledzenie punktu), enkodery, własne komendy i cel. Wyjątek opisany jako diagnostyka: idealne śledzenie.
Budżet: 40 interakcji na okres dla każdego wariantu; każda wysłana komenda liczy się.
  python e29.py zycie S WARIANT KATALOG [OKRESY] [k=v ...]"""
import copy
import pickle
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "experiments/E28"))
import e28b as B  # noqa: E402
import e285_wybor as V  # noqa: E402
import w5c as C  # noqa: E402
from kontrole_e28b import lookat  # noqa: E402

KRW, OKR, MAXR, STOP_PX, TRAF_PX, AMAX, DOM, MIN_START = V.KRW, 40, 8, 5.0, 10.0, 0.4, 0.95, 20.0
CEL0 = np.array((0.1, -0.02, 0.12))
HP = dict(q=400.0, q_b=10000.0, r=4.0, p0=1e4, p0_b=9e4, lam=1.0, mu=100.0, lr_d=3e-4, kroki_d=10, okno_d=24, sen0=3000, sen=300, lr_e=2e-3, delta_e=0.02, popraw=0, sondy_cel=0)  # strojone w pilotażu (198–199)
T = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32)


# ---------- EWALUATOR ----------
def swiaty(s, blizniak=False):
    """Życie robota: P0 baza, 4 zmiany (K1, N1, K2, N2; kolejność z kwadratu łacińskiego), R0 powrót do bazy, R1 powrót do pierwszej zmiany,
    X1 niewidziana kombinacja widzianych składników, X2 nowa kamera i nowe napędy naraz. Bliźniak: okresy zmian zastąpione bazą."""
    r = np.random.default_rng([s, 2900]); zn = r.choice([-1.0, 1.0])
    K = [dict(th=float(np.radians(r.uniform(15, 35)) * (-zn if i == 1 else zn)), rho=float(r.uniform(0.85, 1.15))) for i in range(3)]
    N = [dict(g=r.uniform(0.6, 1.4, 6), b=r.uniform(-0.1, 0.1, 6)) for _ in range(3)]
    baza = dict(K=None, N=None); zm = [("K1", dict(K=K[0], N=None)), ("N1", dict(K=None, N=N[0])), ("K2", dict(K=K[1], N=None)), ("N2", dict(K=None, N=N[1]))]
    zm = zm[s % 4:] + zm[:s % 4]; x1 = dict(K=K[int(r.integers(2))], N=N[int(r.integers(2))]); x2 = dict(K=K[2], N=N[2])
    ok = [("P0", baza)] + [(f"Z{i + 1}:{n}", baza if blizniak else w) for i, (n, w) in enumerate(zm)] + [("R0", baza), ("R1", zm[0][1]), ("X1", x1), ("X2", x2)]
    return ok, dict(zm)


class Sw:
    def __init__(s, robot, ziarno):
        s.robot = robot; s.w = B.Swiat(robot=robot, szum_ziarno=[robot, ziarno], rozmiar=(B.H, B.W)); s.z = s.w.zmysly; s.g, s.b = np.ones(6), np.zeros(6)
        B.kamera_ucznia(s.w, robot, B.KAMERA); s.z.krok(s.z.obserwuj()["komenda"], 90); p = s.w.prawda()
        s.dom, s.k, s.perm, s.znak = p["q"].copy(), B.klucz(p["perm"]), p["perm"], p["znak"]; s.sr, s.pol = (p["lo"] + p["hi"]) / 2, (p["hi"] - p["lo"]) / 2

    def ustaw(s, sw):
        if sw["K"] is None:
            B.kamera_ucznia(s.w, s.robot, B.KAMERA)
        else:
            lk = np.random.default_rng([s.robot, 28]); P = np.add((0.45, 0.115, 0.335), lk.uniform(-1, 1, 3) * 0.03); c, si = np.cos(sw["K"]["th"]), np.sin(sw["K"]["th"])
            P1 = CEL0 + sw["K"]["rho"] * np.array([[c, -si, 0], [si, c, 0], [0, 0, 1]]) @ (P - CEL0); s.w.kamera(nazwa="front", pos=P1, quat=lookat(P1, CEL0))
        s.g, s.b = (np.ones(6), np.zeros(6)) if sw["N"] is None else (sw["N"]["g"], sw["N"]["b"])

    def krok(s, c, n):
        return s.z.krok(np.clip(s.g * c + s.b, -1, 1), n)

    def reset(s, c0):
        s.w.poza(s.dom); return s.krok(c0, KRW)

    def tele(s, c):
        q = np.empty(6); q[s.perm] = s.sr[s.perm] + s.znak * np.clip(s.g * c + s.b, -1, 1) * s.pol[s.perm]; s.w.poza(q); p = s.w.rzut(); return p["uv"][0].astype(float), bool(p["widoczny"][0])

    def punkt(s):
        p = s.w.rzut(); return p["uv"][0].astype(float), bool(p["widoczny"][0])


def cel(sw, oi, gi):
    """Stan startowy, punkt na chwytaku (prawdziwa maska, tylko ewaluator), cel = piksel tego punktu przy wylosowanej komendzie c*. Te same ziarna dla wszystkich wariantów."""
    nowe = gi % 2; domn = 0.95 if nowe else 0.5
    for proba in range(300):
        r = np.random.default_rng([sw.robot, 2901, oi, gi, proba]); c0 = V.start(r, sw.k, nowe); sw.reset(c0); pr = sw.w.prawda(); v, u = np.nonzero(pr["maska_ramienia"])
        if len(u) < 50:
            continue
        i = r.choice(len(u), min(60, len(u)), replace=False); uv = np.c_[u[i], v[i]].astype(float); q = sw.w.punkty(uv); ok = np.flatnonzero(q["na_ramieniu"] & np.isin(q["czlon"], V.CHWYTAK))
        if not len(ok):
            continue
        sw.w.punkty(uv[ok[:1]]); u0, vis = sw.punkt(); cs = V.los_ruch(r, c0, sw.k, domn, int(r.integers(2, 5))); g, visg = sw.tele(cs)
        if vis and visg and np.linalg.norm(g - u0) >= MIN_START and 10 <= g[0] <= B.W - 10 and 10 <= g[1] <= B.H - 10:
            return c0, g, nowe
    raise RuntimeError("brak celu")


def popraw(g0, u0, g1, u1, r=10, win=14):
    """Ponowne odnalezienie punktu: fragment obrazu sprzed ruchu szukany wokół oszacowania z przepływu. → poprawione oszacowanie albo to samo."""
    x, y = int(round(u0[0])), int(round(u0[1])); cx, cy = int(round(u1[0])), int(round(u1[1]))
    if not (r <= x < B.W - r and r <= y < B.H - r and r + win <= cx < B.W - r - win and r + win <= cy < B.H - r - win):
        return u1
    m = cv2.matchTemplate(g1[cy - r - win:cy + r + win + 1, cx - r - win:cx + r + win + 1], g0[y - r:y + r + 1, x - r:x + r + 1], cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(m)
    return u1 if mx < 0.7 else np.array([cx - win + loc[0], cy - win + loc[1]], float) + (u0 - [x, y])


def okres(sw, ucz, oi, ideal, D1, n_max=OKR):
    """Jeden okres życia: kolejne cele do wyczerpania budżetu interakcji. Zwraca zapis celów (prawda tylko do oceny)."""
    n, gi, cele = 0, 0, []
    while n < n_max:
        c0, g, nowe = cel(sw, oi, gi); o = sw.reset(c0); ut, _ = sw.punkt(); u, e, c, gg = ut.copy(), o["enkodery"].astype(float), c0.copy(), B.szary(o["rgb"][0]); ucz.nowy_cel(u, g); kroki = []
        d0 = float(np.linalg.norm(g - ut))
        for _ in range(MAXR):
            if n >= n_max or np.linalg.norm(u - g) <= STOP_PX:
                break
            t0 = time.process_time(); cn, pred = ucz.ruch(u, e, c, g); cn = np.clip(c + np.clip(cn - c, -AMAX, AMAX), -DOM, DOM)
            if not V.dozwolona(cn, sw.k, DOM):
                cn = c.copy()  # ruch zablokowany przez warstwę bezpieczeństwa: liczy się jako interakcja
            ucz.t_dec += time.process_time() - t0; u0, g0 = u.copy(), gg
            if ideal:  # uprzywilejowany pomiar punktu: bez śledzenia klatka po klatce
                o = sw.krok(cn, KRW); ut2, vis = sw.punkt(); u, sled, szab = ut2.copy(), 0.0, 0.0
            else:
                for _ in range(KRW):
                    o = sw.krok(cn, 1); g2 = B.szary(o["rgb"][0]); u = V.sledz(D1, gg, g2, u)[0]; gg = g2
                ut2, vis = sw.punkt(); up = popraw(g0, u0, gg, u); szab = float(np.linalg.norm(up - ut2)); sled = float(np.linalg.norm(u - ut2)); u = up if HP["popraw"] else u
            e2 = o["enkodery"].astype(float)
            kroki.append(dict(d=float(np.linalg.norm(ut2 - g)), d_ucz=float(np.linalg.norm(u - g)), sled=sled, sled_szab=szab, przew=float(np.linalg.norm((pred - u0) - (ut2 - ut))),
                              plan=float(np.linalg.norm(pred - g)), a=float(np.abs(cn - c).max()), vis=vis))
            t0 = time.process_time(); ucz.obserwuj(u0, e, c, cn, u, e2, g, pred); ucz.t_ucz += time.process_time() - t0; n += 1; e, c, ut = e2, cn, ut2
        dk = kroki[-1]["d"] if kroki else float(np.linalg.norm(ut - g))
        cele.append(dict(okres=oi, gi=gi, nowe=nowe, d0=d0, d=dk, trafiony=bool(kroki) and dk <= TRAF_PX, ruchy=len(kroki),
                         zadekl=float(np.linalg.norm(u - g)) <= STOP_PX, kroki=kroki, n_po=n)); gi += 1
    return cele


# ---------- UCZNIOWIE ----------
def wybierz(M, u, e):
    """Człon i głębokość punktu z modelu ciała przy enkoderach e (jak B.W5_pred): punkty chmury w promieniu 5 px, przednie, najczęstszy człon."""
    L, Xr, k = M["L"], M["Xr"], M["k"]; X = L.ruch(Xr, T(e - M["em"]).expand(len(Xr), 6), k); uv = L.rzut(X).detach().numpy(); z = X[:, 2].detach().numpy(); dist = np.linalg.norm(uv - u, axis=1)
    c = np.flatnonzero(dist < 5) if (dist < 5).any() else np.argsort(dist)[:5]; c = c[z[c] <= 1.03 * z[c].min()]; kk = int(np.bincount(k[c].numpy()).argmax()); return kk, float(np.median(z[c][k[c].numpy() == kk]))


def w5(M, u, e, E1, kz=None):
    """Przewidziane piksele punktu u po zmianie enkoderów e → E1 [n, 6] (różniczkowalne względem parametrów łańcucha przy ustalonym członie i głębokości)."""
    L = M["L"]; kk, zz = kz if kz is not None else wybierz(M, u, e); kq = torch.tensor([kk]); n = len(E1)
    Xq = L.ruch(L.wstecz(T(np.asarray(u)[None]), torch.tensor([zz])), T((e - M["em"])[None]), kq, True)
    return L.rzut(L.ruch(Xq.expand(n, 3), (E1 if torch.is_tensor(E1) else T(E1)) - T(M["em"]), kq.expand(n)))


def cem(f, c, k, r, it=3, n=128, el=16, sd=0.2):
    """Wspólny planer: próbki zmian komendy wokół bieżącej (|a| ≤ AMAX, dziedzina, warstwa bezpieczeństwa), wybór najlepszej ocenionej."""
    mu, s, naj = c.copy(), np.full(6, sd), c.copy()
    for _ in range(it):
        Cn = np.clip(c + np.clip(mu + s * r.standard_normal((n, 6)) - c, -AMAX, AMAX), -DOM, DOM); Cn = Cn[[V.dozwolona(x, k, DOM) for x in Cn]]
        if len(Cn) < el:
            continue
        e_ = Cn[np.argsort(f(Cn))[:el]]; mu, s, naj = e_.mean(0), e_.std(0) + 0.02, e_[0]
    return naj


class UA:
    """A: zamrożony W5c + mapa komenda → enkoder z dzieciństwa. Planuje, patrzy, planuje dalej; niczego nie zmienia."""
    nazwa = "A"

    def __init__(s, MOD, k, seed, dane=None):
        s.M = MOD["M"]["W5c_wyr"] if "W5c_wyr" in MOD["M"] else MOD["M"]["W5c"]; s.A, s.k, s.r, s.seed = MOD["mapa"], k, np.random.default_rng([seed, 2902]), seed; s.t_dec = s.t_ucz = s.t_sen = 0.0; s.kroki_sen = 0

    def nowy_cel(s, u, g): pass

    def baza(s, u, e, Cn):
        with torch.no_grad():
            return w5(s.M, u, e, V.enk(s.A, Cn)).numpy().astype(float)

    def przew(s, u, e, c, Cn): return s.baza(u, e, Cn)

    def ruch(s, u, e, c, g):
        cn = cem(lambda Cn: np.linalg.norm(s.przew(u, e, c, Cn) - g, axis=1), c, s.k, s.r); return cn, s.przew(u, e, c, cn[None])[0]

    def obserwuj(s, u0, e, c, cn, u, e2, g, pred): pass

    def koniec_okresu(s): pass

    def stan(s): return None

    def ustaw(s, st): pass


class _Reszta:
    """Liniowa reszta R (2×6) w filtrze Kalmana: zaobserwowany skutek − baza = R a + szum. Przechodzi między celami."""

    def _init_r(s): s.Rm, s.P = np.zeros((2, 6)), np.eye(6) * HP["p0"]

    def _ucz_r(s, a, d):
        s.P = s.P + HP["q"] * np.eye(6); K = s.P @ a / (a @ s.P @ a + HP["r"]); s.Rm = s.Rm + np.outer(d - s.Rm @ a, K); s.P = s.P - np.outer(K, a @ s.P)

    def stan(s): return (s.Rm.copy(), s.P.copy())

    def ustaw(s, st): s.Rm, s.P = st[0].copy(), st[1].copy()


class UC(_Reszta, UA):
    """C: W5c + serwo. Baza z W5c, liniowa reszta uczona online z własnych obserwacji."""
    nazwa = "C"

    def __init__(s, *a, **k): UA.__init__(s, *a, **k); s._init_r()

    def przew(s, u, e, c, Cn): return s.baza(u, e, Cn) + (Cn - c) @ s.Rm.T

    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        if np.abs(cn - c).max() > 1e-6:
            s._ucz_r(cn - c, (u - u0) - (s.baza(u0, e, cn[None])[0] - u0))


class UB(_Reszta, UA):
    """B: klasyczne serwo wizualne bez kalibracji i bez modelu ciała. Cały Jakobian obrazu (2×6) w filtrze Kalmana; na początku życia 6 ruchów próbnych
    (po jednym na kanał, liczone w budżecie), potem krok tłumionych najmniejszych kwadratów i poprawka po każdym ruchu; stan przechodzi między celami."""
    nazwa = "B"

    def __init__(s, *a, **k): UA.__init__(s, *a, **k); s.Rm, s.P, s.np_, s.M = np.zeros((2, 6)), np.eye(6) * HP["p0_b"], 0, None

    def nowy_cel(s, u, g):
        if HP["sondy_cel"]:  # wersja z ruchami próbnymi przy każdym celu (w budżecie)
            s.np_, s.P = 0, np.eye(6) * HP["p0_b"]

    def ruch(s, u, e, c, g):
        if s.np_ < 6:
            d = np.zeros(6); d[s.np_] = -0.15 if c[s.np_] > 0 else 0.15
        else:
            d = HP["lam"] * s.Rm.T @ np.linalg.solve(s.Rm @ s.Rm.T + HP["mu"] * np.eye(2), g - u); d *= min(1.0, AMAX / (np.abs(d).max() + 1e-9))
        for _ in range(8):
            cn = np.clip(c + d, -DOM, DOM)
            if V.dozwolona(cn, s.k, DOM):
                break
            d = d / 2
        else:
            cn = c.copy()
        return cn, u + s.Rm @ (cn - c)

    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        s.np_ += 1
        if np.abs(cn - c).max() > 1e-6:
            q, HP["q"] = HP["q"], HP["q_b"]; s._ucz_r(cn - c, u - u0); HP["q"] = q

    def stan(s): return (s.Rm.copy(), s.P.copy(), s.np_)

    def ustaw(s, st): s.Rm, s.P, s.np_ = st[0].copy(), st[1].copy(), st[2]


def _lp(Z):
    return Z["LP"] if "LP" in Z.files else Z["LP3"][np.arange(len(Z["EV"])), :, Z["EV"] - 1]


class _Lf:
    """Łańcuch z podanymi parametrami (funkcyjna kopia B.Lan, do gradientu przez położenie kamery, ogniskową i skale kanałów)."""
    ruch, wstecz, rzut = B.Lan.ruch, B.Lan.wstecz, B.Lan.rzut

    def __init__(s, kol, w, p, a, lf): s.kol, s.w, s.p, s.a, s.lf = kol, w, p, a, lf


def _Rm(rv):
    th = rv.norm() + 1e-9; k = rv / th; z = torch.zeros(()); K = torch.stack([torch.stack([z, -k[2], k[1]]), torch.stack([k[2], z, -k[0]]), torch.stack([-k[1], k[0], z])])
    return torch.eye(3) + torch.sin(th) * K + (1 - torch.cos(th)) * K @ K


class UD(UA):
    """D: W5c aktualizowany po każdej interakcji. Gradientem uczą się parametry globalne: położenie całego modelu względem kamery (6), ogniskowa, skale
    kanałów (6) i mapa komenda → enkoder (42); okno ostatnich interakcji, bez powtórki dzieciństwa (opis odstępstwa: prerejestracja)."""
    nazwa = "D"

    def __init__(s, *a, **k):
        UA.__init__(s, *a, **k); s.M0 = s.M; s.th = [torch.nn.Parameter(torch.zeros(3) + 1e-4), torch.nn.Parameter(torch.zeros(3)), torch.nn.Parameter(torch.zeros(1)), torch.nn.Parameter(torch.zeros(6)), torch.nn.Parameter(T(s.A))]
        s.opt = torch.optim.Adam(s.th, HP["lr_d"]); s.buf = []; s._model()

    def _model(s, grad=False):
        rv, t, dlf, da, A = s.th; L = s.M0["L"]; Rr = _Rm(rv); M = dict(s.M0, L=_Lf(L.kol, L.w.detach() @ Rr.T, L.p.detach() @ Rr.T + t, L.a.detach() + da, L.lf.detach() + dlf[0]), Xr=s.M0["Xr"] @ Rr.T + t)
        if grad:
            return M, A
        s.M = dict(M, L=_Lf(L.kol, M["L"].w.detach(), M["L"].p.detach(), M["L"].a.detach(), M["L"].lf.detach()), Xr=M["Xr"].detach()); s.A = A.detach().numpy().astype(float)

    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        s.buf = (s.buf + [(u0, e, cn, u, e2, wybierz(s.M, u0, e))])[-HP["okno_d"]:]
        for _ in range(HP["kroki_d"]):
            M, A = s._model(True); l = 0.0
            for b_u0, b_e, b_cn, b_u, b_e2, kz in s.buf:
                eh = torch.cat([T(b_cn), torch.ones(1)]) @ A; l = l + torch.nn.functional.huber_loss(w5(M, b_u0, b_e, eh[None], kz)[0], T(b_u), delta=5.0) + 100.0 * ((eh - T(b_e2)) ** 2).sum()
            s.opt.zero_grad(); (l / len(s.buf)).backward(); s.opt.step()
        s._model()

    def stan(s): return ([p.detach().clone() for p in s.th], list(s.buf))

    def ustaw(s, st):
        for p, q in zip(s.th, st[0]):
            p.data = q.clone()
        s.buf = list(st[1]); s._model()


class UE(UA):
    """E: uczony korektor. Pamięć robocza h (GRU) czyta kolejne interakcje: zamiar, przewidywanie bazy, ruch (oczekiwana i zaobserwowana zmiana enkoderów),
    skutek. Przewidywanie = baza + reszta(zapytanie, h). W ruchu zmienia się tylko h; wagi uczą się „we śnie” z surowych nagrań (dzieciństwo + własne życie),
    wyłącznie na przewidywaniu skutku. Bez Jakobianu, geometrii i reguły kierunku w korektorze. E0: bez bazy W5c. Eaug: dodatkowo nagrania sztucznie
    przekształcone (wiedza człowieka o rodzinach zmian; wariant-sufit)."""
    nazwa = "E"

    def __init__(s, MOD, k, seed, dane=None, baza=True, aug=False, wyl=()):
        UA.__init__(s, MOD, k, seed); s.z_baza, s.wyl = baza, wyl; torch.manual_seed(seed); s.gru = torch.nn.GRU(26, 64, batch_first=True)
        s.glowa = torch.nn.Sequential(torch.nn.Linear(18 + 64, 64), torch.nn.SiLU(), torch.nn.Linear(64, 2)); s.opt = torch.optim.Adam(list(s.gru.parameters()) + list(s.glowa.parameters()), HP["lr_e"])
        s.h = torch.zeros(1, 1, 64); s.zycie, s.granice = [], []; t0 = time.process_time(); s.strumienie = s._dziecinstwo(dane, aug); s.t_dane = time.process_time() - t0; s.sen(HP["sen0"])

    def _zeton(s, u, e, dex, b, zamiar, dea=None, d=None):
        x = np.zeros(26, np.float32); x[0:2], x[2:8], x[8:14], x[14:16], x[16:18] = (u - [B.W / 2, B.H / 2]) / 200, e, dex, (b if s.z_baza else 0 * b) / 50, zamiar / 200
        if dea is not None:
            x[18:24], x[24:26] = dea, d / 50
        for q in s.wyl:  # test przyczynowy: wyłączona część wejścia
            x[dict(zamiar=slice(16, 18), przewidywanie=slice(14, 16), skutek=slice(24, 26), ruch=slice(18, 24))[q]] = 0
        return x

    def _dziecinstwo(s, dane, aug):
        Z = np.load(dane); U = np.where((_lp(Z) < C.LAMPA_PX)[:, :, None, None], Z["U"], np.nan); Tr = B.tory(dict(U=U, E=Z["E"]), len(U), 0.0); P = B.program(s.seed, 5 * len(U), B.klucz(Z["perm"]))
        Ua = torch.cat([Tr["u0"][:, None], Tr["Ut"]], 1).numpy().astype(float); Ea = torch.cat([Tr["e0"][:, None], Tr["Et"]], 1).numpy().astype(float); pel = Tr["wa"].numpy().min(1) > 0; seg = np.asarray(Tr["seg"])
        r = np.random.default_rng([s.seed, 2903]); sw = [(0.0, 1.0, np.ones(6), np.zeros(6), len(U))]
        if aug:
            for i in range(11):
                kam, nap = i % 3 != 1, i % 3 != 0
                sw.append((np.radians(r.uniform(-40, 40)) if kam else 0.0, r.uniform(0.7, 1.4) if kam else 1.0, r.uniform(0.6, 1.4, 6) if nap else np.ones(6), r.uniform(-0.1, 0.1, 6) if nap else np.zeros(6), 60))
        wyn = []
        for th, sc, g, b, ile in sw:
            Rt = sc * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]); sr = np.array([B.W / 2, B.H / 2]); X = []
            for sg in np.sort(r.choice(len(U), ile, replace=False)):
                ti = np.flatnonzero(pel & (seg == sg))
                for i in r.permutation(ti)[:3]:
                    for t in range(B.SEG):
                        u, u2, e, e2 = (Ua[i, t] - sr) @ Rt.T + sr, (Ua[i, t + 1] - sr) @ Rt.T + sr, Ea[i, t], Ea[i, t + 1]; eh = V.enk(s.A, (P[sg * B.SEG + t] - b) / g)[0]
                        X.append(s._zeton(u, e, eh - e, (s.baza(u, e, eh[None])[0] - u) if s.z_baza else np.zeros(2), np.zeros(2), e2 - e, u2 - u))
            wyn.append(np.array(X))
        return wyn

    def baza(s, u, e, Eh):
        with torch.no_grad():
            return w5(s.M, u, e, Eh).numpy().astype(float)

    def _h(s, do=None):
        X = np.array(s.zycie[:do][-48:])
        with torch.no_grad():
            return s.gru(T(X)[None])[1] if len(X) else torch.zeros(1, 1, 64)

    def sen(s, kroki):
        t0 = time.process_time(); g = torch.Generator().manual_seed(s.seed + len(s.zycie)); zr = s.strumienie + ([np.array(s.zycie)] if len(s.zycie) >= 24 else [])
        for _ in range(kroki):
            Xb = []
            for _ in range(32):
                i = len(zr) - 1 if (len(s.zycie) >= 24 and torch.rand(1, generator=g).item() < 0.5) else int(torch.randint(len(s.strumienie), (1,), generator=g)); x = zr[i]
                a = int(torch.randint(len(x) - 23, (1,), generator=g)); Xb.append(x[a:a + 24])
            X = T(np.array(Xb)); H = s.gru(X)[0]; Hp = torch.cat([torch.zeros(len(X), 1, 64), H[:, :-1]], 1)
            l = torch.nn.functional.huber_loss(s.glowa(torch.cat([X[..., :18], Hp], -1)), X[..., 24:26] - X[..., 14:16], delta=HP["delta_e"]); s.opt.zero_grad(); l.backward(); s.opt.step()  # cel uczenia: skutek − baza (reszta)
        s.h = s._h(); s.t_sen += time.process_time() - t0; s.kroki_sen += kroki

    def nowy_cel(s, u, g): pass

    def przew(s, u, e, c, Cn):
        Eh = V.enk(s.A, Cn); b = (s.baza(u, e, Eh) - u) if s.z_baza else np.zeros((len(Cn), 2)); Q = np.array([s._zeton(u, e, Eh[i] - e, b[i], s._g - u)[:18] for i in range(len(Cn))])
        with torch.no_grad():
            r_ = s.glowa(torch.cat([T(Q), s.h[0].expand(len(Q), 64)], 1)).numpy() * 50
        return u + b + r_

    def ruch(s, u, e, c, g):
        s._g = g; return UA.ruch(s, u, e, c, g)

    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        eh = V.enk(s.A, cn)[0]; b = (s.baza(u0, e, eh[None])[0] - u0) if s.z_baza else np.zeros(2); x = s._zeton(u0, e, eh - e, b, g - u0, e2 - e, u - u0); s.zycie.append(x)
        with torch.no_grad():
            s.h = s.gru(T(x)[None, None], s.h)[1]

    def koniec_okresu(s):
        s.granice.append(len(s.zycie)); s.sen(HP["sen"])

    def stan(s): return len(s.zycie)

    def ustaw(s, st): s.h = s._h(st)


WAR = dict(A=lambda *a: UA(*a), B=lambda *a: UB(*a), C=lambda *a: UC(*a), D=lambda *a: UD(*a), E=lambda *a: UE(*a), E0=lambda *a: UE(*a, baza=False), Eaug=lambda *a: UE(*a, aug=True),
           Ebliz=lambda *a: UE(*a))


# ---------- ŻYCIE ----------
def zycie(s, war, kat, okresy=9, modele=None, dane=None):
    """Jedno życie jednego wariantu. Punkt kontrolny po każdym okresie (uczeń + zapis); wznowienie pomija gotowe okresy. Bez sufiksu: idealny (uprzywilejowany) pomiar punktu; sufiks _w: własne śledzenie punktu z obrazu."""
    O = R / kat; O.mkdir(parents=True, exist_ok=True); f = O / f"s{s}_{war}.pkl"; ck = O / f"ck_s{s}_{war}.pkl"
    if f.exists():
        return
    ideal = not war.endswith("_w"); baza = war.split("_")[0]; mp = modele or (f"logs/E28/e285/pakietA/modele_s{s}.pkl" if s >= 224 else f"logs/E28/e285/modele/s{s}.pkl")
    dp = dane or (f"logs/E28/e285/pakietA/dane_s{s}.npz" if s >= 224 else f"logs/E28/w5c/dane_s{s}.npz" if s >= 212 else f"logs/E28/w5c/pilot/dane_s{s}.npz"); t0 = time.time()
    sw = Sw(s, 2904); D1 = B.dis(True); ok, zm = swiaty(s, baza == "Ebliz"); ok = ok[:okresy]
    try:
        if ck.exists():
            st = pickle.load(open(ck, "rb")); ucz, zapis, stany = st["ucz"], st["zapis"], st["stany"]
        else:
            ucz, zapis, stany = WAR[baza](pickle.load(open(R / mp, "rb")), sw.k, s, R / dp), [], {}
        for oi, (nm, swiat) in enumerate(ok):
            if oi < len(zapis):
                continue
            sw.ustaw(swiat); cele = okres(sw, ucz, oi, ideal, D1); stany[nm.split(":")[-1]] = copy.deepcopy(ucz.stan()); ucz.koniec_okresu(); zapis.append(dict(nazwa=nm, cele=cele))
            pickle.dump(dict(ucz=ucz, zapis=zapis, stany=stany), open(str(ck) + ".tmp", "wb")); Path(str(ck) + ".tmp").replace(ck)
            print(time.strftime("%H:%M:%S"), s, war, nm, "trafione", sum(c["trafiony"] for c in cele), "/", len(cele), "mediana końcowa", round(float(np.median([c["d"] for c in cele])), 1), flush=True)
        sonda = sondy(sw, ucz, stany, zm) if (len(ok) == 9 and baza in ("B", "C", "D", "E", "E0", "Eaug") and ideal) else None
    finally:
        sw.w.zamknij()
    koszt = dict(t_decyzje_s=ucz.t_dec, t_uczenie_w_ruchu_s=ucz.t_ucz, t_sen_s=ucz.t_sen, kroki_sen=ucz.kroki_sen, t_dane_s=getattr(ucz, "t_dane", 0.0), zegar_s=time.time() - t0,
                 zetony_dziecinstwa=[len(x) for x in getattr(ucz, "strumienie", [])])
    pickle.dump(dict(robot=s, wariant=war, okresy=zapis, sonda=sonda, koszt=koszt, hp=dict(HP)), open(f, "wb")); ck.unlink(missing_ok=True)


def sondy(sw, ucz, stany, zm, ile=4):
    """Test przyczynowy historii (po życiu, poza budżetem; uczeń się z niego nie uczy). W świecie i: ten sam stan i cel, decyzja ze stanem pamięci po świecie i
    (zgodna) i po bliźniaczym świecie j (podmieniona: K1↔K2, N1↔N2); obie decyzje wykonane naprawdę z identycznego startu. Mierzy decyzję, przewidywanie i skutek."""
    para = dict(K1="K2", K2="K1", N1="N2", N2="N1"); wyn = []
    for ii, (i, swiat) in enumerate(zm.items()):
        sw.ustaw(swiat)
        for gp in range(ile):
            c0, g, nowe = cel(sw, 100 + ii, gp); rek = dict(swiat=i, gp=gp)
            for etyk, hist in (("zgodna", i), ("podmieniona", para[i])):
                o = sw.reset(c0); u, _ = sw.punkt(); e = o["enkodery"].astype(float); ucz.ustaw(stany[hist]); ucz.r = np.random.default_rng([sw.robot, 2905, ii, gp]); ucz.nowy_cel(u, g)
                cn, pred = ucz.ruch(u, e, c0, g); cn = np.clip(c0 + np.clip(cn - c0, -AMAX, AMAX), -DOM, DOM); cn = cn if V.dozwolona(cn, sw.k, DOM) else c0.copy(); sw.krok(cn, KRW); u2, _ = sw.punkt()
                rek[etyk] = dict(c=cn, d0=float(np.linalg.norm(u - g)), d1=float(np.linalg.norm(u2 - g)), przew=float(np.linalg.norm((pred - u) - (u2 - u))))
            rek["roznica_decyzji"] = float(np.abs(rek["zgodna"]["c"] - rek["podmieniona"]["c"]).max()); wyn.append(rek)
    return wyn


if __name__ == "__main__":
    for kv in sys.argv[6:]:
        k_, v_ = kv.split("="); HP[k_] = type(HP[k_])(float(v_))
    if sys.argv[1] == "zycie":
        zycie(int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 9)
