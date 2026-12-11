"""Gra „Pracownia” — wersja tekstowa (etap 0, bez modelu językowego): świat klocków, gramatyka praw G, sędzia, generator rund.

Świat: klocek = typ 0..23 (kolor 4 × kształt 3 × rozmiar 2) + ukryta masa (bit; w etapie 0 żadne prawo jej nie używa).
Plansza 3×3: dwa górne wiersze to przykłady, trzeci wiersz uczeń wypełnia trzema z 9 klocków zapasu (504 wypełnienia).
Prawo z gramatyki G = (zakres, formuła): formuła to 1–3 literały (atom albo NIE atom) złączone I / LUB i mówi o TRÓJCE klocków;
zakres mówi, które trójki planszy muszą ją spełniać: 0 = każdy wiersz, 1 = każda kolumna, 2 = „plansza” = wiersze i kolumny naraz.
Ruch-pytanie: trzy klocki zapasu w rzędzie na podkładce — lampa mówi, czy ta trójka spełnia formułę (zakres nie gra roli).
Sędzia to kod (`Prawo.plansze`), nigdy model językowy; akceptuje każde poprawne wypełnienie.
"""
import itertools
import zlib

import numpy as np

ATR = {"kolor": ("czerwony", "zielony", "niebieski", "zolty"), "ksztalt": ("kostka", "walec", "plytka"), "rozmiar": ("maly", "duzy")}
RODZINY = ("STALE", "ROZNE", "KOLEJNOSC", "LICZBA", "MIEJSCE", "ODWZOROWANIE", "WARUNEK")
ZAKRESY = ("wiersz", "kolumna", "plansza")
N = 24
N3 = N ** 3
TYPY = np.array(list(itertools.product(range(4), range(3), range(2))))  # typ → (kolor, kształt, rozmiar)
TR = np.array(list(itertools.product(range(N), repeat=3)))  # numer trójki → trzy typy
PERM = np.array(list(itertools.permutations(range(9), 3)))  # 504 wypełnienia: które klocki zapasu na pola 1, 2, 3
PMAX = PERM.max(1)
MAKS_POPRAWNYCH = 6  # najwyżej tyle poprawnych wypełnień na rundę (pokrętło bezpieczeństwa: losowy uczeń < 1/10 000)
MIN_ROZNYCH = 2  # co najmniej tyle RÓŻNYCH (co do typów) poprawnych wypełnień


def ind(a, b, c):
    return (a * N + b) * N + c


def kod(k, s, r):
    return (k * 3 + s) * 2 + r


def _atomy():
    X = {a: TYPY[:, i][TR] for i, a in enumerate(ATR)}  # wartości atrybutu na trzech polach każdej trójki
    out = []
    add = lambda rodz, atr, par, tab: out.append(dict(rodzina=rodz, atrybut=atr, param=par, tab=tab))
    for a, w in ATR.items():
        x, n = X[a], len(w)
        add("STALE", a, (), (x[:, 0] == x[:, 1]) & (x[:, 1] == x[:, 2]))
        if n >= 3:
            add("ROZNE", a, (), (x[:, 0] != x[:, 1]) & (x[:, 1] != x[:, 2]) & (x[:, 0] != x[:, 2]))
        if n == 2:  # atrybut uporządkowany: nie maleje (kier = 1) albo nie rośnie w prawo, i nie jest stały
            for kier in (1, -1):
                add("KOLEJNOSC", a, (kier,), (kier * (x[:, 1] - x[:, 0]) >= 0) & (kier * (x[:, 2] - x[:, 1]) >= 0) & (x[:, 0] != x[:, 2]))
        else:  # atrybut bez porządku: ukryty porządek cykliczny (parametr do odkrycia), każde pole to następnik poprzedniego
            for reszta in itertools.permutations(range(1, n)):
                c, nast = (0,) + reszta, np.empty(n, int)
                for i in range(n):
                    nast[c[i]] = c[(i + 1) % n]
                add("KOLEJNOSC", a, c, (x[:, 1] == nast[x[:, 0]]) & (x[:, 2] == nast[x[:, 1]]))
        for v in range(n):
            ile = (x == v).sum(1)
            for op, k in (("=", 0), ("=", 1), ("=", 2), ("=", 3), ("<=", 1)):  # pozostałe progi to negacje tych
                add("LICZBA", a, (v, op, k), ile == k if op == "=" else ile <= k)
            for p in range(3):
                add("MIEJSCE", a, (v, p), x[:, p] == v)
        if n == 2:  # trzecie pole wynika z dwóch pierwszych: takie same → v, różne → druga wartość
            for v in range(2):
                add("ODWZOROWANIE", a, ("xor", v), x[:, 2] == np.where(x[:, 0] == x[:, 1], v, 1 - v))
        else:  # dwa takie same dają taki sam, dwa różne dają inny niż oba
            add("ODWZOROWANIE", a, ("trzeci",), np.where(x[:, 0] == x[:, 1], x[:, 2] == x[:, 0], (x[:, 2] != x[:, 0]) & (x[:, 2] != x[:, 1])))
    for a in ATR:  # WARUNEK: jeśli pierwszy klocek ma a = v, to cała trójka ma b = w
        for v in range(len(ATR[a])):
            for b in ATR:
                if b != a:
                    for w in range(len(ATR[b])):
                        add("WARUNEK", a, (v, b, w), (X[a][:, 0] != v) | (X[b] == w).all(1))
    return out


