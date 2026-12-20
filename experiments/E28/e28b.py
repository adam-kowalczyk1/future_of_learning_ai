"""E28-B (prerejestracja: część E28-B, dopiski 2–3): „przewidź, gdzie będzie ten punkt ciała po ruchu” — z obrazu RGB, bez XYZ, masek, geometrii i kalibracji.
UCZEŃ (funkcje `dziecinstwo`, `W1*`, `W5*`): widzi tylko Zmysly (RGB, enkodery, komenda, czas). Sam wybiera punkty (narożniki Shi–Tomasi na swoim obrazie)
  i śledzi je własnym przepływem DIS. Prawdziwych masek ani głębi nie dostaje ani przy wyborze punktów, ani przy nauce.
EKSPERYMENTATOR (`program`, `egzamin`, `kategorie`): program poleceń dzieciństwa jak w E27 (1–2 kanały, pudełko ±0,5, dziura), osobny świat egzaminu,
  kotwice punktów z głębi i segmentacji, kategorie punktów wybranych przez ucznia — wyłącznie do oceny.
  python e28b.py ZIARNA [--N 300,1000]"""
import itertools
import json
import pickle
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R), str(R / "experiments/E28"), str(R / "experiments/E27")]
from e28a import kamera_ucznia  # noqa: E402
from kontrole_e28b import dis, probka  # noqa: E402
from modele import _Siec, rot  # noqa: E402
from src.sim.so101_zmysly import Swiat  # noqa: E402

torch.set_num_threads(1)
OUT = R / "logs/E28/e28b"
SEG, KR, PUD, H, W, MAXP = 5, 18, 0.5, 480, 640, 300
KAMERA = (0.8, 0.25, 0.55)  # dopisek 1 (E28-B): dalej i z boku, całe pole pracy ramienia w kadrze
BEZ_W5 = False
FB_PX = None  # dopisek 4: kontrola toru w przód i z powrotem (px); None = jak w biegu z dopisku 3
MAX_TOROW = 8000  # dopasowanie łańcucha na losowych ≤ 8000 torach; przypisanie członu i głębokości potem dla wszystkich
RUCH_PX = 1.5  # punkt „poruszony”, gdy odszedł od startu odcinka o ≥ 1,5 px


def szary(I):
    return cv2.cvtColor(I, cv2.COLOR_RGB2GRAY)


# ---------- UCZEŃ ----------
def lata(g, x):
    """Wygląd wokół punktu: łata 16×16 uśredniona do 4×4, wycentrowana (16 liczb)."""
    f = np.array([cv2.resize(cv2.getRectSubPix(g, (16, 16), (float(u), float(v))), (4, 4), interpolation=cv2.INTER_AREA).ravel() for u, v in x], np.float32)
    return (f - f.mean(1, keepdims=True)) / 64.0


