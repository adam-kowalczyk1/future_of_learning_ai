"""Pracownia, etap 0 (tekst, bez modelu językowego): uczniowie LOSOWY, WYCZERPUJĄCY, BAYES-EIG, BAYES-MAP, BAYES bez priora zmiany,
ŚLEPY; sesje „prawo A, potem bez ostrzeżenia prawo B”; testy generatora; liczby do raportu. Wyniki: logs/PRAC/.

Próba = jedno wciśnięcie „Gotowe” albo jeden ruch-pytanie (koszt 1). Kryterium = 3 trafienia z rzędu; budżet 30 prób na prawo;
brak kryterium = None (wynik cenzurowany).
"""
import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.sim import pracownia as G  # noqa: E402

LOGI = ROOT / "logs/PRAC"
BUDZET, Z_RZEDU = 30, 3
_P = None


def przestrzen():
    global _P
    if _P is None:
        _P = G.Przestrzen(LOGI / "przestrzen_g2.npz")
    return _P


def h2(p):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


class Losowy:
    nazwa = "LOSOWY"

    def __init__(s, rng):
        s.rng, s.ops = rng, 0

    def akcja(s, r):
        return "gotowe", int(s.rng.integers(len(G.PERM)))

    def wynik(s, *a):
        pass


class Bayes:
    """Uczeń znający gramatykę G (grywalne prawa do głębokości 2) i reguły gry (każda runda ma 2–6 poprawnych wypełnień).
    tryb: eig — próbuje najlepszego wypełnienia, gdy jego szansa ≥ tau, inaczej wybiera akcję (próbę albo pytanie) o największym
    oczekiwanym zysku informacji; map — zawsze najbardziej prawdopodobne wypełnienie, bez pytań (asekurant); wycz — trzyma się
    pierwszego niesprzecznego prawa w kolejności od najkrótszych (przegląd po kolei), bez pytań.
    zmiana: regula — wie, że po 3 trafieniach z rzędu prawo się zmienia (zaczyna od nowa); sprzecznosc — zaczyna od nowa dopiero,
    gdy żadne prawo nie pasuje do danych (brak priora zmiany).
    slepy — nie widzi przykładów i nie pamięta lamp: zgaduje z samego zapasu (strażnik generatora)."""

    def __init__(s, tryb="eig", zmiana="regula", tau=0.5, slepy=False, rng=None, wie=True):
        s.P, s.tryb, s.zmiana, s.tau, s.slepy, s.rng = przestrzen(), tryb, zmiana, tau, slepy, rng or np.random.default_rng(0)
        s.maks, s.min = (G.MAKS_POPRAWNYCH, G.MIN_ROZNYCH) if wie else (len(G.PERM), 1)  # wie=False: wie tylko, że rundę da się rozwiązać
        s.h0 = np.flatnonzero(s.P.gra & (s.P.z == 0)) if slepy else np.flatnonzero(s.P.gra)
        ile = np.bincount(s.P.g[s.h0], minlength=3)
        s.w0 = 0.5 ** s.P.g[s.h0] / ile[s.P.g[s.h0]]  # prior długości opisu: głębokość 1 dostaje 2/3 masy, głębokość 2 — 1/3
        s.nazwa = "SLEPY" if slepy else {"eig": "BAYES_EIG", "map": "BAYES_MAP", "wycz": "WYCZERPUJACY"}[tryb] + ("" if zmiana == "regula" else "_BEZ_PRIORA_ZMIANY") + ("" if wie else "_BEZ_WIEDZY_O_GENERATORZE")
        s.ops, s.seria, s.od_nowa = 0, 0, 0
        s.reset()

    def reset(s):
        s.zyw, s.w, s.r = s.h0, s.w0, None

    def _wczytaj(s, r):
        for podejscie in range(2):
            F, Q = s.P.macierze(s.zyw, r)
            s.ops += F.size
            if s.slepy:
                F = Q
            _, pierwsze = np.unique(r["zapas"][G.PERM], axis=0, return_index=True)
            ok = (F.sum(1) <= s.maks) & (F[:, pierwsze].sum(1) >= s.min)
            if ok.any() or podejscie or len(s.zyw) == len(s.h0):
                break
            s.reset()  # nic nie pasuje do nowej rundy → prawo musiało się zmienić
            s.od_nowa += 1
        s.r, s.zyw, s.w, s.F, s.Q = r, s.zyw[ok], s.w[ok], F[ok], Q[ok]

    def akcja(s, r):
        if s.slepy:
            s.reset()
        if r is not s.r:
            s._wczytaj(r)
        if len(s.zyw) == 0:  # żadne znane prawo nie pasuje (np. prawo spoza gramatyki): zostaje zgadywanie
            return "gotowe", int(s.rng.integers(len(G.PERM)))
        p = s.w / s.w.sum()
        pf = p @ s.F
        if s.tryb == "wycz":
            return "gotowe", int(np.argmax(s.F[np.lexsort((s.zyw, s.P.g[s.zyw]))[0]]))
        if s.tryb == "map" or pf.max() >= s.tau:
            return "gotowe", int(np.argmax(pf))
        hf, hq = h2(pf) + 1e-6 * pf, h2(p @ s.Q)
        return ("pytanie", int(np.argmax(hq))) if hq.max() > hf.max() + 1e-3 else ("gotowe", int(np.argmax(hf)))

    def wynik(s, rodzaj, w, lampa):
        if s.slepy:
            return
        if rodzaj == "gotowe":
            s.seria = s.seria + 1 if lampa else 0
        if len(s.zyw):
            ok = (s.F if rodzaj == "gotowe" else s.Q)[:, w] == lampa
            if ok.any():
                s.zyw, s.w, s.F, s.Q = s.zyw[ok], s.w[ok], s.F[ok], s.Q[ok]
            else:
                s.reset()
                s.od_nowa += 1
        if s.zmiana == "regula" and s.seria == Z_RZEDU:
            s.seria = 0
            s.reset()


