"""Etap 2 Pracowni: scena MuJoCo i „Lampa przyczyn”."""
import itertools
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / "scripts")]
import PRAC_E2 as E2  # noqa: E402
from src.sim import lampa as L  # noqa: E402
from src.sim import pracownia_mj as MJ  # noqa: E402


@pytest.fixture(scope="module")
def stol():
    return MJ.Stol("idealny")


def test_wszystko_w_zasiegu_ramienia(stol):
    for xy in [*MJ.PLANSZA[1:].reshape(-1, 2), *MJ.PODKLADKA, *MJ.ZAPAS, MJ.WAGA, *MJ.PRZYCISKI.values()]:
        for pol in MJ.BOK:
            stol.pozy(xy, pol, 0.0075)
    for a, b in itertools.combinations([*MJ.PLANSZA.reshape(-1, 2), *MJ.PODKLADKA, *MJ.ZAPAS, MJ.WAGA], 2):
        assert np.abs(np.subtract(a, b)).max() > 2 * max(MJ.BOK), (a, b)  # nic na siebie nie zachodzi


@pytest.mark.parametrize("gra,nr", [("pracownia", 0), ("lampa", 3)])
def test_idealny_chwytak_daje_te_sama_gre_co_tekst(stol, gra, nr):
    w = []
    for s in (None, stol):
        g = E2.GRY[gra][0](90, nr)
        stol.taca = set(range(MJ.N))
        g.przygotuj(stol)
        w.append(E2.sesja(g, g.uczen("BAYES_EIG", {}), s, budzet=4))
    dz = lambda x: [[(r["rodzaj"], r["zamierzone"], r["osiagniete"], r["odpowiedz"]) for r in c["ruchy"]] for c in x]
    assert dz(w[0]) == dz(w[1]) and all(r["wykonany"] for c in w[1] for r in c["ruchy"])
    assert sum(c["liczniki"]["pick"] for c in w[1]) > 0 and w[1][0]["czas_symulacji_s"] > 1


def test_nieudany_chwyt_jest_widoczny_i_nie_zapala_lampy(stol, monkeypatch):
    stol.taca = set(range(MJ.N))
    stol.reset()
    monkeypatch.setattr(stol, "pick", lambda t: False)
    g = E2.GraPracownia(90, 0)
    w = E2.sesja(g, g.uczen("BAYES_MAP", {}), stol, budzet=2)[0]
    assert all(not r["wykonany"] and not r["odpowiedz"] and r["osiagniete"] == ["—"] * 6 for r in w["ruchy"]) and w["proby_do_kryterium"] is None


def test_realny_chwyt_podnosi_klocek_kontaktem():
    s = MJ.Stol("realny", seed=1)
    assert not s.d.eq_active.any() and s.pick(12) and not s.d.eq_active.any() and s.place(12, MJ.PLANSZA[1, 1])
    assert s.odczyt(MJ.PLANSZA[1]).tolist() == [-1, 12, -1]


def test_tablica_praw_lampy_zgadza_sie_z_definicja():
    rng = np.random.default_rng(3)
    T = L.Taca(rng.choice(L.N, 6, replace=False))
    X = L.TYPY[T.typy]
    for _ in range(3000):
        h, m, u = rng.integers(len(L.PRAWA)), rng.integers(64), rng.integers(len(L.UKLADY))
        r, a, n = L.PRAWA[h]
        kl = [int(k) for k in L.UKLADY[u] if k >= 0]
        c = [{int(X[k, 0]), 4 + int(X[k, 1]), 7 + int(X[k, 2]), 9 if L.MASY[m, k] else 10} for k in kl]
        jest = lambda x: any(x in y for y in c)
        t = (jest(a[0]) if r == "CECHA" else jest(a[0]) and jest(a[1]) if r == "KONIUNKCJA" else jest(a[0]) or jest(a[1]) if r == "DYSJUNKCJA" else sum(1 + L.MASY[m, k] for k in kl) >= a[0] if r == "PROG"
             else any(a[1] in c[i] and a[2] in c[j] for i in range(len(c)) for j in range(i + 1, len(c))) if a[0] == "przed" else a[1] in (c[0] if a[0] == "pierwszy" else c[-1]))
        assert T.tab[h, m, u] == (bool(t) ^ bool(n)), (L.opis(L.PRAWA[h]), kl)


@pytest.mark.parametrize("skad", L.RODZINY)
def test_uczen_lampy_nigdy_nie_odrzuca_prawdy(skad):
    S = L.Sesja(7, skad)
    u, n, e = L.Znawca(S.taca, np.random.default_rng(0), "eig", 0.34), 0, S.runda(0, 0)
    for _ in range(12):
        rodzaj, co = u.akcja(e)
        assert u.w[S.prawa[0], S.m] > 0
        wyn = S.sedzia(0, e, rodzaj, co)
        u.wynik(rodzaj, co, wyn)
        if rodzaj == "gotowe":
            if u.seria == 0 and wyn:  # kryterium: uczeń wie, że prawo się zmienia
                break
            n, e = n + 1, S.runda(0, n + 1)
    assert u.od_nowa == 0
    assert 2 <= S.taca.lampa(S.prawa[0], S.m)[e["egzamin"]].sum() <= L.N_EGZ - 2