def dziecinstwo(z, polecenia, ocena=None, zapis=()):
    """Uczeń wykonuje kolejne polecenia (0,6 s każde) i co SEG interakcji wybiera nowe narożniki; śledzi je przepływem DIS klatka po klatce (1/30 s).
    `ocena` (eksperymentator) dostaje tylko piksele wybrane przez ucznia i nic nie zwraca uczniowi."""
    D1 = dis(False); ns = len(polecenia) // SEG
    U = np.full((ns, MAXP, SEG + 1, 2), np.nan, np.float32); F = np.zeros((ns, MAXP, SEG + 1, 16), np.float16); E = np.zeros((ns, SEG + 1, 6), np.float32); kat, obr = {}, {}
    o = z.krok(np.zeros(6), KR); g = szary(o["rgb"][0])
    for s in range(ns):
        x = cv2.goodFeaturesToTrack(g, MAXP, 0.01, 8).reshape(-1, 2).astype(np.float32); n = len(x); zyje = np.ones(n, bool)
        U[s, :n, 0], F[s, :n, 0], E[s, 0] = x, lata(g, x), o["enkodery"]
        if ocena is not None and s % 10 == 0:
            kat[s] = ocena(x)
        if s in zapis:
            obr[s] = o["rgb"][0].copy()
        for t in range(SEG):
            kl, xs = [g], x.copy()
            for _ in range(KR):
                o = z.krok(polecenia[s * SEG + t], 1); g2 = szary(o["rgb"][0]); x = x + probka(D1.calc(g, g2, None), x); g = g2; kl.append(g)
            if FB_PX is not None:  # śledzenie z powrotem przez te same klatki; tor, który nie wraca na miejsce, uczeń odrzuca
                xb = x.copy()
                for i in range(KR, 0, -1):
                    xb = xb + probka(D1.calc(kl[i], kl[i - 1], None), np.clip(xb, 0, [W - 1, H - 1]).astype(np.float32))
                zyje &= np.linalg.norm(xb - xs, axis=1) < FB_PX
            zyje &= (x[:, 0] >= 0) & (x[:, 0] <= W - 1) & (x[:, 1] >= 0) & (x[:, 1] <= H - 1); x = np.clip(x, 0, [W - 1, H - 1]).astype(np.float32)
            U[s, :n, t + 1] = np.where(zyje[:, None], x, np.nan); F[s, :n, t + 1] = lata(g, x); E[s, t + 1] = o["enkodery"]
    return dict(U=U, F=F, E=E), kat, obr


class Siec(_Siec):
    """W1: MLP din→h→h→2, zespół 5 (klasa E27 M1, inne wejście)."""

    def __init__(s, din, **k):
        super().__init__(**k); s.din = din

    def siec(s, d):
        return torch.nn.Sequential(torch.nn.Linear(s.din, s.h), torch.nn.SiLU(), torch.nn.Linear(s.h, s.h), torch.nn.SiLU(), torch.nn.Linear(s.h, d))


def pary(D, ns, pomieszaj=None):
    """Próbki (u_t, e_t, e_t+1, wygląd_t) → Δu z kolejnych granic interakcji, wszystkie śledzone punkty (także stojące)."""
    U, E, F = D["U"][:ns], D["E"][:ns], D["F"][:ns]
    if pomieszaj is not None:
        E = E[pomieszaj.permutation(ns)]
    u0, u1 = U[:, :, :-1], U[:, :, 1:]; ok = ~np.isnan(u0[..., 0]) & ~np.isnan(u1[..., 0])
    e0 = np.broadcast_to(E[:, None, :-1], u0.shape[:3] + (6,)); e1 = np.broadcast_to(E[:, None, 1:], u0.shape[:3] + (6,))
    return u0[ok], e0[ok], e1[ok], F[:, :, :-1][ok].astype(np.float32), (u1 - u0)[ok]


def W1(D, ns, seed, tryb="pelny", n_max=40000):
    """tryb: pelny (u, e0, e1); obraz (u, wygląd — bez enkoderów); pomieszane (enkodery permutowane między odcinkami)."""
    r = np.random.default_rng([seed, 11]); u, e0, e1, f, du = pary(D, ns, r if tryb == "pomieszane" else None); i = r.permutation(len(u))[:n_max]
    X = np.c_[u / [W, H], f] if tryb == "obraz" else np.c_[u / [W, H], e0, e1]
    m = Siec(X.shape[1], h=128, seed=seed).fit(X[i], du[i])
    return lambda u0, e0, e1, f0: m.pred(np.c_[u0 / [W, H], f0] if tryb == "obraz" else np.c_[u0 / [W, H], e0, e1])[0] + u0