UCZNIOWIE = {"WYCZERPUJACY": dict(tryb="wycz"), "BAYES_EIG": dict(tryb="eig"), "BAYES_MAP": dict(tryb="map"), "BAYES_EIG_BEZ_PRIORA_ZMIANY": dict(tryb="eig", zmiana="sprzecznosc"),
             "BAYES_EIG_BEZ_WIEDZY_O_GENERATORZE": dict(tryb="eig", wie=False), "WYCZERPUJACY_BEZ_WIEDZY_O_GENERATORZE": dict(tryb="wycz", wie=False)}


def nowa_runda(prawo, *klucz):
    """Runda wyznaczona kluczem (ziarno, numer prawa, numer próby); gdy generator zawiedzie, kolejne podejścia z tym samym kluczem."""
    for dod in range(50):
        r = G.runda(prawo, np.random.default_rng(list(klucz) + [dod] * (dod > 0)))
        if r is not None:
            return r
    raise RuntimeError(f"generator nie znalazł rundy: {prawo.opis}")


def sesja(uczen, prawa, seed, budzet=BUDZET):
    """Kolejne prawa bez ostrzeżenia (następne po kryterium albo po wyczerpaniu budżetu). Rundy zależą tylko od ziarna, numeru prawa
    i liczby dotychczasowych prób „Gotowe”, więc różni uczniowie dostają te same plansze."""
    wyn, stare = [], None
    for nr, prawo in enumerate(prawa):
        n_got, seria, do_kryt, pytan, trafien, persew, ops0 = 0, 0, None, 0, 0, 0, uczen.ops
        r = nowa_runda(prawo, seed, nr, 0)
        for proba in range(1, budzet + 1):
            rodzaj, w = uczen.akcja(r)
            if rodzaj == "pytanie":
                lampa, pytan = bool(prawo.rzedy(r["zapas"][G.PERM[w]][None])[0]), pytan + 1
            else:
                lampa = bool(G.poprawne(prawo, r["przyklady"], r["zapas"])[w])
                persew += int(not lampa and stare is not None and bool(G.poprawne(stare, r["przyklady"], r["zapas"])[w]))
                seria, trafien, n_got = (seria + 1 if lampa else 0), trafien + lampa, n_got + 1
            uczen.wynik(rodzaj, w, lampa)
            if seria == Z_RZEDU:
                do_kryt = proba
                break
            if rodzaj == "gotowe":
                r = nowa_runda(prawo, seed, nr, n_got)
        wyn.append(dict(prawo=prawo.opis, proby_do_kryterium=do_kryt, pole=0.0 if do_kryt is None else (budzet - do_kryt + 1) / budzet, pytan=pytan, trafien=trafien, prob_gotowe=n_got,
                        perseweracje=persew, ops=uczen.ops - ops0))
        stare = prawo
    return wyn


def los_praw(seed, n_na_komorke):
    """Prawa A dla ziarna: n na każdą komórkę głębokość × zakres + 3 prawa G⁺; do każdego prawo B — losowe grywalne, inne niż A."""
    P, rng = przestrzen(), np.random.default_rng([seed, 99])
    gra = np.flatnonzero(P.gra)
    lista = [("G", int(h)) for g in (1, 2) for z in range(3) for h in rng.choice(np.flatnonzero(P.gra & (P.g == g) & (P.z == z)), n_na_komorke, replace=False)]
    lista += [("G+", int(i)) for i in rng.choice(len(G.G_PLUS), 3, replace=False)]
    return [(skad, a, int(rng.choice(gra[gra != a] if skad == "G" else gra))) for skad, a in lista]


def bieg(arg):
    seed, n, tau = arg
    P, out, t0 = przestrzen(), [], time.time()
    for skad, a, b in los_praw(seed, n):
        A = P.prawo(a) if skad == "G" else G.G_PLUS[a]
        for nazwa, ust in UCZNIOWIE.items():
            u = Bayes(rng=np.random.default_rng([seed, 5]), **dict(ust, **({"tau": tau} if ust["tryb"] == "eig" else {})))
            w = sesja(u, [A, P.prawo(b)], seed)
            out.append(dict(seed=seed, skad=skad, a=a, b=b, uczen=nazwa, gleb=int(P.g[a]) if skad == "G" else None, zakres=int(P.z[a]) if skad == "G" else None, A=w[0], B=w[1], od_nowa=u.od_nowa))
    return dict(seed=seed, tau=tau, n_na_komorke=n, czas_s=round(time.time() - t0, 1), sesje=out)


