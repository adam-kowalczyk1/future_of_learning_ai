"""Pracownia, etap 0b (tekst, bez modelu językowego; gra po poprawkach — patrz src/sim/pracownia_b.py): uczniowie, sesje, testy generatora.

Runda = jeden wiersz przykładu. Próba = sześć różnych klocków w wierszach 2 i 3 + „Gotowe” albo jedno pytanie o trójkę (koszt 1).
Kryterium = 3 trafienia z rzędu; budżet 30 prób na prawo; brak kryterium = None. Wyniki: logs/PRAC/.
"""
import argparse
import importlib.util
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.sim import pracownia_b as B  # noqa: E402
from src.sim.pracownia import LIT, N, ind, prawda  # noqa: E402

spec = importlib.util.spec_from_file_location("PRAC_E0", ROOT / "scripts" / "PRAC_E0.py")
E0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E0)
h2, kryterium_losowego, LOGI, BUDZET, Z_RZEDU = E0.h2, E0.kryterium_losowego, E0.LOGI, E0.BUDZET, E0.Z_RZEDU
_P = None


def przestrzen():
    global _P
    if _P is None:
        _P = B.PrzestrzenB(LOGI / "przestrzen_b.npz")
    return _P


class Losowy:
    nazwa = "LOSOWY"

    def __init__(s, rng):
        s.rng, s.ops, s.od_nowa = rng, 0, 0

    def akcja(s, e):
        return "gotowe", s.rng.permutation(N)[:6].reshape(2, 3)

    def wynik(s, *a):
        pass


