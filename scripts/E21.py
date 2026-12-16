"""E21 (PREREG Iteracja 122): czy robot sam decyduje, ilu ukrytych zmiennych potrzebuje? Dane, światy i model bazowy. Tylko symulacja, Mac.
Sześć właściwości jak w E21_etap1 (u w skali −1…+1). Odcinki życia o losowej długości 25–55 pchnięć; robot nie dostaje ich granic, nazw ani liczby właściwości.
  python scripts/E21.py dane|bieg [--ziarna a-b] [-P 5] …"""
import copy
import os
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E19 as P  # noqa: E402
import E17_4 as T  # noqa: E402
import E21_etap1 as A  # noqa: E402
from src.analysis import osie as O  # noqa: E402
from src.sim.kontrola_danych import sprawdz  # noqa: E402

E9, SK, OUT = T.E9, T.SK, Path("logs/E21")
TX, TY, MU, MA, DL, DR = range(6)


def swiat(u, seed):
    tx, ty, mu, lm, dl, dr = A.fizyka(u)
    k = A.klocek(mu, lm, dl)
    return A.ustaw(P.Sledzony(k, seed=seed, lata=False), tx, ty, dr), k


def pchniecia(u, rng, n, seed):
    """n losowych pchnięć z ciągłego stanu w świecie u → cechy, skutki [jednostki SK]."""
    w, k = swiat(u, seed)
    X, Y, _ = T.sesja(w, k, rng, n)
    return X, Y / SK


SCEN = {  # nazwa: (właściwości zmienne w pierwszej połowie, w drugiej połowie)
    "S1 stały świat": ((), ()), "S2 jedna": ((TX,), (TX,)), "S3 dwie": ((TX, DR), (TX, DR)), "S4 cztery": ((TX, TY, DL, DR),) * 2,
    "S5a szum ×3": ((), ()), "S5b szum skorelowany": ((), ()), "S6 korelacja zerwana": ((TX, DR), (TX, DR)), "S7 nowy czynnik": ((TX,), (TX, DR)), "S8 powrót": ((TX,), (TX,))}


def zycie(sc, seed, n):
    """Dzieciństwo: → X, Y [SK], U [n, 6], numer odcinka."""
    f = OUT / "dane" / f"s{seed}_{sc.split()[0]}_{n}.npz"
    if f.exists():
        d = np.load(f)
        return d["X"], d["Y"], d["U"], d["S"]
    js = list(SCEN).index(sc)
    rng = np.random.default_rng([seed, 221, js, n])
    X, Y, U, S, t, b = [], [], [], [], 0, 0
    while t < n:
        L = min(int(rng.integers(25, 56)), n - t)
        u, pol = np.zeros(6), t >= n // 2
        zm = list(SCEN[sc][pol])
        u[zm] = rng.uniform(-1, 1, len(zm))
        if sc.startswith("S6") and not pol:
            u[DR] = u[TX]
        if sc.startswith("S8") and n // 3 <= t < 2 * n // 3:  # środkowa część życia: stół stały, zmienia się tylko napęd
            u[:] = 0; u[DR] = rng.uniform(-1, 1)
        x, y = pchniecia(u, rng, L, 1_000_000 + 1000 * (20 * seed + js) + b)
        X.append(x); Y.append(y); U.append(np.tile(u, (L, 1))); S.append(np.full(L, b)); t += L; b += 1
    X, Y, U, S = map(np.concatenate, (X, Y, U, S))
    Y = Y + zaklocenie(sc, rng, n)
    f.parent.mkdir(parents=True, exist_ok=True)
    T.zapisz_npz(f, X=X, Y=Y, U=U, S=S)
    return X, Y, U, S


SZUM = np.array([0.0015, 0.0015, np.radians(1.0)]) * 2 ** 0.5 / SK  # szum kamery w jednym skutku (różnica dwóch odczytów)