class Lan(torch.nn.Module):
    """W5: łańcuch 6 przegubów obrotowych (oś, punkt na osi, skala kanału) w układzie kamery + kamera otworkowa (ogniskowa; środek obrazu w środku kadru).
    Punkt niesiony przez pierwszych k przegubów łańcucha (k = 0: świat)."""

    def __init__(s, kol, g):
        super().__init__(); s.kol = list(kol)
        s.w = torch.nn.Parameter(torch.randn(6, 3, generator=g)); s.p = torch.nn.Parameter(0.3 * torch.randn(6, 3, generator=g) + torch.tensor([0.0, 0.0, 1.0]))
        s.a = torch.nn.Parameter(torch.full((6,), 1.5)); s.lf = torch.nn.Parameter(torch.tensor(float(np.log(W))))

    def ruch(s, X, E, k, odwrotnie=False):
        for m in (range(6) if odwrotnie else reversed(range(6))):
            j = s.kol[m]; t = s.a[j] * E[:, j] * (k > m).float(); X = rot(X, s.w[j], s.p[j], -t if odwrotnie else t)
        return X

    def wstecz(s, u, d):
        f = s.lf.exp(); return torch.stack([(u[:, 0] - W / 2) / f * d, (u[:, 1] - H / 2) / f * d, d], -1)

    def rzut(s, X):
        f = s.lf.exp(); z = X[:, 2].clamp(min=1e-3); return torch.stack([f * X[:, 0] / z + W / 2, f * X[:, 1] / z + H / 2], -1)

    def przewiduj(s, u0, d, e0, E, k):
        """u0 [n,2], d [n], e0 [n,6], E [n,T,6] → [n,T,2]"""
        Xr = s.ruch(s.wstecz(u0, d), e0, k, True); return torch.stack([s.rzut(s.ruch(Xr, E[:, t], k)) for t in range(E.shape[1])], 1)


DG = torch.tensor(np.geomspace(0.4, 2.5, 24), dtype=torch.float32)


def tory(D, ns, em, pomieszaj=None):
    """Tory poruszone (≥ RUCH_PX) z pierwszych ns odcinków → (u0, U[1..SEG], e0, E[1..SEG], maska ważnych)."""
    U, E = D["U"][:ns], D["E"][:ns] - em
    if pomieszaj is not None:
        E = E[pomieszaj.permutation(ns)]
    dm = np.nanmax(np.linalg.norm(U - U[:, :, :1], axis=-1), -1); ok = ~np.isnan(U[:, :, 0, 0]) & (dm >= RUCH_PX); si, pi = np.nonzero(ok)
    Ut = U[si, pi, 1:]; T = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32)
    return dict(u0=T(U[si, pi, 0]), Ut=T(np.nan_to_num(Ut)), wa=T(~np.isnan(Ut[..., 0])), e0=T(E[si, 0]), Et=T(E[si, 1:]), seg=si)


def _strata(P, Q, wa):
    return (torch.nn.functional.huber_loss(P, Q, reduction="none", delta=2.0).sum(-1) * wa).sum(1) / wa.sum(1).clamp(min=1)


@torch.no_grad()
def przypisz(L, Tr, skala=1.0):
    """Dla każdego toru: najlepsze (k, głębokość) z siatki 7 × 24 przy bieżącym łańcuchu; siatka wokół bieżącej mediany głębokości (skala sceny jest wolna)."""
    n = len(Tr["u0"]); naj = torch.full((n,), float("inf")); kk = torch.zeros(n, dtype=torch.long); dd = torch.ones(n)
    for k in range(7):
        for d in DG * skala:
            l = _strata(L.przewiduj(Tr["u0"], d.expand(n), Tr["e0"], Tr["Et"], torch.full((n,), k)), Tr["Ut"], Tr["wa"]); b = l < naj
            naj[b], kk[b], dd[b] = l[b], k, d
    return kk, dd, naj


