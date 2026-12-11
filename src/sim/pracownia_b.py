"""Gra „Pracownia”, wersja 0b (po decyzji użytkownika z 2026-12-10 „Popraw grę”). Różnice wobec `pracownia.py` (wersja 0):

1. ZAPAS NEUTRALNY: zawsze ten sam pełny zestaw 24 typów klocków, po jednym — nic w nim nie zależy od prawa (zero przecieku).
2. JEDEN wiersz przykładu; uczeń wypełnia wiersze 2 i 3 (sześć różnych klocków). Szansa losowego ucznia spada sama (ok. gęstość²),
   więc losowego trzyma w ryzach dobór praw (P_MAX), a nie dobieranie zapasu.
3. PYTANIE: dowolne trzy różne klocki z pełnego zestawu na podkładce; lampa mówi, czy trójka spełnia formułę. Próba zapala lampę
   tylko wtedy, gdy WSZYSTKIE linie są dobre, więc pytanie o jedną trójkę mówi coś innego niż próba.
4. Głębokość 3 w grze.
5. Rodziny odkładane w rotacji (T4): tylko naprawdę osobne — KOLEJNOSC, LICZBA, MIEJSCE.

Gramatyka (literały, formy), sędzia (`Prawo.plansze`) i lampa pytań (`Prawo.rzedy`) są te same co w wersji 0.
"""
from multiprocessing import Pool

import numpy as np

from src.sim.pracownia import ATR, FORMY, GLEB, K, LIT, META, N, N3, RODZINY, TR, TYPY, Prawo, ind, prawda, skrot_tablic

D3 = (TR[:, 0] != TR[:, 1]) & (TR[:, 1] != TR[:, 2]) & (TR[:, 0] != TR[:, 2])  # trójki z trzech różnych typów
M3 = (1 << TR[:, 0]) | (1 << TR[:, 1]) | (1 << TR[:, 2])  # maska typów trójki
PARY = np.array([(x, y) for x in range(N) for y in range(N) if x != y])  # 552 pary (pole wiersza 2, pole wiersza 3) w kolumnie
MP = (1 << PARY[:, 0]) | (1 << PARY[:, 1])
QTR = np.flatnonzero(D3)  # 12 144 możliwe pytania
N_WYP = 24 * 23 * 22 * 21 * 20 * 19  # 96 909 120 wypełnień (uporządkowane szóstki różnych typów)
P_MAX = 0.015  # największa dopuszczalna szansa trafienia losowego ucznia na próbę (wtedy kryterium w 30 próbach < 1/10 000)
OSOBNE = ("KOLEJNOSC", "LICZBA", "MIEJSCE")


def wypelnienie(tab, z, e, rng):
    """Losowe poprawne wypełnienie wierszy 2 i 3 (sześć różnych typów) dla formuły `tab` w zakresie z przy przykładzie e.
    Szuka do skutku, więc None znaczy dokładnie: takiego wypełnienia nie ma."""
    if z != 1:
        idx = np.flatnonzero(tab & D3)
        if len(idx) == 0 or not tab[ind(*e)]:
            return None
        for a in idx[rng.permutation(len(idx))]:
            ok = (M3[idx] & M3[a]) == 0
            if z == 2:
                ok &= tab[ind(e[None, :], TR[a][None, :], TR[idx])].all(1)
            if ok.any():
                return np.vstack([TR[a], TR[rng.choice(idx[ok])]])
        return None
    kol = [np.flatnonzero(tab[ind(e[c], PARY[:, 0], PARY[:, 1])]) for c in range(3)]
    if min(map(len, kol)) == 0:
        return None
    for i0 in kol[0][rng.permutation(len(kol[0]))]:
        k1 = kol[1][(MP[kol[1]] & MP[i0]) == 0]
        wolne = ((MP[k1][:, None] | MP[i0]) & MP[kol[2]][None, :]) == 0
        if wolne.any():
            x, y = np.argwhere(wolne)[rng.integers(wolne.sum())]
            return PARY[[i0, k1[x], kol[2][y]]].T.copy()
    return None