def zaklocenie(sc, rng, n):
    if sc.startswith("S5a"):
        return rng.standard_normal((n, 3)) * SZUM * 8 ** 0.5  # razem z własnym szumem: ×3
    if sc.startswith("S5b"):  # dryf kamery: AR(1), pamięć ok. 20 pchnięć, odch. stand. 3 × szum jednego skutku
        e, z = rng.standard_normal((n, 3)), np.zeros((n, 3))
        for t in range(n):
            z[t] = (z[t - 1] * np.exp(-1 / 20) if t else 0) + e[t] * ((1 - np.exp(-2 / 20)) ** 0.5 if t else 1)
        return 3 * SZUM * z
    return np.zeros((n, 3))


# ---------------------------------------------------------------- świat testowy
ZEST = {"stały": (), "jedna": (TX,), "dwie": (TX, DR), "cztery": (TX, TY, DL, DR)}
ZEST_SC = dict(zip(SCEN, ("stały", "jedna", "dwie", "cztery", "stały", "stały", "dwie", "dwie", "jedna")))
N_SW, N_DIAG, N_SES, N_SONDA = 12, 20, 2, 60


def testy(zest, seed, n_sw=N_SW):
    """Niewidziane światy: 2 sesje po 20 pchnięć diagnostycznych i 60 odłożonych pchnięć z losowych stanów na świat."""
    f = OUT / "dane" / f"s{seed}_test_{list(ZEST).index(zest)}.npz"
    if not f.exists():
        rng, D = np.random.default_rng([seed, 222, list(ZEST).index(zest)]), dict(U=[], SX=[], SY=[], X=[], Y=[])
        for j in range(n_sw):
            u = np.zeros(6); zm = list(ZEST[zest]); u[zm] = rng.uniform(-1, 1, len(zm))
            s = 900_000_000 + 1000 * seed + 100 * list(ZEST).index(zest) + 2 * j
            S = [pchniecia(u, rng, N_DIAG, s) for _ in range(N_SES)]
            w, k = swiat(u, s + 1)
            x, y = T.E16.sonda(w, k, rng, N_SONDA + 15)
            assert len(x) >= N_SONDA
            for q, v in zip(("U", "SX", "SY", "X", "Y"), (u, [a[0] for a in S], [a[1] for a in S], x[:N_SONDA], y[:N_SONDA] / SK)):
                D[q].append(v)
        f.parent.mkdir(parents=True, exist_ok=True)
        T.zapisz_npz(f, **{q: np.array(v) for q, v in D.items()})
    return dict(np.load(f))


# ---------------------------------------------------------------- model: proces Gaussa (część wspólna) + ukryte osie, liczone razem
blad = lambda E: np.minimum((E ** 2).sum(-1), 50)
ALFA, KOSZT_OSI, KMAX_OSI, KROK_T, T0, KS = 0.1, 0.02, 6, 50, 100, (0, 1, 2, 5, 10, 20)
STALE, RHO, BLOK_CV, TEMP = (0, 1, 2, 3, 4, 6), 0.3, 25, float(os.environ.get("E21_TEMP", 0.8))  # TEMP: patrz PREREG
SIATKA = [(l, lam) for l in (1.0, 1.5, 2.5) for lam in (0.1, 0.3, 1.0)]
SKALA_X = np.array([1.0, 1.1, 1.0, 1.0, 1.0, 1.0, 0.6, 0.3])  # podwójny rozrzut położenia, jedność dla kierunków, rozrzut punktu styku i długości (losowe pchnięcia)


def fi(X):
    """Cechy wpływu osi: stała i osiem cech pchnięcia. Niezmienne przez całe życie, więc osie zachowują sens."""
    return np.concatenate([np.ones((*X.shape[:-1], 1)), X], -1)


def fi2(X):
    return np.concatenate([fi(X)] + [X[..., i : i + 1] * X[..., i:] for i in range(8)], -1)


