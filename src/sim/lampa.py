"""„Lampa przyczyn” — druga gra Pracowni (etap 2, tylko symulacja). Na tacy leży 6 różnych klocków (kolor, kształt, rozmiar widać; masa — lekki 1 albo ciężki 2 — ukryta).
Na płytę czujnika kładzie się po kolei 1–3 klocki; lampa świeci według ukrytego prawa przyczynowego. Jeden ruch to:
  pytanie — połóż 1–3 klocki i zobacz lampę;   waga — poznaj masę jednego klocka;   gotowe — EGZAMIN: dla 12 pokazanych układów powiedz, czy lampa się zaświeci
(przyciskami TAK / NIE); lampa zapala się na zielono tylko wtedy, gdy wszystkie 12 odpowiedzi jest dobrych. Kryterium jak w Pracowni: 3 zdane egzaminy z rzędu, 30 ruchów na prawo.
Na początku prawa jeden przykład za darmo (układ i stan lampy; przy przykładzie w każdej rundzie uczeń bez pytań wygrywał z pytającym — etap 0 powtórzony). Po kryterium prawo zmienia się bez ostrzeżenia; taca i masy zostają.

Gramatyka (5 rodzin, każda też z NIE): CECHA(c) — w układzie jest klocek z cechą c; KONIUNKCJA(c1, c2); DYSJUNKCJA(c1, c2); PROG(t) — suma mas ≥ t;
KOLEJNOSC(c1 przed c2 / pierwszy c / ostatni c). G⁺ (znane tylko generatorowi): parzystość liczby klocków, sąsiedzi tego samego koloru, same różne kształty, parzystość dużych."""
import itertools

import numpy as np

from src.sim.pracownia import ATR, N, TYPY

CECHY = [f"{a}={v}" for a, ws in ATR.items() for v in ws] + ["masa=ciezki", "masa=lekki"]  # 4 + 3 + 2 + 2 = 11
UKLADY = np.array([list(p) + [-1] * (3 - n) for n in (1, 2, 3) for p in itertools.permutations(range(6), n)])  # 156 układów (numery klocków na tacy; −1 = puste)
MASY = np.array(list(itertools.product((0, 1), repeat=6)))  # 64 możliwe rozkłady mas na tacy
RODZINY = ("CECHA", "KONIUNKCJA", "DYSJUNKCJA", "PROG", "KOLEJNOSC")
_C = range(len(CECHY))
PRAWA = [(r, a, n) for n in (0, 1) for r, lista in (
    ("CECHA", [(c,) for c in _C]), ("KONIUNKCJA", list(itertools.combinations(_C, 2))), ("DYSJUNKCJA", list(itertools.combinations(_C, 2))), ("PROG", [(t,) for t in range(2, 7)]),
    ("KOLEJNOSC", [("przed", *p) for p in itertools.permutations(_C, 2)] + [("pierwszy", c) for c in _C] + [("ostatni", c) for c in _C])) for a in lista]
G_PLUS = ("PARZYSTOSC", "SASIEDZI_KOLOR", "ROZNE_KSZTALTY", "PARZYSTOSC_DUZYCH")
N_EGZ, BUDZET, Z_RZEDU, PRZYKLAD_CO_RUNDE = 12, 30, 3, False


def opis(p):
    if isinstance(p, str):
        return f"G+ {p}"
    r, a, n = p
    t = f"suma mas >= {a[0]}" if r == "PROG" else (f"{CECHY[a[1]]} przed {CECHY[a[2]]}" if a[0] == "przed" else f"{a[0]} ma {CECHY[a[1]]}") if r == "KOLEJNOSC" else ", ".join(CECHY[c] for c in a)
    return f"{'NIE ' if n else ''}{r}({t})"