def k_z_danych(Tr, kol):
    """Start członu z samych danych (dopisek 3): punkt poruszony w interakcji ⇒ niesie go któryś ze zmienionych kanałów, więc k > najmniejsza pozycja
    zmienionego kanału w łańcuchu; bierzemy najmniejsze k zgodne ze wszystkimi takimi interakcjami."""
    poz = torch.tensor([kol.index(j) for j in range(6)]); E = torch.cat([Tr["e0"][:, None], Tr["Et"]], 1); U = torch.cat([Tr["u0"][:, None], Tr["Ut"]], 1)
    zm = (E[:, 1:] - E[:, :-1]).abs() > 0.05; ru = ((U[:, 1:] - U[:, :-1]).norm(dim=-1) >= RUCH_PX) & (Tr["wa"] > 0)
    pmin = torch.where(zm, poz.expand_as(zm), torch.full_like(zm, 6, dtype=torch.long)).min(-1).values
    dol = torch.where(ru & (pmin < 6), pmin + 1, torch.zeros_like(pmin)).max(1).values
    gora = torch.where(~ru & (pmin < 6) & (Tr["wa"] > 0), pmin, torch.full_like(pmin, 6)).min(1).values  # nieporuszony ⇒ k ≤ najmniejsza pozycja zmienionego
    return dol, dol == gora


def dopasuj(kol, Tr, starty=2, rundy=6, kroki=150, seed=0, wstep=600):
    g = torch.Generator().manual_seed(seed); naj = None; k0, pewne = k_z_danych(Tr, kol)
    for _ in range(starty):
        L = Lan(kol, g); ld = torch.nn.Parameter(torch.zeros(len(Tr["u0"]))); o = torch.optim.Adam(list(L.parameters()) + [ld], 0.01)
        for _ in range(wstep):  # najpierw łańcuch przy członach z danych
            l = _strata(L.przewiduj(Tr["u0"], ld.exp(), Tr["e0"], Tr["Et"], k0), Tr["Ut"], Tr["wa"]).mean() + 1e-3 * (ld ** 2).mean(); o.zero_grad(); l.backward(); o.step()
        for _ in range(rundy):
            k, d, _ = przypisz(L, Tr); ld.data = d.log()
            for _ in range(kroki):
                l = _strata(L.przewiduj(Tr["u0"], ld.exp(), Tr["e0"], Tr["Et"], k), Tr["Ut"], Tr["wa"]).mean() + 1e-3 * (ld ** 2).mean(); o.zero_grad(); l.backward(); o.step()
        k, d, s = przypisz(L, Tr); q = float(s.mean())
        if naj is None or q < naj[0]:
            naj = (q, L, k, d, s)
    return naj


def kolejnosc_zagniezdzenie(D, ns):
    """Reguła opisowa: kanał bliżej podstawy porusza więcej śledzonych punktów (zbiory punktów poruszanych przez kolejne przeguby są zagnieżdżone).
    Liczy, jaka część punktów rusza się w interakcjach, w których zmieniła się komenda tylko jednego kanału (zmiana enkodera > 0,05)."""
    U, E = D["U"][:ns], D["E"][:ns]; dE = np.abs(np.diff(E, axis=1)); du = np.linalg.norm(np.diff(U, axis=2), axis=-1); fr = np.zeros(6); n = np.zeros(6)
    for s, t in itertools.product(range(ns), range(SEG)):
        j = np.flatnonzero(dE[s, t] > 0.05)
        if len(j) == 1:
            v = du[s, :, t]; v = v[~np.isnan(v)]; fr[j[0]] += (v >= RUCH_PX).mean() if len(v) else 0; n[j[0]] += 1
    fr = fr / np.maximum(n, 1); return [int(i) for i in np.argsort(-fr)], fr.round(3).tolist()