def _literaly():
    tabs, meta, widziane = [], [], set()
    for neg in (False, True):
        for a in _atomy():
            t = ~a["tab"] if neg else a["tab"]
            if t.tobytes() in widziane or t.all() or not t.any():
                continue
            widziane.add(t.tobytes())
            tabs.append(t)
            meta.append(dict(rodzina=a["rodzina"], atrybut=a["atrybut"], param=a["param"], neg=neg))
    return np.array(tabs), meta


LIT, META = _literaly()  # LIT[l, t] — czy trójka t spełnia literał l
K = len(LIT)
# kody form: 0: a; 1: a I b; 2: a LUB b; 3–10: głębokość 3
FORMY = [lambda a, b, c: a, lambda a, b, c: a & b, lambda a, b, c: a | b, lambda a, b, c: a & b & c, lambda a, b, c: a | b | c,
         lambda a, b, c: (a & b) | c, lambda a, b, c: (a & c) | b, lambda a, b, c: (b & c) | a, lambda a, b, c: (a | b) & c, lambda a, b, c: (a | c) & b, lambda a, b, c: (b | c) & a]
FORMY_TXT = ["{a}", "({a} I {b})", "({a} LUB {b})", "({a} I {b} I {c})", "({a} LUB {b} LUB {c})", "(({a} I {b}) LUB {c})", "(({a} I {c}) LUB {b})", "(({b} I {c}) LUB {a})",
             "(({a} LUB {b}) I {c})", "(({a} LUB {c}) I {b})", "(({b} LUB {c}) I {a})"]
GLEB = np.array([1, 2, 2] + [3] * 8)


def nazwa_literalu(l):
    m = META[l]
    w = ATR[m["atrybut"]]
    p = m["param"]
    r = m["rodzina"]
    if r == "KOLEJNOSC":
        s = "rosnie" if p == (1,) else "maleje" if p == (-1,) else "cykl " + ">".join(w[i] for i in p)
    elif r == "LICZBA":
        s = f"{w[p[0]]} {p[1]} {p[2]}"
    elif r == "MIEJSCE":
        s = f"{w[p[0]]} na polu {p[1] + 1}"
    elif r == "WARUNEK":
        s = f"pierwszy {w[p[0]]} => wszystkie {ATR[p[1]][p[2]]}"
    elif r == "ODWZOROWANIE":
        s = "trzeci z dwoch" if p == ("trzeci",) else f"takie same => {w[p[1]]}"
    else:
        s = ""
    return ("NIE " if m["neg"] else "") + f"{r}({m['atrybut']}{': ' + s if s else ''})"


def prawda(L, i, j, k, f):
    """L[l, m] — prawdziwość literałów na m liniach; wynik [h, m] — prawdziwość formuł (i, j, k, kod formy f)."""
    out = np.empty((len(i), L.shape[1]), bool)
    for kd in np.unique(f):
        m = f == kd
        out[m] = FORMY[kd](L[i[m]], L[j[m]] if kd else None, L[k[m]] if kd > 2 else None)
    return out