class Taca:
    """Sześć typów klocków. `tab[h, m, u]` — czy prawo h przy rozkładzie mas m zapala lampę dla układu u."""

    def __init__(s, typy):
        s.typy = np.array(typy)
        X = TYPY[s.typy]
        wid = np.zeros((6, len(CECHY)), bool)
        for k in range(6):
            wid[k, [X[k, 0], 4 + X[k, 1], 7 + X[k, 2]]] = True
        cechy = np.repeat(wid[None], len(MASY), 0)  # [masy, klocek, cecha]
        cechy[:, :, 9], cechy[:, :, 10] = MASY == 1, MASY == 0
        cechy = np.concatenate([cechy, np.zeros((len(MASY), 1, len(CECHY)), bool)], 1)  # klocek −1 = pusty: żadnej cechy
        F = cechy[:, UKLADY]  # [masy, układ, pole, cecha]
        ile = (UKLADY >= 0).sum(1)
        jest, pierwszy = F.any(2), F[:, :, 0]
        ostatni = F[:, np.arange(len(UKLADY)), ile - 1]
        suma = (np.concatenate([MASY + 1, np.zeros((len(MASY), 1), int)], 1)[:, UKLADY]).sum(2)
        s.tab = np.empty((len(PRAWA), len(MASY), len(UKLADY)), bool)
        for i, (r, a, n) in enumerate(PRAWA):
            if r == "CECHA":
                t = jest[:, :, a[0]]
            elif r == "KONIUNKCJA":
                t = jest[:, :, a[0]] & jest[:, :, a[1]]
            elif r == "DYSJUNKCJA":
                t = jest[:, :, a[0]] | jest[:, :, a[1]]
            elif r == "PROG":
                t = suma >= a[0]
            elif a[0] == "przed":
                A, B = F[..., a[1]], F[..., a[2]]
                t = (A[:, :, 0] & (B[:, :, 1] | B[:, :, 2])) | (A[:, :, 1] & B[:, :, 2])
            else:
                t = (pierwszy if a[0] == "pierwszy" else ostatni)[:, :, a[1]]
            s.tab[i] = t ^ bool(n)
        kolor, ksztalt, duzy = X[:, 0], X[:, 1], X[:, 2]
        g = lambda f: np.array([f([int(k) for k in u if k >= 0]) for u in UKLADY])
        s.plus = dict(PARZYSTOSC=g(lambda u: len(u) % 2 == 0), SASIEDZI_KOLOR=g(lambda u: any(kolor[x] == kolor[y] for x, y in zip(u, u[1:]))),
                      ROZNE_KSZTALTY=g(lambda u: len(u) > 1 and len({ksztalt[x] for x in u}) == len(u)), PARZYSTOSC_DUZYCH=g(lambda u: sum(duzy[x] for x in u) % 2 == 0))

    def lampa(s, prawo, m):
        """[156] stan lampy dla prawa (numer w PRAWA albo nazwa z G⁺) przy rozkładzie mas o numerze m."""
        return s.plus[prawo] if isinstance(prawo, str) else s.tab[prawo, m]


def grywalne(lampa):
    return 0.2 <= lampa.mean() <= 0.8


class Sesja:
    """Taca, masy i prawa A, B dla jednego ziarna. Wszystko poza masami i prawami jest widoczne dla ucznia."""

    def __init__(s, seed, skad):
        """skad: nazwa rodziny z RODZINY albo „G+” — z niej prawo A; prawo B zawsze losowe z gramatyki."""
        rng = np.random.default_rng([seed, 404, (RODZINY + ("G+",)).index(skad)])
        s.klucz = [seed, (RODZINY + ("G+",)).index(skad)]
        while True:
            s.taca, s.m = Taca(rng.choice(N, 6, replace=False)), int(rng.integers(len(MASY)))
            gra = [h for h in range(len(PRAWA)) if grywalne(s.taca.tab[h, s.m])]
            A = [g for g in G_PLUS if grywalne(s.taca.plus[g])] if skad == "G+" else [h for h in gra if PRAWA[h][0] == skad]
            if not A:
                continue
            a = A[int(rng.integers(len(A)))]
            rodz = sorted({PRAWA[h][0] for h in gra})  # B: najpierw rodzina po równo, potem prawo — inaczej prawie zawsze wypadałaby KOLEJNOSC
            r = rodz[int(rng.integers(len(rodz)))]
            B = [h for h in gra if PRAWA[h][0] == r and (s.taca.tab[h, s.m] != s.taca.lampa(a, s.m)).mean() >= 0.1]
            if B:
                s.prawa = [a, B[int(rng.integers(len(B)))]]
                return

    def runda(s, nr, n):
        """Przykład (układ, lampa) i egzamin (12 różnych układów, co najmniej 2 świecące i 2 nie) — zależą tylko od ziarna, numeru prawa i numeru rundy."""
        rng, L = np.random.default_rng([*s.klucz, 505, nr, n]), s.taca.lampa(s.prawa[nr], s.m)
        u = int(rng.integers(len(UKLADY)))
        while True:
            egz = rng.choice(len(UKLADY), N_EGZ, replace=False)
            if 2 <= L[egz].sum() <= N_EGZ - 2:
                return dict(przyklad=(u, bool(L[u])) if n == 0 or PRZYKLAD_CO_RUNDE else None, egzamin=egz)

    def sedzia(s, nr, e, rodzaj, co):
        """Odpowiedź świata: lampa (pytanie: numer układu; gotowe: 12 odpowiedzi) albo masa 0 / 1 (waga: numer klocka na tacy)."""
        L = s.taca.lampa(s.prawa[nr], s.m)
        return bool(L[co]) if rodzaj == "pytanie" else int(MASY[s.m, co]) if rodzaj == "waga" else bool((L[e["egzamin"]] == np.asarray(co)).all())