def W5(D, ns, seed, kol=None, pomieszaj=None):
    """Kolejność nieznana: kandydaci = kolejność z zagnieżdżenia i jej sąsiedzi (odległość Kendalla ≤ 2), szybkie dopasowanie na ≤ 2000 torach;
    4 najlepsze + zamiany sąsiadów najlepszej dopasowane porządnie na 80% torów, wybór po błędzie na odłożonych 20% (jak M5). Z `kol` — kolejność podana (W4, diagnostyka)."""
    em = D["E"][:ns].reshape(-1, 6).mean(0); Tr = tory(D, ns, em, pomieszaj); r = np.random.default_rng([seed, 12]); n = len(Tr["u0"]); t0 = time.time()
    sub = lambda idx: {q: (v[idx] if torch.is_tensor(v) else v[idx]) for q, v in Tr.items()}
    i = r.permutation(n); a, b = i[: int(0.8 * n)], i[int(0.8 * n):]; info = dict(tory_poruszone=n)
    if kol is None:
        k0, fr = kolejnosc_zagniezdzenie(D, ns); info.update(kolejnosc_zagniezdzenie=k0, frakcje=fr)
        kand = [list(p) for p in itertools.permutations(range(6)) if sum((p.index(x) > p.index(y)) for x, y in itertools.combinations(k0, 2)) <= 2]
        ms = sub(a[:2000]); szyb = sorted((dopasuj(kd, ms, starty=1, rundy=3, kroki=60, seed=seed)[0], kd) for kd in kand); ocena, byly = [], set()

        def ocen(kd):
            if tuple(kd) not in byly:
                byly.add(tuple(kd)); q = dopasuj(kd, sub(a[:MAX_TOROW]), starty=1, seed=seed)[1]; tb = sub(b); _, _, s = przypisz(q, tb); ocena.append((float(s.mean()), kd))
        for _, kd in szyb[:4]:
            ocen(kd)
        naj = min(ocena)[1]
        for x in range(5):
            k2 = list(naj); k2[x], k2[x + 1] = k2[x + 1], k2[x]; ocen(k2)
        ocena.sort(); kol = ocena[0][1]; info.update(kandydaci=len(kand), hipotezy=[(list(map(int, k)), v) for v, k in ocena])
    q, L, *_ = dopasuj(kol, sub(i[:MAX_TOROW]), starty=3, seed=seed); k, d, s = przypisz(L, Tr)
    with torch.no_grad():
        dobre = s < 9.0  # średnia strata Hubera < 9 (ok. 3 px): tor zgodny z jednym łańcuchem; reszta (cienie, zgubione tory) poza modelem ciała
        Xr = L.ruch(L.wstecz(Tr["u0"][dobre], d[dobre]), Tr["e0"][dobre], k[dobre], True)
    info.update(kolejnosc=[int(x) for x in kol], strata=q, czas_s=time.time() - t0, tory_w_modelu=int(dobre.sum()), k_hist=np.bincount(k.numpy(), minlength=7).tolist(),
                skale=L.a.detach().numpy().round(3).tolist(), ogniskowa=float(L.lf.exp()))
    return dict(L=L, Xr=Xr, k=k[dobre], em=em, info=info, tor_k=k.numpy(), tor_dobre=dobre.numpy(), tor_seg=Tr["seg"], tor_u0=Tr["u0"].numpy())


@torch.no_grad()
def W5_pred(M, u0, e0, e1):
    """Model ciała = chmura punktów ucznia (tory zgodne z łańcuchem) w układzie odniesienia. Dla piksela zapytania: rzut chmury przy e0,
    punkty w promieniu 5 px, przednie (głębokość ≤ 1,03 × najmniejszej), człon = najczęstszy wśród nich, głębokość = mediana; potem ruch tego członu e0 → e1."""
    L, Xr, k = M["L"], M["Xr"], M["k"]; T = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32); out = []
    if len(Xr) == 0:  # dopisek 5: pusty model ciała → uczeń nie przewiduje ruchu (punkt stoi)
        return np.asarray(u0, float).copy()
    for i in range(len(u0)):
        e = T(e0[i] - M["em"]).expand(len(Xr), 6); X = L.ruch(Xr, e, k); uv = L.rzut(X).numpy(); z = X[:, 2].numpy(); dist = np.linalg.norm(uv - u0[i], axis=1)
        c = np.flatnonzero(dist < 5) if (dist < 5).any() else np.argsort(dist)[:5]; c = c[z[c] <= 1.03 * z[c].min()]; kk = np.bincount(k[c].numpy()).argmax(); zz = float(np.median(z[c][k[c].numpy() == kk]))
        uq, kq = T(u0[i:i + 1]), torch.tensor([kk]); Xq = L.ruch(L.wstecz(uq, torch.tensor([zz])), T(e0[i:i + 1] - M["em"]), kq, True)
        out.append(L.rzut(L.ruch(Xq, T(e1[i:i + 1] - M["em"]), kq)).numpy()[0])
    return np.array(out)