class Prawo:
    """Prawo z gramatyki G: zakres + tablica prawdy formuły na 13 824 trójkach."""

    def __init__(s, z, tab, opis="", czesci=None):
        s.z, s.tab, s.idx, s.opis, s.czesci = int(z), tab, np.flatnonzero(tab), opis, czesci

    @classmethod
    def z_formuly(cls, z, i, j=-1, k=-1, f=0):
        t = FORMY[f](LIT[i], LIT[j], LIT[k])
        return cls(z, t, ZAKRESY[z] + ": " + FORMY_TXT[f].format(a=nazwa_literalu(i), b=nazwa_literalu(j), c=nazwa_literalu(k)), (int(z), int(i), int(j), int(k), int(f)))

    def plansze(s, B):
        """SĘDZIA: B[m, wiersz, kolumna] typy → czy plansza m spełnia prawo."""
        ok = np.ones(len(B), bool)
        if s.z != 1:
            ok &= s.tab[ind(B[:, :, 0], B[:, :, 1], B[:, :, 2])].all(1)
        if s.z != 0:
            ok &= s.tab[ind(B[:, 0, :], B[:, 1, :], B[:, 2, :])].all(1)
        return ok

    def rzedy(s, t, e=None):
        """Lampa po ruchu-pytaniu: t[m, 3] typy trójki na podkładce. (e — bieżący przykład — ma znaczenie tylko dla praw spoza gramatyki.)"""
        return s.tab[ind(t[:, 0], t[:, 1], t[:, 2])]

    def plansza_losowa(s, rng):
        if len(s.idx) == 0:
            return None
        L = TR[rng.choice(s.idx, 3)]
        if s.z == 0:
            return L
        if s.z == 1:
            return L.T.copy()
        kand = s.idx[s.tab[ind(L[0][None, :], L[1][None, :], TR[s.idx])].all(1)]
        return None if len(kand) == 0 else np.vstack([L[:2], TR[rng.choice(kand)]])


class PrawoPlus:
    """Rodzina pozagramatyczna G⁺ (znana tylko generatorowi). rodzaj: LUSTRO (pola 1 i 3 każdego wiersza to ten sam typ klocka; atrybut bez znaczenia),
    LUSTRO_KOL (wiersz 3 równy wierszowi 1 co do atrybutu), SASIEDNIE (każdy wiersz to poprzedni przesunięty cyklicznie o d pól)."""
    z = -1

    def __init__(s, rodzaj, atr, d=1):
        s.rodzaj, s.a, s.d, s.opis, s.czesci = rodzaj, list(ATR).index(atr), d, "G+ LUSTRO" if rodzaj == "LUSTRO" else f"G+ {rodzaj}({atr}{', ' + str(d) if rodzaj == 'SASIEDNIE' else ''})", None

    def plansze(s, B):
        x = TYPY[B][..., s.a]
        if s.rodzaj == "LUSTRO":
            return (B[:, :, 0] == B[:, :, 2]).all(1)
        if s.rodzaj == "LUSTRO_KOL":
            return (x[:, 0] == x[:, 2]).all(1)
        return (x[:, 1] == np.roll(x[:, 0], s.d, 1)).all(1) & (x[:, 2] == np.roll(x[:, 1], s.d, 1)).all(1)

    def rzedy(s, t):
        return t[:, 0] == t[:, 2] if s.rodzaj == "LUSTRO" else np.ones(len(t), bool)  # w dwóch pozostałych sama trójka nic nie mówi

    def plansza_losowa(s, rng):
        x = TYPY[rng.integers(N, size=(3, 3))]
        a = x[..., s.a]
        if s.rodzaj == "LUSTRO":
            x[:, 2] = x[:, 0]
        elif s.rodzaj == "LUSTRO_KOL":
            a[2] = a[0]
        else:
            a[1], a[2] = np.roll(a[0], s.d), np.roll(a[0], 2 * s.d)
        return kod(x[..., 0], x[..., 1], x[..., 2])


G_PLUS = [PrawoPlus("LUSTRO_KOL", a) for a in ATR] + [PrawoPlus("SASIEDNIE", a, d) for a in ATR for d in (1, 2)]


def poprawne(prawo, przyklady, zapas):
    """Które z 504 wypełnień trzeciego wiersza zapalają lampę (sędzia na pełnych planszach)."""
    B = np.empty((len(PERM), 3, 3), int)
    B[:, :2], B[:, 2] = przyklady, zapas[PERM]
    return prawo.plansze(B)