def jadro(A, B, l):
    a, b = A / SKALA_X / l, B / SKALA_X / l
    return np.exp(-0.5 * np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1) - 2 * a @ b.T, 0))


def cv(A, al):
    """Reszty przy pominięciu bloku 25 kolejnych pchnięć (wzór zamknięty): sąsiednie pchnięcia z tego samego świata nie mogą zdradzić odpowiedzi."""
    e = np.empty_like(al)
    for i in range(0, len(al), BLOK_CV):
        q = slice(i, i + BLOK_CV)
        e[q] = np.linalg.solve(A[q, q], al[q])
    return e


class Przeszlosc:
    """Wspólne dla wszystkich uczniów: przeżyte pchnięcia, jądro i jego parametry wybrane na nich (walidacja blokowa)."""

    def __init__(s, X, Y):
        s.X, s.F, s.m = X, fi(X), np.clip(Y, -5, 5).mean(0)
        s.Y = np.clip(Y, -5, 5) - s.m
        naj = np.inf
        for l in sorted({q[0] for q in SIATKA}):
            K = jadro(X, X, l)
            for lam in [q[1] for q in SIATKA if q[0] == l]:
                A = np.linalg.inv(K + lam * np.eye(len(X)))
                e = cv(A, A @ s.Y)
                b = blad(e).mean()
                if b < naj:
                    naj, s.K, s.l, s.lam, s.e0, s.A = b, K, l, lam, e, A
        s.sk = np.sqrt(np.minimum(s.e0 ** 2, 50 * np.median(s.e0 ** 2, 0)).mean(0))


class Osie:
    """Uczeń o K osiach. Wpływ osi na skutek pchnięcia g_k(x) to gładka funkcja (jądro RHO·K). Na zmianę: (1) wspólna regresja części wspólnej i wpływów, (2) podział życia na odcinki i c."""

    def __init__(s, K, h=1 / 40):
        s.K, s.h, s.seg, s.C, s.P = K, h, [], np.zeros((0, K)), None

    def _regresja(s, P):
        """Przy danych c: wagi α oraz, z pominięciem własnego bloku 25 pchnięć, reszta po części wspólnej s.r i wpływy osi s.H (wybielone)."""
        s.P, n, kow = P, len(P.X), s.C @ s.C.T
        for a, z, m, MM in s.seg:  # niepewność c: w tym samym odcinku E[c·c'] jest większe niż iloczyn średnich
            kow[a:z, a:z] += np.trace(MM) - m @ m
        A = np.linalg.inv(P.K * (1 + RHO * kow) + P.lam * np.eye(n)) if s.K else P.A
        s.al = A @ P.Y
        B, H = np.empty((n, 3)), np.empty((n, 3, s.K))
        for i in range(0, n, BLOK_CV):
            q = slice(i, i + BLOK_CV)
            al = s.al - A[:, q] @ np.linalg.solve(A[q, q], s.al[q])
            al[q] = 0
            B[q] = P.K[q] @ al
            for k in range(s.K):
                H[q, :, k] = RHO * P.K[q] @ (s.C[:, k, None] * al)
        s.r, s.H = O.podstaw(P.Y - B, P.sk), H / P.sk[:, None]

    def _odcinki(s, H):
        s.seg = O.odcinki(TEMP * H, TEMP * s.r, s.h)
        return O.srednie(s.seg, len(H), H.shape[2])

    def ucz(s, P):
        n, stare = len(P.X), s.C.shape[1] if len(s.C) else 0
        if s.K and len(s.C) < n and stare:  # nowe pchnięcia: c z wpływów poznanych dotąd
            B, H = s.baza(P.X) - P.m, s.wplywy(P.X)
            s.r = O.podstaw(P.Y - B, P.sk)
            s.C = s._odcinki(H / P.sk[:, None])
        elif not stare:
            s.C = np.zeros((n, 0))
        K, s.K = s.K, stare
        while s.K < K:  # brakujące osie: kierunek z powtarzalnej w czasie struktury reszt
            s._regresja(P)
            e = s.r - np.einsum("nok,nk->no", s.H, s.C)
            nowa = O.wplyw(P.F, O.os_z_reszt(P.F, e)[0][None])
            s.C, s.K = s._odcinki(np.concatenate([s.H, nowa], 2)), s.K + 1
        for _ in range(0 if not K else 2 if stare == K else 5):
            s._regresja(P)
            s.C = s._odcinki(s.H)
            s.h = float(np.clip(len(s.seg) / (n + O.LMAX), 1 / 200, 1 / 10))
        s._regresja(P)

    def baza(s, X):
        return jadro(X, s.P.X, s.P.l) @ s.al + s.P.m

    def wplywy(s, X):
        """[m, 3, K] w jednostkach SK"""
        return RHO * np.einsum("mn,nk,no->mok", jadro(X, s.P.X, s.P.l), s.C, s.al, optimize=True)

    def c(s, H, r):
        """H, r wybielone → [n + 1, K]: ocena c przed każdym pchnięciem."""
        return O.filtr(TEMP * H, TEMP * r, s.h)

    def reszta(s, X, Y):
        return O.podstaw(Y - s.baza(X), s.P.sk)

    def okno(s):
        return s.H[-O.LMAX :], s.r[-O.LMAX :]

    def na_biezaco(s, X, Y):
        """Przewidywania kolejnych pchnięć, każde wyłącznie z wcześniejszych (wagi stałe, zmienia się tylko c)."""
        b = s.baza(X)
        if not s.K:
            return b
        H, (Ho, ro) = s.wplywy(X), s.okno()
        C = s.c(np.concatenate([Ho, H / s.P.sk[:, None]]), np.concatenate([ro, O.podstaw(Y - b, s.P.sk)]))
        return b + np.einsum("nok,nk->no", H, C[len(ro) : -1])