# ---------- EKSPERYMENTATOR ----------
def klucz(perm):
    return [int(np.flatnonzero(perm == 1)[0]), int(np.flatnonzero(perm == 2)[0])]


def ruch(r, cc, ile, k, box=PUD):
    """Jak E27 egzamin.ruch: zmiana `ile` kanałów na wartość z pudełka, bez dziury (bark i łokieć jednocześnie > 0,2)."""
    for _ in range(1000):
        x = cc.copy(); j = r.choice(6, ile, replace=False); x[j] = r.uniform(-box, box, ile)
        if not ((x[k[0]] > 0.2) & (x[k[1]] > 0.2)):
            return x
    return cc


def program(s, N, k):
    r = np.random.default_rng([s, 1]); c = np.zeros(6); P = []
    for _ in range(N):
        c = ruch(r, c, r.integers(1, 3), k); P.append(c)
    return np.array(P)


def kategorie(w):
    """Ocena wyboru punktów ucznia: ramię / przedmiot (klocki, pudełko) / cień (zmiana przy wyłączeniu cieni) / tło."""
    def f(x):
        z = w.zmysly; on = z.obserwuj()["rgb"][0].astype(int); w.cienie(False); off = z.obserwuj()["rgb"][0].astype(int); w.cienie(True)
        q = w.punkty(x); u, v = x[:, 0].astype(int), x[:, 1].astype(int); cien = np.abs(on - off).max(-1)[v, u] > 10
        kat = np.where(q["na_ramieniu"], "ramie", np.where(q["czlon"] != 0, "przedmiot", np.where(cien, "cien", "tlo")))
        return {c: int((kat == c).sum()) for c in ("ramie", "przedmiot", "cien", "tlo")}
    return f


def egzamin(s, n=300):
    w = Swiat(robot=s, szum_ziarno=[s, 77], rozmiar=(H, W)); z = w.zmysly; r = np.random.default_rng([s, 2]); T = {}
    try:
        kamera_ucznia(w, s, KAMERA); p0 = w.prawda(); k = klucz(p0["perm"]); dom = p0["q"].copy(); pud = lambda: ruch(r, np.zeros(6), 6, k)

        def w_dziurze():
            x = r.uniform(-PUD, PUD, 6); x[k] = r.uniform(0.2, PUD, 2); return x

        def poza():
            x = r.uniform(-0.95, 0.95, 6)
            while np.abs(x).max() < 0.65:
                x = r.uniform(-0.95, 0.95, 6)
            return x
        gen = dict(T0=lambda: (pud(), ruch(r, pud(), r.integers(1, 3), k)), T1=lambda: (pud(), w_dziurze()), T2=lambda: (pud(), ruch(r, pud(), r.integers(4, 7), k)), T3=lambda: (pud(), poza()))
        for nm, g in gen.items():
            L = {q: [] for q in ("u0", "e0", "e1", "f0", "u1", "stan", "czlon")}; I0 = []; st = 0
            while len(L["u0"]) < n:
                c0, c1 = g(); w.poza(dom); o0 = z.krok(c0, KR); m = w.prawda()["maska_ramienia"]; v, u = np.nonzero(m)
                if len(u) < 50:
                    continue
                i = r.choice(len(u), 3, replace=False); uv = np.c_[u[i], v[i]].astype(np.float32); q = w.punkty(uv); o1 = z.krok(c1, KR); p = w.rzut(); ok = q["na_ramieniu"] & p["widoczny"]
                for j in np.flatnonzero(ok):
                    for kk, vv in zip(L, (uv[j], o0["enkodery"], o1["enkodery"], lata(szary(o0["rgb"][0]), uv[j:j + 1])[0], p["uv"][j], st, q["czlon"][j])):
                        L[kk].append(vv)
                if st < 6:
                    I0.append(o0["rgb"][0].copy())
                st += 1
            T[nm] = {q: np.array(v)[:n] for q, v in L.items()}; T[nm]["I0"] = np.array(I0)
        T["perm"], T["klucz"] = p0["perm"], k
    finally:
        w.zamknij()
    return T