def runda(prawo, rng, proby=200):
    """Nowa plansza pod to samo prawo: 2 wiersze przykładów + zapas 9 klocków (3 z ukrytego rozwiązania + 6 dystraktorów dobieranych
    tak, żeby poprawnych wypełnień było najwyżej MAKS_POPRAWNYCH, a różnych co do typów co najmniej MIN_ROZNYCH). None = nie udało się."""
    for _ in range(proby):
        B = prawo.plansza_losowa(rng)
        if B is None:
            continue
        zapas = np.zeros(9, int)
        zapas[:3] = B[2]
        for m in range(3, 9):
            for _ in range(8):
                zapas[m] = rng.integers(N)
                if (poprawne(prawo, B[:2], zapas) & (PMAX <= m)).sum() <= MAKS_POPRAWNYCH:
                    break
            else:
                break
        else:
            zapas = zapas[rng.permutation(9)]
            p = poprawne(prawo, B[:2], zapas)
            if p.sum() <= MAKS_POPRAWNYCH and len(np.unique(zapas[PERM][p], axis=0)) >= MIN_ROZNYCH:
                return dict(przyklady=B[:2].copy(), zapas=zapas, masa=rng.integers(2, size=15))
    return None


def grywalne(prawo, seed=0):
    """Prawo jest grywalne, jeśli generator trzy razy z rzędu znajduje poprawną rundę w 10 podejściach."""
    rng = np.random.default_rng([seed, 4242])
    return all(runda(prawo, rng, proby=10) is not None for _ in range(3))


def skrot_tablic(T):
    """64-bitowy skrót każdej tablicy prawdy (wiersze T) — do liczenia klas równoważnych."""
    w = np.packbits(T, axis=1).view(np.uint64)
    return (w * (np.random.default_rng(7).integers(1, 2 ** 63, size=w.shape[1], dtype=np.uint64) | np.uint64(1))).sum(1, dtype=np.uint64)