class Znawca:
    """Uczeń znający gramatykę G: wszystkie grywalne prawa do głębokości 3 (ok. 3 mln). Prior długości opisu: masa 4/7, 2/7, 1/7 na głębokość
    1, 2, 3, równo w obrębie głębokości. Posterior (zbiór praw niesprzecznych z dowodami) jest dokładny; gdy zbiór opustoszeje, uczeń uznaje,
    że prawo się zmieniło (albo jest spoza gramatyki), i zaczyna od nowa.
    tryb: wycz — trzyma się pierwszego niesprzecznego prawa w kolejności od najkrótszych, bez pytań; map — próbuje wypełnienia o największej
    szansie (asekurant), bez pytań; eig — jak map, gdy szansa ≥ tau, inaczej akcja (próba albo pytanie) o największym oczekiwanym zysku informacji.
    Szanse liczy na próbce M praw z posterioru; kandydaci na wypełnienia pochodzą od C wylosowanych praw.
    zmiana: regula — wie, że po 3 trafieniach z rzędu prawo się zmienia; sprzecznosc — zaczyna od nowa dopiero po sprzeczności."""

    def __init__(s, tryb="eig", zmiana="regula", tau=0.5, M=4000, C=16, rng=None):
        s.P, s.tryb, s.zmiana, s.tau, s.M, s.C, s.rng = przestrzen(), tryb, zmiana, tau, M, C, rng or np.random.default_rng(0)
        g = s.P.g
        s.w = (0.5 ** g / np.bincount(g, minlength=4)[g]).astype(np.float64)
        s.ops, s.seria, s.od_nowa = 0, 0, 0
        s.reset()

    def reset(s):
        s.zyw, s.e = np.arange(len(s.P.z)), None

    def _zgodne(s, h, ev):
        s.ops += len(h)
        if ev[0] == "przyklad":
            return (s.P.z[h] == 1) | s.P.linie(h, [ind(*ev[1])])[:, 0]
        if ev[0] == "pytanie":
            return s.P.linie(h, [ind(*ev[1])])[:, 0] == ev[2]
        return s.P.lampa(h, ev[1]) == ev[2]

    def _dodaj(s, ev):
        s.zyw = s.zyw[s._zgodne(s.zyw, ev)]
        if len(s.zyw) == 0:  # nic z gramatyki nie pasuje → od nowa, z bieżącym przykładem
            e = s.e
            s.reset()
            s.od_nowa += 1
            if e is not None and ev[0] != "przyklad":
                s.e = e
                s.zyw = s.zyw[s._zgodne(s.zyw, ("przyklad", e))]

    def _kandydaci(s, e, zrodla):
        """Wypełnienia od praw-źródeł. Prawo, które przy tym przykładzie nie ma żadnego poprawnego wypełnienia, odpada (runda zawsze jest rozwiązywalna)."""
        out, zle = [], []
        for h in zrodla:
            x = B.wypelnienie(s.P.tab(h), int(s.P.z[h]), e, s.rng)
            (zle if x is None else out).append(h if x is None else x)
        if zle:
            s.zyw = s.zyw[~np.isin(s.zyw, zle)]
            if len(s.zyw) == 0:
                s.od_nowa += 1
                s.reset()
                s.e = e
                s.zyw = s.zyw[s._zgodne(s.zyw, ("przyklad", e))]
        return out

    def _probka(s):
        """Próbka praw z posterioru i ich wagi."""
        w = s.w[s.zyw]
        if len(s.zyw) <= s.M:
            return s.zyw, w / w.sum()
        c = np.cumsum(w)
        return s.zyw[np.searchsorted(c, s.rng.random(s.M) * c[-1])], np.full(s.M, 1 / s.M)

    def akcja(s, e):
        if e is not s.e:
            s.e = e
            s._dodaj(("przyklad", e))
        losowe = lambda: ("gotowe", s.rng.permutation(N)[:6].reshape(2, 3))
        if s.tryb == "wycz":
            for _ in range(300):
                k = s._kandydaci(e, s.zyw[:1])
                if k:
                    return "gotowe", k[0]
            return losowe()
        for _ in range(3):  # źródła bez wypełnienia odpadają; próbka jest potem losowana z poprawionego posterioru
            S, ws = s._probka()
            kand = s._kandydaci(e, np.unique(S[s.rng.choice(len(S), min(s.C, len(S)), p=ws, replace=False)]))
            if kand:
                break
        S, ws = s._probka()
        pf = np.array([ws @ s.P.lampa(S, np.vstack([e, k])) for k in kand]) if kand else np.zeros(1)
        s.ops += len(S) * len(kand)
        if kand and (s.tryb == "map" or pf.max() >= s.tau):
            return "gotowe", kand[int(np.argmax(pf))]
        if s.tryb == "map":
            return losowe()
        hq = h2(ws @ s.P.linie(S, B.QTR))
        s.ops += len(S) * len(B.QTR)
        hf = h2(pf) + 1e-6 * pf
        return ("pytanie", B.TR[B.QTR[int(np.argmax(hq))]]) if not kand or hq.max() > hf.max() + 1e-3 else ("gotowe", kand[int(np.argmax(hf))])

    def wynik(s, rodzaj, co, lampa):
        if rodzaj == "gotowe":
            s.seria = s.seria + 1 if lampa else 0
        s._dodaj((rodzaj, np.vstack([s.e, co]) if rodzaj == "gotowe" else co, bool(lampa)))
        if s.zmiana == "regula" and s.seria == Z_RZEDU:
            s.seria = 0
            s.reset()


UCZNIOWIE = {"WYCZERPUJACY": dict(tryb="wycz"), "BAYES_EIG": dict(tryb="eig"), "BAYES_MAP": dict(tryb="map"), "BAYES_EIG_BEZ_PRIORA_ZMIANY": dict(tryb="eig", zmiana="sprzecznosc")}


def przyklad(prawo, *klucz):
    for dod in range(50):
        e = prawo.przyklad(np.random.default_rng(list(klucz) + [dod] * (dod > 0)))
        if e is not None:
            return e
    raise RuntimeError(f"generator nie znalazł przykładu: {prawo.opis}")