class Tworca:
    """CREATE. Obecny model (na początku bez osi) i dwaj kandydaci: z jedną i z dwiema osiami więcej. Każdy przewiduje pchnięcie, zanim je zobaczy.
    Oś nr j zostaje przyjęta, gdy kapitał zakładu o nią osiągnie 1/α_j (α_j = 6α/(π²j²), suma ≤ α), a ostatni średni zysk wynosi co najmniej KOSZT_OSI błędu. Przegrywający kandydat dostaje nową oś z bieżących reszt."""

    def __init__(s):
        s.mod, s.kand, s.zdarz, s.kapital, s.proby = Osie(0), [], [], [], 0

    K = property(lambda s: s.mod.K)

    def ucz(s, P):
        s.mod.ucz(P)
        rodzic = s.mod
        for i in range(2):
            if s.K + i + 1 > KMAX_OSI:
                break
            if i == len(s.kand):
                s.kand.append([None, O.Zaklad()])
            if s.kand[i][0] is None or s.kand[i][1].m <= 0:
                k = Osie(s.K + i + 1, rodzic.h)
                k.C, k.al, k.P = rodzic.C, rodzic.al, rodzic.P
                s.kand[i][0] = k
                s.proby += 1
            s.kand[i][0].ucz(P)
            rodzic = s.kand[i][0]

    def przezyj(s, t, X, Y, skala):
        """Błędy na pchnięciach t, t+1, … i liczba osi w użyciu przy każdym z nich."""
        M = [s.mod] + [k[0] for k in s.kand]
        B = [blad(Y - m.na_biezaco(X, Y)) for m in M]
        e, ile = np.zeros(len(X)), np.zeros(len(X), int)
        for i in range(len(X)):
            e[i], ile[i] = B[0][i], s.K
            for q, (_, z) in enumerate(s.kand):
                z.krok((B[q][i] - B[q + 1][i]) / (2 * skala))
            s.kapital.append((t + i, s.K, *[round(z.l / prog(s.K + q + 1), 3) for q, (_, z) in enumerate(s.kand)]))
            while s.kand and s.kand[0][1].l >= prog(s.K + 1) and s.kand[0][1].m >= KOSZT_OSI / 2:
                s.mod = s.kand.pop(0)[0]
                B.pop(0)
                s.zdarz.append(t + i)
        return e, ile