class Przestrzen:
    """Wyliczona przestrzeń praw G do głębokości 2: klasy równoważne (różne tablice prawdy) × 3 zakresy, z flagą grywalności.

    Tablice: z (zakres), i, j, k (literały; −1 = brak), f (kod formy), g (głębokość), n (liczba spełniających trójek)."""

    def __init__(s, plik=None, log=print):
        if plik is not None and plik.exists():
            d = np.load(plik)
            if d["lit"].tobytes() == np.packbits(LIT).tobytes():
                s.__dict__.update({k: d[k] for k in ("z", "i", "j", "k", "f", "g", "n", "gra")}, surowe={int(a): int(b) for a, b in d["surowe"]})
                return
        i2, j2 = np.triu_indices(K, 1)
        I = np.concatenate([np.arange(K), i2, i2])
        J = np.concatenate([-np.ones(K, int), j2, j2])
        F = np.concatenate([np.zeros(K, int), np.ones(len(i2), int), 2 * np.ones(len(i2), int)])
        s.surowe = {1: 3 * K, 2: 3 * 2 * len(i2), 3: 3 * 8 * K * (K - 1) * (K - 2) // 6}  # liczba zapisów (formuła × zakres) na każdej głębokości
        H, Nn = np.empty(len(I), np.uint64), np.empty(len(I), int)
        for a in range(0, len(I), 4000):
            T = prawda(LIT, I[a:a + 4000], J[a:a + 4000], J[a:a + 4000], F[a:a + 4000])
            H[a:a + 4000], Nn[a:a + 4000] = skrot_tablic(T), T.sum(1)
        _, pierwszy = np.unique(H, return_index=True)  # zapisy są ułożone od najkrótszych, więc klasa dostaje najkrótszy zapis
        u = np.sort(pierwszy)
        u = u[(Nn[u] > 0) & (Nn[u] < N3)]
        s.z = np.repeat(np.arange(3), len(u))
        s.i, s.j, s.f, s.n = (np.tile(x[u], 3) for x in (I, J, F, Nn))
        s.k, s.g = -np.ones_like(s.i), GLEB[s.f]
        s.gra = np.zeros(len(s.z), bool)
        kand = np.flatnonzero((s.n >= 2) & (s.n <= np.where(s.z == 1, 0.6, 0.2) * N3))  # gęstsze formuły nie mają szans na ≤ 6 poprawnych wypełnień
        for nr, h in enumerate(kand):
            s.gra[h] = grywalne(s.prawo(h))
            if nr % 5000 == 0:
                log(f"grywalność: {nr}/{len(kand)}, grywalnych {int(s.gra.sum())}")
        if plik is not None:
            np.savez_compressed(plik, lit=np.packbits(LIT), surowe=np.array(sorted(s.surowe.items())), **{k: getattr(s, k) for k in ("z", "i", "j", "k", "f", "g", "n", "gra")})

    def prawo(s, h):
        return Prawo.z_formuly(s.z[h], s.i[h], s.j[h], s.k[h], s.f[h])

    def formuly(s, h):
        return s.i[h], s.j[h], s.k[h], s.f[h]

    def macierze(s, h, r):
        """Dla praw h i rundy r: F[h, w] — czy wypełnienie w zapala lampę; Q[h, w] — czy ta sama trójka na podkładce daje „tak”."""
        st, e = r["zapas"][PERM], r["przyklady"]
        fm = s.formuly(h)
        Q = prawda(LIT[:, ind(st[:, 0], st[:, 1], st[:, 2])], *fm)
        W = Q & prawda(LIT[:, ind(e[:, 0], e[:, 1], e[:, 2])], *fm).all(1)[:, None]
        Kk = np.ones_like(Q)
        for c in range(3):
            Kk &= prawda(LIT[:, ind(e[0, c], e[1, c], st[:, c])], *fm)
        z = s.z[h][:, None]
        return np.where(z == 0, W, np.where(z == 1, Kk, W & Kk)), Q


def nowosc_kompresja(A, B):
    """Test nowości przez kompresję (wzór ARC-AGI-3): rozmiar wspólnie spakowanych tablic dwóch rodzin / suma rozmiarów osobnych.
    ≤ 0,5 = rodziny zbyt podobne."""
    c = lambda T: len(zlib.compress(np.packbits(T).tobytes(), 9))
    return c(np.vstack([A, B])) / (c(A) + c(B))


def podzial(P, rot=0, seed=0):
    """Warstwy testu dla „mózgu” (etap 3) na grywalnych prawach przestrzeni P; zwraca {numer prawa: etykieta}.
    T4: rodzina RODZINY[rot] odłożona w całości (walidacyjna: następna); T3b: głębokość 3; T1: wartość spoza treningu (kolor żółty jako
    parametr; walidacja: próg „dokładnie 2” w LICZBA); T2: odłożone trójki rodzina × atrybut × zakres; T3a: odłożone złożenia głębokości 2
    z atomów znanych pojedynczo; reszta = trening (T0 to te same prawa na nowych planszach)."""
    fam = np.array([RODZINY.index(m["rodzina"]) for m in META])
    atr = np.array([list(ATR).index(m["atrybut"]) for m in META])
    zolty = np.array([m["rodzina"] in ("LICZBA", "MIEJSCE") and m["atrybut"] == "kolor" and m["param"][0] == 3 or m["rodzina"] == "WARUNEK" and (m["atrybut"], m["param"][0]) == ("kolor", 3)
                      or m["rodzina"] == "WARUNEK" and m["param"][1:] == ("kolor", 3) for m in META])
    prog2 = np.array([m["rodzina"] == "LICZBA" and m["param"][1:] == ("=", 2) for m in META])
    los = lambda *x: (zlib.crc32(repr((seed,) + x).encode()) % 1000) / 1000
    out = {}
    for h in np.flatnonzero(P.gra):
        l = [int(x) for x in (P.i[h], P.j[h], P.k[h]) if x >= 0]
        z, u2 = int(P.z[h]), min(los("t2", int(fam[x]), int(atr[x]), int(P.z[h])) for x in l)
        if rot in fam[l]:
            e = "T4"
        elif (rot + 1) % 7 in fam[l]:
            e = "wal_T4"
        elif P.g[h] == 3:
            e = "T3b"
        elif zolty[l].any():
            e = "T1"
        elif prog2[l].any():
            e = "wal_T1"
        elif u2 < 0.3:
            e = "T2" if u2 < 0.2 else "wal_T2"
        elif P.g[h] == 2 and los("t3", z, *l, int(P.f[h])) < 0.3:
            e = "T3a" if los("t3", z, *l, int(P.f[h])) < 0.2 else "wal_T3a"
        else:
            e = "trening"
        out[int(h)] = e
    return out


def czesci(P, h):
    """Części prawa do indeksu pokrycia: każdy literał i każda trójka rodzina × atrybut × zakres."""
    l = [int(x) for x in (P.i[h], P.j[h], P.k[h]) if x >= 0]
    return [("lit", x) for x in l] + [("trojka", META[x]["rodzina"], META[x]["atrybut"], int(P.z[h])) for x in l]


def indeks_pokrycia(P, etykiety):
    """Dla każdego prawa: najmniejsza (po jego częściach) liczba praw TRENINGOWYCH, w których ta część występuje."""
    ile = {}
    for h, e in etykiety.items():
        if e == "trening":
            for c in set(czesci(P, h)):
                ile[c] = ile.get(c, 0) + 1
    return {h: min(ile.get(c, 0) for c in czesci(P, h)) for h in etykiety}