def ile_poprawnych(tab, z, e):
    """Dokładna liczba poprawnych wypełnień (z N_WYP) dla formuły `tab`, zakresu z i przykładu e."""
    if z != 1:
        idx = np.flatnonzero(tab & D3)
        if len(idx) == 0 or not tab[ind(*e)]:
            return 0
        n = 0
        for a in idx:
            ok = (M3[idx] & M3[a]) == 0
            if z == 2:
                ok &= tab[ind(e[None, :], TR[a][None, :], TR[idx])].all(1)
            n += int(ok.sum())
        return n
    m = [MP[np.flatnonzero(tab[ind(e[c], PARY[:, 0], PARY[:, 1])])] for c in range(3)]
    n = 0
    for a in m[0]:
        u = a | m[1][(m[1] & a) == 0]
        n += int(((u[:, None] & m[2][None, :]) == 0).sum())
    return n


class PrawoB(Prawo):
    def przyklad(s, rng, proby=20):
        """Wiersz przykładu: spełnia prawo (wiersz / plansza) albo da się dokończyć w kolumnach; zawsze istnieje poprawne wypełnienie."""
        if len(s.idx) == 0:
            return None
        for _ in range(proby):
            e = TR[rng.choice(s.idx)] if s.z != 1 else TR[rng.choice(s.idx, 3)][:, 0]
            if wypelnienie(s.tab, s.z, e, rng) is not None:
                return e
        return None


class PlusB:
    """G⁺ w wersji 0b (znane tylko generatorowi): LUSTRO_KOL — wiersz 3 powtarza wiersz 1 co do atrybutu, a wiersz 2 różni się od niego
    w każdej kolumnie; SASIEDNIE — każdy wiersz to poprzedni przesunięty cyklicznie o d pól (co do atrybutu)."""
    z = -1

    def __init__(s, rodzaj, atr, d=1):
        s.rodzaj, s.a, s.d, s.czesci = rodzaj, list(ATR).index(atr), d, None
        s.opis = f"G+ {rodzaj}({atr}{', ' + str(d) if rodzaj == 'SASIEDNIE' else ''})"

    def plansze(s, B):
        x = TYPY[B][..., s.a]
        if s.rodzaj == "LUSTRO_KOL":
            return (x[:, 2] == x[:, 0]).all(1) & (x[:, 1] != x[:, 0]).all(1)
        return (x[:, 1] == np.roll(x[:, 0], s.d, 1)).all(1) & (x[:, 2] == np.roll(x[:, 1], s.d, 1)).all(1)

    def rzedy(s, t, e):
        """Pytanie przy prawie spoza gramatyki: czy ta trójka mogłaby stać w wierszu 2 pod przykładem e (czyli czy istnieje wiersz 3, z którym plansza spełni prawo).
        Do 2026-12-11 lampa mówiła tu zawsze TAK, więc pytanie nic nie dawało — patrz findings 1zw."""
        x, w = TYPY[t][..., s.a], TYPY[np.asarray(e)][:, s.a]
        return (x != w).all(1) if s.rodzaj == "LUSTRO_KOL" else (x == np.roll(w, s.d)).all(1)

    def przyklad(s, rng):
        return rng.integers(N, size=3)


G_PLUS_B = [PlusB("LUSTRO_KOL", a) for a in ("kolor", "ksztalt")] + [PlusB("SASIEDNIE", a, d) for a in ("kolor", "ksztalt") for d in (1, 2)]