def prog(j):
    return np.log(np.pi ** 2 * j ** 2 / (6 * ALFA))


class Pomieszany(Osie):
    """G: tyle samo osi, liczb i obliczeń co K4, ale czas życia jest przestawiony: osie nie mogą uchwycić niczego, co trwa."""

    def ucz(s, P):
        n = len(P.X)
        p = np.random.default_rng(n).permutation(n)
        q = copy.copy(P)
        q.X, q.Y, q.F, q.K, q.A = P.X[p], P.Y[p], P.F[p], P.K[np.ix_(p, p)], P.A[np.ix_(p, p)]
        s.C, s.seg = np.zeros((0, s.K)), []
        super().ucz(q)
        o = np.argsort(p)[-O.LMAX :]
        s.ok = s.H[o], s.r[o]

    def okno(s):
        return s.ok


class Wyrocznia(Osie):
    """H: te same równania, ale c = prawdziwe właściwości."""

    def __init__(s, U, zm):
        super().__init__(len(zm))
        s.U = U[:, zm]

    def ucz(s, P):
        s.C = s.U[: len(P.X)]
        s._regresja(P)


class Bez(Osie):
    """Nauczony model z wybranymi osiami (pozostałe wyłączone)."""

    def __init__(s, M, osie):
        s.__dict__.update(M.__dict__)
        s.osie, s.K = osie, len(osie)

    def wplywy(s, X):
        return super().wplywy(X)[..., s.osie]


class Prosta:
    """F: klasyka bez ukrytych osi. Regresja grzbietowa reszty modelu K0 z wykładniczym zapominaniem; cechy: sama średnia reszt w układzie stołu albo pełne 9 cech. Pamięć i kara dobierane na przeżytych pchnięciach."""
    SIATKA = [(p, k) for p in (10, 20, 40) for k in (3.0, 10.0, 30.0)]

    def __init__(s, srednia):
        s.sr, s.naj, s.suma, s.stos = srednia, 4, np.zeros(9), 1.0

    def _H(s, F):
        if not s.sr:
            return np.einsum("...f,oq->...oqf", F, np.eye(3)).reshape(*F.shape[:-1], 3, -1)
        c, n, z, q = F[..., 3], F[..., 4], np.zeros(F.shape[:-1]), s.stos * SK[0] / SK[1]
        return np.stack([np.stack([c, n, z], -1), np.stack([-n * q, c * q, z], -1), np.stack([z, z, z + 1], -1)], -2)

    def przebieg(s, F, r, Fp=None, wszystkie=False):
        """Wybielona poprawka przed każdym pchnięciem, tylko z przeszłości; Fp: cechy pchnięć przewidywanych po każdym k → [k+1, m, 3]."""
        H, Hp, out = s._H(F), None if Fp is None else s._H(Fp), []
        for pam, kara in (s.SIATKA if wszystkie else [s.SIATKA[s.naj]]):
            A, b, L, o = np.zeros((H.shape[-1],) * 2), np.zeros(H.shape[-1]), 0.5 ** (1 / pam), []
            for t in range(len(F) + (Fp is not None)):
                w = np.linalg.solve(A + kara * np.eye(len(A)), b)
                o.append((Hp if Fp is not None else H[t]) @ w)
                if t < len(F):
                    A, b = L * A + H[t].T @ H[t], L * b + H[t].T @ r[t]
            out.append(np.array(o))
        return np.array(out) if wszystkie else out[0]