def kryterium_losowego(p, budzet=BUDZET, k=Z_RZEDU):
    """Dokładnie: szansa, że uczeń trafiający z prawdopodobieństwem p na próbę zrobi k trafień z rzędu w budżecie."""
    st, wygrana = np.zeros(k), 0.0
    st[0] = 1
    for _ in range(budzet):
        n = np.zeros(k)
        n[0] = st.sum() * (1 - p)
        n[1:] = st[:-1] * p
        wygrana += st[-1] * p
        st = n
    return wygrana


def test_generatora(seed=1000, n_praw=40, n_rund=20):
    """Testy generatora na próbce grywalnych praw (każda komórka głębokość × zakres) i na G⁺."""
    P, rng, wyn = przestrzen(), np.random.default_rng([seed, 1]), []
    prawa = [(f"g{g} {G.ZAKRESY[z]}", P.prawo(h)) for g in (1, 2) for z in range(3) for c in [np.flatnonzero(P.gra & (P.g == g) & (P.z == z))] for h in rng.choice(c, min(n_praw, len(c)), replace=False)]
    prawa += [("G+", q) for q in G.G_PLUS]
    for komorka, prawo in prawa:
        ile, rozne, slepy, asek_l, asek_w, zywe = [], [], [], [], [], []
        for _ in range(n_rund):
            r = G.runda(prawo, rng)
            p = G.poprawne(prawo, r["przyklady"], r["zapas"])
            ile.append(int(p.sum()))
            rozne.append(len(np.unique(r["zapas"][G.PERM][p], axis=0)))
            s = Bayes(tryb="map", slepy=True, rng=rng)  # poprawka po pierwszym odczycie: wcześniej domyślny tryb eig (czasem wskazywał pytanie zamiast najlepszego wypełnienia)
            slepy.append(bool(p[s.akcja(r)[1]]))
            b = Bayes(tryb="map")
            b._wczytaj(r)
            if len(b.zyw):  # test antyasekuracyjny: jaką część praw zgodnych z tą rundą spełnia najlepsze pojedyncze wypełnienie
                asek_l.append(float(b.F.mean(0).max()))
                asek_w.append(float((b.w / b.w.sum() @ b.F).max()))
                zywe.append(len(b.zyw))
        pl = float(np.mean(ile)) / len(G.PERM)
        wyn.append(dict(komorka=komorka, prawo=prawo.opis, poprawnych_sr=float(np.mean(ile)), poprawnych_max=int(max(ile)), roznych_min=int(min(rozne)), p_losowy=pl, kryterium_losowy=kryterium_losowego(pl),
                        p_slepy=float(np.mean(slepy)), kryterium_slepy=kryterium_losowego(float(np.mean(slepy))), asekuracja_liczba_max=max(asek_l, default=None),
                        asekuracja_liczba_sr=float(np.mean(asek_l)) if asek_l else None, asekuracja_waga_sr=float(np.mean(asek_w)) if asek_w else None,
                        asekuracja_ponad_pol=float(np.mean(np.array(asek_l) > 0.5)) if asek_l else None, zywych_po_1_rundzie=float(np.mean(zywe)) if zywe else 0.0))
    return wyn


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["generator", "bieg", "losowy"])
    ap.add_argument("--seeds", default="100,101")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--tau", type=float, default=0.5)
    ap.add_argument("--tag", default="pilot")
    ap.add_argument("-P", type=int, default=6)
    a = ap.parse_args()
    LOGI.mkdir(parents=True, exist_ok=True)
    przestrzen()
    if a.etap == "generator":
        (LOGI / "generator.json").write_text(json.dumps(test_generatora(), ensure_ascii=False, indent=1))
    elif a.etap == "losowy":  # sprawdzenie drogi przez prawdziwy kod sesji: LOSOWY na losowych grywalnych prawach
        P, rng, n, traf = przestrzen(), np.random.default_rng(77), int(a.n), 0
        gra = np.flatnonzero(P.gra)
        for i in range(n):
            traf += sesja(Losowy(rng), [P.prawo(int(rng.choice(gra)))], 10 ** 6 + i)[0]["proby_do_kryterium"] is not None
        (LOGI / "losowy_symulacja.json").write_text(json.dumps(dict(sesji=n, z_kryterium=traf)))
        print("LOSOWY: sesji", n, "z kryterium", traf)
    else:
        with Pool(a.P) as pool:
            for o in pool.imap_unordered(bieg, [(int(s), a.n, a.tau) for s in a.seeds.split(",")]):
                (LOGI / f"{a.tag}_tau{a.tau}_s{o['seed']}.json").write_text(json.dumps(o, ensure_ascii=False))
                print("koniec", o["seed"], o["czas_s"], "s", flush=True)