def miara(P, Q):
    e = np.linalg.norm(P - Q, axis=1); return dict(srednia=float(e.mean()), mediana=float(np.median(e)), p90=float(np.percentile(e, 90)))


def obrazy(s, N, D, M, T, P, obr):
    if M is None:  # bez W5 (dopisek 3): tory ucznia kolorem — poruszone (zielone) / stojące (białe)
        dm = np.nanmax(np.linalg.norm(D["U"] - D["U"][:, :, :1], axis=-1), -1); si, pi = np.nonzero(~np.isnan(D["U"][:, :, 0, 0])); r = dm[si, pi] >= RUCH_PX
        M = dict(tor_seg=si, tor_u0=D["U"][si, pi, 0], tor_k=r.astype(int) * 2, tor_dobre=np.ones(len(si), bool)); P = dict(P, W5=P["W1"])
    """Wymóg 4: (1) obrazy dzieciństwa ucznia z jego torami pokolorowanymi członem z W5 (szare = poza modelem ciała);
    (2) egzamin: start (biały), prawda (zielony), W5 (czerwony), W1 (niebieski)."""
    kol = [(255, 255, 255), (230, 25, 75), (60, 180, 75), (255, 225, 25), (0, 130, 200), (245, 130, 48), (145, 30, 180)]; kaf = []
    for sg, I in sorted(obr.items()):
        if sg >= N // SEG:
            continue
        x = I.copy(); w = M["tor_seg"] == sg
        for u, kk, ok in zip(M["tor_u0"][w], M["tor_k"][w], M["tor_dobre"][w]):
            cv2.circle(x, (int(u[0]), int(u[1])), 4, kol[kk] if ok else (128, 128, 128), -1)
        cv2.putText(x, f"N={N} odcinek {sg}", (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2); kaf.append(x)
    for nm in ("T0", "T3"):
        for st in range(3):
            x = T[nm]["I0"][st].copy(); w = np.flatnonzero(T[nm]["stan"] == st)
            for j in w:
                a = tuple(int(c) for c in T[nm]["u0"][j]); cv2.circle(x, a, 5, (255, 255, 255), 2)
                for q, c in ((T[nm]["u1"][j], (0, 255, 0)), (P["W5"][nm][j], (255, 0, 0)), (P["W1"][nm][j], (0, 0, 255))):
                    cv2.line(x, a, tuple(int(v) for v in np.clip(q, -1e4, 1e4)), c, 2)
            cv2.putText(x, f"egzamin {nm}", (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2); kaf.append(x)
    kaf += [np.zeros_like(kaf[0])] * (-len(kaf) % 3); siatka = np.concatenate([np.concatenate(kaf[i:i + 3], 1) for i in range(0, len(kaf), 3)], 0)
    cv2.imwrite(str(OUT / f"s{s}_n{N}.png"), cv2.cvtColor(cv2.resize(siatka, None, fx=0.5, fy=0.5), cv2.COLOR_RGB2BGR))


def robot(s, Ns):
    OUT.mkdir(parents=True, exist_ok=True); fd, fe = OUT / f"dane_s{s}.npz", OUT / f"egzamin_s{s}.pkl"; Nmax = max(Ns)
    if not fd.exists():
        t0 = time.time(); w = Swiat(robot=s, rozmiar=(H, W))
        try:
            kamera_ucznia(w, s, KAMERA); p0 = w.prawda(); k = klucz(p0["perm"]); P = program(s, Nmax, k)
            D, kat, obr = dziecinstwo(w.zmysly, P, ocena=kategorie(w), zapis=(0, 10, 59, 100, 199))
        finally:
            w.zamknij()
        zm = np.r_[(np.abs(P[0]) > 0).sum(), (np.abs(np.diff(P, axis=0)) > 0).sum(1)]
        spr = dict(polecenia_w_dziurze=int(((P[:, k[0]] > 0.2) & (P[:, k[1]] > 0.2)).sum()), max_kanalow_naraz=int(zm.max()), czas_sym_s=time.time() - t0)
        np.savez_compressed(fd, **D, P=P, perm=p0["perm"], obr_klucze=np.array(sorted(obr)), obr=np.array([obr[q] for q in sorted(obr)]), kat=json.dumps(kat), spr=json.dumps(spr))
    if not fe.exists():
        pickle.dump(egzamin(s), open(fe, "wb"))
    Z = np.load(fd); D = {q: Z[q] for q in ("U", "F", "E")}; T = pickle.load(open(fe, "rb")); perm = Z["perm"]; kol_prawda = [int(np.flatnonzero(perm == j)[0]) for j in range(6)]
    obr = dict(zip(Z["obr_klucze"].tolist(), Z["obr"]))
    for N in Ns:
        f = OUT / f"s{s}_n{N}.json"
        if f.exists():
            continue
        ns = N // SEG; t0 = time.time(); P = {}; wyn = {}; info = {}
        q = {t: (T[t]["u0"], T[t]["e0"], T[t]["e1"], T[t]["f0"]) for t in ("T0", "T1", "T2", "T3")}
        P["W0"] = {t: v[0].copy() for t, v in q.items()}
        for nm, tr in (("W1", "pelny"), ("W1_obraz", "obraz"), ("W1_pomieszane", "pomieszane")):
            t1 = time.time(); m = W1(D, ns, s, tr); P[nm] = {t: m(*v) for t, v in q.items()}; info[nm] = dict(czas_s=time.time() - t1)
        kz, fr = kolejnosc_zagniezdzenie(D, ns); info["zagniezdzenie"] = dict(kolejnosc=kz, frakcje=fr, trafiona=kz == kol_prawda); MW5 = None
        for nm, kw in () if BEZ_W5 else (("W5", {}), ("W4", dict(kol=kol_prawda)), ("W5_pomieszane", dict(pomieszaj=np.random.default_rng([s, 13]), kol=kz))):
            M = W5(D, ns, s, **kw); P[nm] = {t: W5_pred(M, v[0], v[1], v[2]) for t, v in q.items()}; info[nm] = M["info"]
            if nm == "W5":
                MW5 = M
        for nm, pp in P.items():
            wyn[nm] = {t: miara(pp[t], T[t]["u1"]) for t in pp}
        o = dict(seed=s, N=N, kolejnosc_prawdziwa=kol_prawda, wyniki=wyn, info=info, kategorie_punktow=json.loads(str(Z["kat"])), dzieciinstwo=json.loads(str(Z["spr"])),
                 egzamin_n={t: len(T[t]["u0"]) for t in q}, czas_s=time.time() - t0)
        np.savez_compressed(OUT / f"s{s}_n{N}_przewidywania.npz", **{f"{nm}_{t}": v for nm, pp in P.items() for t, v in pp.items()}, **{f"prawda_{t}": T[t]["u1"] for t in q})
        obrazy(s, N, D, MW5, T, P, obr); tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(o, ensure_ascii=False, indent=1)); tmp.rename(f)
        print(time.strftime("%H:%M:%S"), s, N, {nm: (round(v["T0"]["srednia"], 1), round(v["T3"]["srednia"], 1)) for nm, v in wyn.items()}, "kol", kz, kol_prawda, flush=True)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("ziarna"); p.add_argument("--N", default="300,1000"); p.add_argument("--bez-W5", action="store_true"); p.add_argument("--fb", type=float); p.add_argument("--out"); a = p.parse_args(); z0, z1 = map(int, a.ziarna.split("-")); BEZ_W5 = a.bez_W5; FB_PX = a.fb
    if a.out:
        OUT = R / a.out
    for s in range(z0, z1 + 1):
        robot(s, [int(x) for x in a.N.split(",")])