def sesja(uczen, prawa, seed, budzet=BUDZET):
    """Kolejne prawa bez ostrzeżenia. Przykład rundy zależy tylko od ziarna, numeru prawa i liczby dotychczasowych prób „Gotowe”."""
    wyn, stare = [], None
    for nr, prawo in enumerate(prawa):
        n_got, seria, do_kryt, pytan, trafien, persew, ops0, t0 = 0, 0, None, 0, 0, 0, uczen.ops, time.time()
        e = przyklad(prawo, seed, nr, 0)
        for proba in range(1, budzet + 1):
            rodzaj, co = uczen.akcja(e)
            if rodzaj == "pytanie":
                lampa, pytan = bool(prawo.rzedy(co[None])[0]), pytan + 1
            else:
                assert len(set(co.ravel().tolist())) == 6
                pl = np.vstack([e, co])[None]
                lampa = bool(prawo.plansze(pl)[0])
                persew += int(not lampa and stare is not None and bool(stare.plansze(pl)[0]))
                seria, trafien, n_got = (seria + 1 if lampa else 0), trafien + lampa, n_got + 1
            uczen.wynik(rodzaj, co, lampa)
            if seria == Z_RZEDU:
                do_kryt = proba
                break
            if rodzaj == "gotowe":
                e = przyklad(prawo, seed, nr, n_got)
        wyn.append(dict(prawo=prawo.opis, proby_do_kryterium=do_kryt, pole=0.0 if do_kryt is None else (budzet - do_kryt + 1) / budzet, pytan=pytan, trafien=trafien, prob_gotowe=n_got,
                        perseweracje=persew, ops=uczen.ops - ops0, czas_s=round(time.time() - t0, 2)))
        stare = prawo
    return wyn


def los_praw(seed, n):
    """Prawa A: n na każdą komórkę głębokość (1–3) × zakres + 3 prawa G⁺; do każdego prawo B — losowe grywalne głębokości ≤ 2, inne niż A."""
    P, rng, lista = przestrzen(), np.random.default_rng([seed, 99]), []
    for g in (1, 2, 3):
        for z in range(3):
            kom, wzieto = np.flatnonzero((P.g == g) & (P.z == z)), []
            for h in rng.permutation(kom):  # tylko prawa, dla których generator faktycznie znajduje przykłady (zakres „plansza” bywa niespełnialny)
                if P.prawo(h).przyklad(np.random.default_rng([seed, 98, int(h)])) is not None:
                    wzieto.append(int(h))
                if len(wzieto) == n:
                    break
            lista += [("G", h) for h in wzieto]
    lista += [("G+", int(i)) for i in rng.choice(len(B.G_PLUS_B), 3, replace=False)]
    out = []
    for skad, a in lista:
        while True:
            b = int(rng.integers(P.n12))
            if (skad == "G+" or b != a) and P.prawo(b).przyklad(np.random.default_rng([seed, 97, b])) is not None:
                break
        out.append((skad, a, b))
    return out


def bieg(arg):
    seed, n, tau, uczniowie = arg
    P, out, t0 = przestrzen(), [], time.time()
    for skad, a, b in los_praw(seed, n):
        A = P.prawo(a) if skad == "G" else B.G_PLUS_B[a]
        for nazwa in uczniowie:
            ust = UCZNIOWIE[nazwa]
            u = Znawca(rng=np.random.default_rng([seed, 5]), **dict(ust, **({"tau": tau} if ust["tryb"] == "eig" else {})))
            w = sesja(u, [A, P.prawo(b)], seed)
            out.append(dict(seed=seed, skad=skad, a=a, b=b, uczen=nazwa, gleb=int(P.g[a]) if skad == "G" else None, zakres=int(P.z[a]) if skad == "G" else None, A=w[0], B=w[1],
                            od_nowa=u.od_nowa))
    return dict(seed=seed, tau=tau, n_na_komorke=n, czas_s=round(time.time() - t0, 1), sesje=out)