# ---------------------------------------------------------------- życie
def zyj(sc, seed, n, krok=KROK_T, zapis=None):
    """Całe dzieciństwo na bieżąco. Każdy uczeń przewiduje pchnięcie, zanim je zobaczy; nauka co `krok` pchnięć na wszystkim, co już przeżył."""
    X, Y, U, S = zycie(sc, seed, n)
    test, zm = testy(ZEST_SC[sc], seed), sorted(set(SCEN[sc][0]) | set(SCEN[sc][1]) | ({DR} if sc.startswith("S8") else set()))
    M = {**{f"K{k}": Osie(k) for k in STALE}, "CREATE": Tworca(), "G": Pomieszany(4), "H": Wyrocznia(U, zm)}
    PR = {"F średnia": Prosta(True), "F regresja": Prosta(False)}
    E, osi, w = {a: np.full(n, np.nan) for a in (*M, *PR)}, np.zeros(n, int), dict(ocena={})
    kam = {200, 500, 1000, n // 2, n} | ({350, 650} if n == 1000 else set())
    for t in range(T0, n + 1, krok):
        P_ = Przeszlosc(X[:t], Y[:t])
        for a in M.values():
            a.ucz(P_)
        for a in PR.values():
            a.stos = P_.sk[0] / P_.sk[1]
        if t in kam:
            w["ocena"][str(t)] = ocena(test, {**M, "CREATE": M["CREATE"].mod}, PR, zm)
        if t >= n:
            break
        z = min(t + krok, n)
        x, y = X[t:z], Y[t:z]
        C, K0 = M["CREATE"], M["K0"]
        for nm, a in M.items():
            if a is not C:
                E[nm][t:z] = blad(y - (a.baza(x) + np.einsum("nok,nk->no", a.wplywy(x), U[t:z][:, zm]) if nm == "H" else a.na_biezaco(x, y)))
        E["CREATE"][t:z], osi[t:z] = C.przezyj(t, x, y, float(np.nanmean(E["CREATE"][T0:t])) if t > T0 else float(blad(P_.e0).mean()))
        a0, b = max(0, t - O.LMAX), K0.baza(x)
        for nm, a in PR.items():
            p = a.przebieg(fi(X[a0:z]), np.concatenate([K0.r[a0:], O.podstaw(y - b, P_.sk)]), wszystkie=True)[:, t - a0 :]
            E[nm][t:z] = blad(y - b - P_.sk * p[a.naj])
            a.suma += [blad(y - b - P_.sk * q).sum() for q in p]
            a.naj = int(np.argmin(a.suma))
    # liczba osi wybrana PO całym życiu (nie tworzona w trakcie): najmniejsze K w granicach 2% najlepszego błędu przewidywania na bieżąco
    po = {k: float(np.nanmean(E[f"K{k}"][n // 2 :])) for k in STALE}
    M["CREATE"] = C = (T_ := M["CREATE"]).mod
    w.update(scenariusz=sc, seed=seed, n=n, bledy={a: np.round(v, 4).tolist() for a, v in E.items()}, osi=osi.tolist(), zdarzenia=T_.zdarz, K_koncowe=C.K, kapital=T_.kapital, propozycje=T_.proby, wybor_K=min(k for k in STALE if po[k] <= 1.02 * min(po.values())),
             granice_prawdziwe=(np.flatnonzero(np.diff(S)) + 1).tolist(), granice_robota=[int(q[0]) for q in C.seg[1:]], C=np.round(C.C, 3).tolist(), U=np.round(U[:, zm], 3).tolist(), zm=zm, kontrola=sprawdz(X, Y * SK), maks_m=float(np.hypot(*(Y * SK)[:, :2].T).max()), jadro=[P_.l, P_.lam])
    if C.K:  # wpływ usunięcia każdej osi i losowe osie z modelu K6
        dod = {}
        for k in range(C.K):
            dod[f"bez {k + 1}"] = Bez(C, [i for i in range(C.K) if i != k])
        dod["LOSOWE"] = Bez(M["K6"], sorted(np.random.default_rng([seed, 223]).choice(6, C.K, replace=False).tolist()))
        w["kontrole"] = ocena(test, dod, {}, zm, K0=M["K0"])
    w["sila_osi"] = {nm: np.sqrt((a.H ** 2 * a.C[:, None] ** 2).mean((0, 1))).tolist() for nm, a in M.items() if a.K and nm != "H"}  # średni wpływ każdej osi w jednostkach szumu
    if zapis is not None:
        zapis.update(M=M, PR=PR, P=P_)
    return w


def ocena(D, M, PR, zm, K0=None):
    """Błąd w niewidzianych światach po k = 0, 1, 2, 5, 10, 20 pchnięciach z pustą historią; średnia ze światów i sesji → {uczeń: [k]}."""
    n_sw, FX, FS, out = len(D["U"]), fi(D["X"]), fi(D["SX"]), {}
    pl = lambda q: q.reshape(-1, q.shape[-1])
    for nm, a in M.items():
        bX = a.baza(pl(D["X"])).reshape(D["Y"].shape)
        if not a.K:
            out[nm] = [float(blad(D["Y"] - bX).mean())] * len(KS)
            continue
        HX = a.wplywy(pl(D["X"])).reshape(*D["Y"].shape, a.K)
        if nm == "H":
            out[nm] = [float(blad(D["Y"] - bX - np.einsum("jnok,jk->jno", HX, D["U"][:, zm])).mean())] * len(KS)
            continue
        rS, HS = a.reszta(pl(D["SX"]), pl(D["SY"])).reshape(D["SY"].shape), (a.wplywy(pl(D["SX"])) / a.P.sk[:, None]).reshape(*D["SY"].shape, a.K)
        out[nm] = np.mean([[blad(D["Y"][j] - bX[j] - HX[j] @ c).mean() for c in a.c(HS[j, q], rS[j, q])[list(KS)]] for j in range(n_sw) for q in range(N_SES)], 0).tolist()
    K0 = K0 or M.get("K0")
    if PR:
        bX, rS = K0.baza(pl(D["X"])).reshape(D["Y"].shape), K0.reszta(pl(D["SX"]), pl(D["SY"])).reshape(D["SY"].shape)
        for nm, a in PR.items():
            out[nm] = np.mean([blad(D["Y"][j] - bX[j] - K0.P.sk * a.przebieg(FS[j, q], rS[j, q], FX[j])[list(KS)]).mean(-1) for j in range(n_sw) for q in range(N_SES)], 0).tolist()
    return out


def interwencje(D, M, zm):
    """Znaczenie osi. c: ocena po 40 pchnięciach w świecie, w którym zmieniono JEDNĄ właściwość (±0,8) wobec świata środkowego. cos: podobieństwo wpływu osi na skutki do wpływu prawdziwej właściwości (model H)."""
    X, sk = D["X"].reshape(-1, 8), M["H"].P.sk[:, None]
    g = lambda a: (a.wplywy(X) / sk).reshape(-1, a.K)
    n = lambda v: v / (np.linalg.norm(v, axis=0) + 1e-12)
    return {nm: dict(c=[a.c(a.wplywy(x) / a.P.sk[:, None], a.reszta(x, y))[-1].tolist() for x, y in zip(D["IX"], D["IY"])], cos=(n(g(a)).T @ n(g(M["H"]))).tolist()) for nm, a in M.items() if a.K and nm in ("K1", "K2", "K4", "CREATE")}


def dane_interwencji(seed, zm):
    f = OUT / "dane" / f"s{seed}_int_{len(zm)}.npz"
    if not f.exists():
        rng, IX, IY = np.random.default_rng([seed, 224]), [], []
        for q in range(2 * len(zm) + 1):
            u = np.zeros(6)
            if q:
                u[zm[(q - 1) // 2]] = 0.8 * (-1) ** q
            x, y = pchniecia(u, rng, 40, 950_000_000 + 1000 * seed + 20 * len(zm) + q)
            IX.append(x); IY.append(y)
        T.zapisz_npz(f, IX=np.array(IX), IY=np.array(IY))
    return dict(np.load(f))


def stary_odkryty(X, Y, D, seed):
    """Odniesienie: dokładnie ODKRYTY z E17-4/E20 (zespół sieci, jedna zmienna, siatka 9 wartości) na tych samych pchnięciach → błąd sieci bez kontekstu i ODKRYTEGO dla każdego k."""
    import E17_4_odkryty as Q
    n = len(X)
    T.KROKI["e21"] = 12 * n
    W = torch.tensor(np.random.default_rng([seed, 174, 9]).poisson(1.0, (n, T.E_)).T.copy(), dtype=torch.long)
    mix = T.Kon(seed, T.E15.lr_body("PR"), "MIX")
    T.trenuj(mix, X, Y * SK, np.zeros(n), W, 12 * n, seed)
    odk, _ = Q.ucz("PR", seed, "e21", mix, X, Y * SK, W)

    @torch.no_grad()
    def e(M, j, c):
        x = T.T32(D["X"][j]).expand(T.E_, -1, -1)
        return float(blad(D["Y"][j] - M.przod(x, None if c is None else torch.full((T.E_, x.shape[1], 1), float(c)))[0].mean(0).numpy()).mean())
    c = lambda j, q, k: 0.0 if not k else float(Q.filtr(Q.wiar(odk, D["SX"][j, q][None, :k], D["SY"][j, q][None, :k] * SK))[0] @ Q.SI)
    J = range(len(D["U"]))
    return dict(siec=[np.mean([e(mix, j, None) for j in J])] * len(KS), odkryty=[float(np.mean([e(odk, j, c(j, q, k)) for j in J for q in range(N_SES)])) for k in KS])


def jednostka(a):
    import json, pickle, time
    sc, seed, n, kat = a
    torch.set_num_threads(1)
    f = Path(kat) / f"{sc.split()[0]}_{n}_s{seed}.json"
    if not f.exists():
        t0 = time.time()
        z, w = {}, None
        w = zyj(sc, seed, n, KROK_T if n <= 1000 else 4 * KROK_T, z)
        if sc[:2] in ("S3", "S4"):
            M, P_ = z["M"], z["P"]
            w["interwencje"] = interwencje({**testy(ZEST_SC[sc], seed), **dane_interwencji(seed, w["zm"])}, M, w["zm"])
            (f.parent / "modele").mkdir(parents=True, exist_ok=True)
            for a_ in M.values():
                a_.P = copy.copy(a_.P); a_.P.K = a_.P.A = None
            pickle.dump(dict(M=M, PR=z["PR"]), open(f.parent / "modele" / (f.stem + ".pkl"), "wb"))
        if sc[:2] in ("S2", "S3", "S4") and n == 1000:
            X, Y, *_ = zycie(sc, seed, n)
            w["stary"] = stary_odkryty(X, Y, testy(ZEST_SC[sc], seed), seed)
        w["czas_s"] = time.time() - t0
        f.parent.mkdir(parents=True, exist_ok=True)
        Path(str(f) + ".tmp").write_text(json.dumps(w, ensure_ascii=False)); os.replace(str(f) + ".tmp", f)
    return f.name


if __name__ == "__main__":
    import argparse, time
    from multiprocessing import Pool
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["bieg"])
    ap.add_argument("--ziarna", default="480-503")
    ap.add_argument("--sc", default=",".join(q.split()[0] for q in SCEN))
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--kat", default=str(OUT / "bieg"))
    ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args()
    z0, z1 = map(int, a.ziarna.split("-"))
    Z, t0 = [(sc, s, a.n, a.kat) for s in range(z0, z1 + 1) for sc in SCEN if sc.split()[0] in a.sc.split(",")], time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} E21 {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