h2 = lambda p: -(np.clip(p, 1e-12, 1) * np.log2(np.clip(p, 1e-12, 1)) + np.clip(1 - p, 1e-12, 1) * np.log2(np.clip(1 - p, 1e-12, 1)))


class Losowy:
    def __init__(s, taca, rng, **_):
        s.rng = rng

    def akcja(s, e):
        return "gotowe", s.rng.random(N_EGZ) < 0.5

    def wynik(s, *_):
        pass


class Znawca:
    """Zna gramatykę. Dokładny rozkład po parach (prawo, rozkład mas): rodzina po równo, NIE po równo, masy po równo. tryb: eig — egzamin, gdy szansa zdania ≥ tau,
    inaczej ruch (pytanie, waga albo egzamin) o największym zysku informacji; map — zawsze egzamin z najbardziej prawdopodobną odpowiedzią; wycz — pierwsza niesprzeczna
    para w kolejności spisu, bez pytań. Po 3 zdanych z rzędu wie, że prawo się zmienia; zważone masy pamięta zawsze."""

    def __init__(s, taca, rng, tryb="eig", tau=0.34, **_):
        s.T, s.tryb, s.tau, s.rng, s.seria, s.od_nowa, s.waga, s.e = taca.tab, tryb, tau, rng, 0, 0, {}, None
        r = np.array([RODZINY.index(p[0]) for p in PRAWA])
        s.w0 = (1 / np.bincount(r)[r])[:, None] * np.ones((1, len(MASY)))
        s._nowe()

    def _nowe(s):
        ok = np.all([MASY[:, k] == v for k, v in s.waga.items()] or [np.ones(len(MASY), bool)], 0)
        s.w = s.w0 * ok[None]
        s.w /= s.w.sum()

    def _tnij(s, zgodne):
        w = s.w * zgodne
        if w.sum() <= 0:  # nic nie pasuje: prawo się zmieniło albo jest spoza gramatyki — od nowa, z bieżącym przykładem
            s.od_nowa += 1
            s._nowe()
            if s.e is not None and s.e["przyklad"]:
                u, l = s.e["przyklad"]
                s.w = s.w * (s.T[:, :, u] == l)
            w = s.w if s.w.sum() > 0 else s.w0
        s.w = w / w.sum()

    def _kody(s, egz):
        return (s.T[:, :, egz] * (1 << np.arange(N_EGZ))).sum(2)

    def akcja(s, e):
        if e is not s.e:
            s.e = e
            if e["przyklad"]:
                u, l = e["przyklad"]
                s._tnij(s.T[:, :, u] == l)
        kody = s._kody(e["egzamin"])
        if s.tryb == "wycz":
            kod = int(kody.ravel()[np.argmax(s.w.ravel() > 0)])
        else:
            pk = np.bincount(kody.ravel(), s.w.ravel(), 1 << N_EGZ)
            kod = int(np.argmax(pk))
            if s.tryb == "eig" and pk[kod] < s.tau:
                pu = (s.w[:, :, None] * s.T).sum((0, 1))
                pm = (s.w.sum(0)[:, None] * MASY).sum(0)
                pm[list(s.waga)] = 0
                hu, hm, hg = h2(pu), h2(pm), h2(pk[kod])
                if max(hu.max(), hm.max()) > hg + 1e-3:
                    return ("pytanie", int(np.argmax(hu))) if hu.max() >= hm.max() else ("waga", int(np.argmax(hm)))
        return "gotowe", (kod >> np.arange(N_EGZ)) & 1 == 1

    def wynik(s, rodzaj, co, wyn):
        if rodzaj == "waga":
            s.waga[co] = wyn
            s._tnij(np.broadcast_to(MASY[:, co] == wyn, s.w.shape))
            return
        if rodzaj == "pytanie":
            s._tnij(s.T[:, :, co] == wyn)
            return
        s.seria = s.seria + 1 if wyn else 0
        kod = int((np.asarray(co) * (1 << np.arange(N_EGZ))).sum())
        s._tnij((s._kody(s.e["egzamin"]) == kod) == wyn)
        if s.seria == Z_RZEDU:
            s.seria = 0
            s._nowe()

    def nieudane(s):
        s.seria = 0


UCZNIOWIE = dict(LOSOWY=lambda t, rng, **k: Losowy(t, rng), WYCZERPUJACY=lambda t, rng, **k: Znawca(t, rng, "wycz"), BAYES_MAP=lambda t, rng, **k: Znawca(t, rng, "map"),
                 BAYES_EIG=lambda t, rng, tau=0.34, **k: Znawca(t, rng, "eig", tau))