def test_generatora(seed=1000, n_praw=20, n_rund=8):
    """Na próbce grywalnych praw (każda komórka głębokość × zakres): dokładna szansa losowego ucznia, liczba poprawnych wypełnień,
    test antyasekuracyjny (jaką część masy praw zgodnych z przykładem spełnia najlepszy z 40 kandydatów)."""
    P, rng, wyn = przestrzen(), np.random.default_rng([seed, 1]), []
    for g in (1, 2, 3):
        for z in range(3):
            kom, n = np.flatnonzero((P.g == g) & (P.z == z)), 0
            for h in rng.permutation(kom):
                prawo = P.prawo(h)
                if prawo.przyklad(np.random.default_rng([seed, 98, int(h)])) is None:
                    continue
                ile, asek, zywe = [], [], []
                for _ in range(n_rund):
                    e = None
                    while e is None:  # przy zakresie „plansza” nie każdy wiersz spełniający formułę da się dokończyć
                        e = prawo.przyklad(rng)
                    ile.append(B.ile_poprawnych(prawo.tab, prawo.z, e))
                    u = Znawca(tryb="map", rng=rng)
                    u.e = e
                    u._dodaj(("przyklad", e))
                    S, ws = u._probka()
                    kand = u._kandydaci(e, np.unique(S[:40]))
                    S, ws = u._probka()
                    if kand:
                        asek.append(max(float(ws @ P.lampa(S, np.vstack([e, k]))) for k in kand))
                    zywe.append(len(u.zyw))
                pl = float(np.mean(ile)) / B.N_WYP
                wyn.append(dict(komorka=f"g{g} {E0.G.ZAKRESY[z]}", prawo=prawo.opis, poprawnych_sr=float(np.mean(ile)), poprawnych_min=int(min(ile)), p_losowy=pl, kryterium_losowy=kryterium_losowego(pl),
                                asekuracja_sr=float(np.mean(asek)) if asek else None, asekuracja_ponad_pol=float(np.mean(np.array(asek) > 0.5)) if asek else None, zywych_po_przykladzie=float(np.mean(zywe))))
                n += 1
                if n == n_praw:
                    break
            wyn.append(dict(komorka=f"g{g} {E0.G.ZAKRESY[z]}", niespelnialne_po_drodze=True, praw_w_komorce=int(len(kom))))
    return wyn


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["generator", "bieg", "losowy"])
    ap.add_argument("--seeds", default="100,101")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--tau", type=float, default=0.5)
    ap.add_argument("--tag", default="pilotb")
    ap.add_argument("--uczniowie", default=",".join(UCZNIOWIE))
    ap.add_argument("-P", type=int, default=6)
    a = ap.parse_args()
    przestrzen()
    if a.etap == "generator":
        (LOGI / "generator_b.json").write_text(json.dumps(test_generatora(), ensure_ascii=False, indent=1))
    elif a.etap == "losowy":  # LOSOWY przez prawdziwy kod sesji: losowe grywalne prawa z G oraz prawa G⁺
        P, rng, wyn = przestrzen(), np.random.default_rng(77), {}
        for nazwa, daj in (("G", lambda: P.prawo(int(rng.integers(len(P.z))))), ("G+", lambda: B.G_PLUS_B[int(rng.integers(len(B.G_PLUS_B)))])):
            traf, i = 0, 0
            while i < a.n:
                prawo = daj()
                if prawo.przyklad(rng) is None:
                    continue
                i, traf = i + 1, traf + (sesja(Losowy(rng), [prawo], 10 ** 6 + i)[0]["proby_do_kryterium"] is not None)
            wyn[nazwa] = dict(sesji=a.n, z_kryterium=traf)
        (LOGI / "losowy_symulacja_b.json").write_text(json.dumps(wyn))
        print("LOSOWY:", wyn)
    else:
        with Pool(a.P) as pool:
            for o in pool.imap_unordered(bieg, [(int(s), a.n, a.tau, a.uczniowie.split(",")) for s in a.seeds.split(",")]):
                (LOGI / f"{a.tag}_tau{a.tau}_s{o['seed']}.json").write_text(json.dumps(o, ensure_ascii=False))
                print("koniec", o["seed"], o["czas_s"], "s", flush=True)