def _flagi(ne, nD, p_max=P_MAX):
    """Grywalność z dokładnych liczności: ne[e, …] — ile par (x ≠ y) dopełnia kolumnę zaczynającą się typem e; nD — ile trójek różnych typów
    spełnia formułę. Szansa losowego: wiersz ≈ (nD / 12 144)², kolumna ≈ (średni udział dopełnień)³; plansza — nie więcej niż mniejsza z nich."""
    s = ne.sum(0)
    pk = np.where(s > 0, (ne ** 2).sum(0) / np.maximum(s, 1) / len(PARY), 1.0) ** 3
    pw = (nD / len(QTR)) ** 2
    return ((nD >= 2) & (pw <= p_max)).astype(np.uint8) | (((s > 0) & (pk <= p_max)).astype(np.uint8) << 1) | (((nD >= 2) & (s > 0) & (np.minimum(pw, pk) <= p_max)).astype(np.uint8) << 2)


def _skroty(a):
    return skrot_tablic(prawda(LIT, *a))


class PrzestrzenB:
    """Grywalne prawa G do głębokości 3: klasy równoważne (różne tablice prawdy) × zakresy, ułożone od najkrótszych.
    Tablice: z, i, j, k (−1 = brak), f (kod formy), g (głębokość); n12 — ile praw ma głębokość ≤ 2; liczby — rozmiary po drodze."""
    POLA = ("z", "i", "j", "k", "f", "g")

    def __init__(s, plik=None, log=print, procesy=6, p_max=P_MAX):
        s.p_max = p_max
        if plik is not None and plik.exists():
            d = np.load(plik, allow_pickle=True)
            if d["lit"].tobytes() == np.packbits(LIT).tobytes() and float(d["p_max"] if "p_max" in d else P_MAX) == p_max:
                s.__dict__.update({k: d[k] for k in s.POLA}, n12=int(d["n12"]), liczby=d["liczby"].item())
                return
        Lf, Le = LIT.astype(np.float32), LIT.astype(np.float32).reshape(K, N, N * N)
        M2 = TR[:, 1] != TR[:, 2]
        N1e = (LIT & M2).reshape(K, N, N * N).sum(2).T.astype(np.float32)
        N2e = np.matmul((LIT & M2).astype(np.float32).reshape(K, N, N * N).transpose(1, 0, 2), Le.transpose(1, 2, 0))
        N1D, N2D = (LIT & D3).sum(1).astype(np.float32), (LIT & D3).astype(np.float32) @ Lf.T
        iu = np.triu_indices(K, 1)
        I = [np.arange(K), iu[0], iu[0]]
        J = [-np.ones(K, int), iu[1], iu[1]]
        Kk = [-np.ones(K, int), -np.ones(len(iu[0]), int), -np.ones(len(iu[0]), int)]
        F = [np.zeros(K, int), np.ones(len(iu[0]), int), 2 * np.ones(len(iu[0]), int)]
        Fl = [_flagi(N1e, N1D, p_max), _flagi(N2e, N2D, p_max)[iu], _flagi(N1e[:, :, None] + N1e[:, None, :] - N2e, N1D[:, None] + N1D[None, :] - N2D, p_max)[iu]]
        for i in range(K - 2):  # głębokość 3: liczności z wzoru włączeń i wyłączeń, bez budowania tablic
            N3e = np.matmul((LIT & LIT[i] & M2).astype(np.float32).reshape(K, N, N * N).transpose(1, 0, 2), Le.transpose(1, 2, 0))
            N3d = (LIT & LIT[i] & D3).astype(np.float32) @ Lf.T
            ni, nij, nik, njk, nj, nk = N1e[:, i][:, None, None], N2e[:, i, :][:, :, None], N2e[:, i, :][:, None, :], N2e, N1e[:, :, None], N1e[:, None, :]
            di, dij, dik, djk, dj, dk = N1D[i], N2D[i][:, None], N2D[i][None, :], N2D, N1D[:, None], N1D[None, :]
            formy = [(N3e, N3d), (ni + nj + nk - nij - nik - njk + N3e, di + dj + dk - dij - dik - djk + N3d), (nij + nk - N3e, dij + dk - N3d), (nik + nj - N3e, dik + dj - N3d),
                     (njk + ni - N3e, djk + di - N3d), (nik + njk - N3e, dik + djk - N3d), (nij + njk - N3e, dij + djk - N3d), (nij + nik - N3e, dij + dik - N3d)]
            m = np.triu(np.ones((K, K), bool), 1)
            m[:i + 1] = False
            for kd, (ne, nD) in enumerate(formy):
                fl = _flagi(ne, nD, p_max)
                jj, kk = np.nonzero(m & (fl > 0))
                I.append(np.full(len(jj), i)), J.append(jj), Kk.append(kk), F.append(np.full(len(jj), kd + 3)), Fl.append(fl[jj, kk])
        I, J, Kk, F, Fl = (np.concatenate(x) for x in (I, J, Kk, F, Fl))
        gr = Fl > 0
        s.liczby = dict(zapisow={g: int(3 * n) for g, n in ((1, K), (2, 2 * len(iu[0])), (3, 8 * K * (K - 1) * (K - 2) // 6))},
                        grywalnych_zapisow={int(g): [int(((Fl[GLEB[F] == g] >> z) & 1).sum()) for z in range(3)] for g in (1, 2, 3)})
        I, J, Kk, F, Fl = (x[gr] for x in (I, J, Kk, F, Fl))
        log(f"grywalnych formuł (przed łączeniem równoważnych): {len(I)}")
        kaw = [(I[a:a + 4000], J[a:a + 4000], Kk[a:a + 4000], F[a:a + 4000]) for a in range(0, len(I), 4000)]
        with Pool(procesy) as pool:
            H = np.concatenate(pool.map(_skroty, kaw, chunksize=8))
        _, pierwszy = np.unique(H, return_index=True)  # formuły są ułożone od najkrótszych: klasa dostaje najkrótszy zapis
        u = np.sort(pierwszy)
        s.z = np.concatenate([np.full(int(((Fl[u] >> z) & 1).sum()), z) for z in range(3)]).astype(np.int8)
        s.i, s.j, s.k, s.f = (np.concatenate([x[u][((Fl[u] >> z) & 1) > 0] for z in range(3)]) for x in (I.astype(np.int16), J.astype(np.int16), Kk.astype(np.int16), F.astype(np.int8)))
        s.g = GLEB[s.f].astype(np.int8)
        kol = np.argsort(s.g, kind="stable")
        for p in s.POLA:
            setattr(s, p, getattr(s, p)[kol])
        s.n12 = int((s.g <= 2).sum())
        s.liczby["grywalnych_praw"] = {int(g): [int(((s.g == g) & (s.z == z)).sum()) for z in range(3)] for g in (1, 2, 3)}
        if plik is not None:
            np.savez_compressed(plik, lit=np.packbits(LIT), p_max=p_max, n12=s.n12, liczby=np.array(s.liczby, dtype=object), **{p: getattr(s, p) for p in s.POLA})

    def tab(s, h):
        return FORMY[s.f[h]](LIT[s.i[h]], LIT[s.j[h]], LIT[s.k[h]])

    def prawo(s, h):
        p = PrawoB.z_formuly(int(s.z[h]), int(s.i[h]), int(s.j[h]), int(s.k[h]), int(s.f[h]))
        return p

    def linie(s, h, linie, kawalek=1_000_000):
        """Prawdziwość formuł praw h na liniach (numerach trójek): [len(h), len(linie)]."""
        L = LIT[:, np.asarray(linie)]
        return np.concatenate([prawda(L, s.i[h[a:a + kawalek]], s.j[h[a:a + kawalek]], s.k[h[a:a + kawalek]], s.f[h[a:a + kawalek]]) for a in range(0, len(h), kawalek)]) if len(h) else np.zeros((0, len(linie)), bool)

    def lampa(s, h, B):
        """Co prawa h przewidują dla planszy B (3×3): wszystkie wiersze / kolumny / jedno i drugie."""
        T = s.linie(h, np.concatenate([ind(B[:, 0], B[:, 1], B[:, 2]), ind(B[0], B[1], B[2])]))
        w, k, z = T[:, :3].all(1), T[:, 3:].all(1), s.z[h]
        return np.where(z == 0, w, np.where(z == 1, k, w & k))


def podzial(P, rot=0, seed=0, rodziny=OSOBNE):
    """Warstwy testu dla „mózgu” (kody w ETYKIETY): T4 — rodzina rodziny[rot] odłożona w całości (walidacyjna: następna w rotacji; domyślnie rotacja po trzech
    naprawdę osobnych rodzinach, rodziny=RODZINY daje pełną rotację po siedmiu); T0 = „trening” na nowych planszach; T3b — głębokość 3;
    T1 — kolor żółty jako parametr (walidacja: kolor zielony jako parametr); T2 — odłożone trójki rodzina × atrybut × zakres; T3a — odłożone
    złożenia głębokości 2; reszta — trening."""
    fam = np.array([RODZINY.index(m["rodzina"]) for m in META] + [-1])
    atr = np.array([list(ATR).index(m["atrybut"]) for m in META] + [0])
    kolor = lambda v: np.array([m["rodzina"] in ("LICZBA", "MIEJSCE") and m["atrybut"] == "kolor" and m["param"][0] == v or m["rodzina"] == "WARUNEK" and ((m["atrybut"], m["param"][0]) == ("kolor", v) or m["param"][1:] == ("kolor", v))
                                for m in META] + [False])
    zolty, prog2 = kolor(3), kolor(1)  # T1: żółty jako parametr; walidacja T1: zielony jako parametr
    U = np.random.default_rng([seed, 31]).random((len(RODZINY), len(ATR), 3))
    L = np.stack([P.i, P.j, P.k]).astype(int)  # −1 trafia w dopisany pusty literał
    jest = L >= 0
    ma = lambda cecha: (cecha[L] & jest).any(0)
    u2 = np.where(jest, U[fam[L], atr[L], P.z[None, :].astype(int)], 1.0).min(0)
    u3 = ((P.i.astype(np.int64) * 7919 + P.j.astype(np.int64) * 104729 + P.f * 31 + P.z * 17 + seed * 1009) * 2654435761 % 2 ** 32) / 2 ** 32
    t, v = RODZINY.index(rodziny[rot]), RODZINY.index(rodziny[(rot + 1) % len(rodziny)])
    return np.select([ma(fam == t), ma(fam == v), P.g == 3, ma(zolty), ma(prog2), u2 < 0.1, u2 < 0.15, (P.g == 2) & (u3 < 0.2), (P.g == 2) & (u3 < 0.3)], [1, 2, 3, 4, 5, 6, 7, 8, 9], 0).astype(np.int8)


ETYKIETY = ("trening", "T4", "wal_T4", "T3b", "T1", "wal_T1", "T2", "wal_T2", "T3a", "wal_T3a")


def indeks_pokrycia(P, et, trojki=True):
    """Dla każdego prawa: najmniejsza (po jego literałach i trójkach rodzina × atrybut × zakres) liczba praw TRENINGOWYCH z tą częścią.
    trojki=False: tylko literały (zmienia się także wewnątrz T2, gdzie indeks z trójkami jest z definicji zerem)."""
    fam = np.array([RODZINY.index(m["rodzina"]) for m in META] + [0])
    atr = np.array([list(ATR).index(m["atrybut"]) for m in META] + [0])
    L = np.stack([P.i, P.j, P.k]).astype(int)
    jest = L >= 0
    tr = (fam[L] * 3 + atr[L]) * 3 + P.z[None, :]
    tren = et == 0
    il = np.bincount(L[:, tren][jest[:, tren]], minlength=K + 1)
    it = np.bincount(tr[:, tren][jest[:, tren]], minlength=len(RODZINY) * 9)
    return np.where(jest, np.minimum(il[L], it[tr]) if trojki else il[L], 10 ** 9).min(0)
