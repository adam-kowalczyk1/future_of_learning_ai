"""Testy gry „Pracownia” w wersji 0b: neutralny zapas, jeden przykład, pytania o dowolną trójkę, głębokość 3."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

from src.sim import pracownia_b as B
from src.sim.pracownia import N, RODZINY, META

ROOT = Path(__file__).resolve().parents[1]
PLIK = ROOT / "logs" / "PRAC" / "przestrzen_b.npz"
pytestmark = pytest.mark.skipif(not PLIK.exists(), reason="brak policzonej przestrzeni praw")


@pytest.fixture(scope="module")
def E():
    spec = importlib.util.spec_from_file_location("PRAC_E0b", ROOT / "scripts" / "PRAC_E0b.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def P(E):
    return E.przestrzen()


def probka(P, rng, ile=4):
    return [int(h) for g in (1, 2, 3) for z in range(3) for h in rng.choice(np.flatnonzero((P.g == g) & (P.z == z)), ile, replace=False)]


def test_wypelnienie_zapala_lampe_i_ma_szesc_roznych_klockow(P):
    rng, n = np.random.default_rng(0), 0
    for h in probka(P, rng):
        prawo = P.prawo(h)
        e = prawo.przyklad(rng)
        if e is None:
            continue
        w = B.wypelnienie(prawo.tab, prawo.z, e, rng)
        assert len(set(w.ravel().tolist())) == 6 and prawo.plansze(np.vstack([e, w])[None])[0]
        n += 1
    assert n >= 20


def test_liczba_poprawnych_zgadza_sie_z_losowaniem(P):
    rng = np.random.default_rng(1)
    for z in range(3):
        h = int(np.flatnonzero((P.g == 1) & (P.z == z))[0])
        prawo = P.prawo(h)
        e = prawo.przyklad(rng)
        ile = B.ile_poprawnych(prawo.tab, prawo.z, e)
        los = np.array([rng.permutation(N)[:6].reshape(2, 3) for _ in range(40000)])
        traf = prawo.plansze(np.concatenate([np.broadcast_to(e, (len(los), 1, 3)), los], 1)).sum()
        oczek = ile / B.N_WYP * len(los)
        assert abs(traf - oczek) < 5 * np.sqrt(oczek + 1) + 2


def test_lampa_ucznia_zgadza_sie_z_sedzia(P):
    rng = np.random.default_rng(2)
    h = np.array(probka(P, rng))
    for _ in range(20):
        pl = rng.integers(N, size=(3, 3))
        assert (P.lampa(h, pl) == [P.prawo(x).plansze(pl[None])[0] for x in h]).all()
    tr = B.TR[B.QTR[rng.integers(len(B.QTR), size=30)]]
    assert (P.linie(h, B.ind(tr[:, 0], tr[:, 1], tr[:, 2])) == np.array([P.prawo(x).rzedy(tr) for x in h])).all()


def test_prawdziwe_prawo_nie_wypada_z_posterioru(E, P):
    rng = np.random.default_rng(3)
    for h in probka(P, rng, 1):
        prawo = P.prawo(h)
        if prawo.przyklad(np.random.default_rng(9)) is None:
            continue
        u = E.Znawca(tryb="eig", tau=0.5, rng=np.random.default_rng(4))
        for n in range(8):
            e = E.przyklad(prawo, 5, h, n)
            rodzaj, co = u.akcja(e)
            lampa = bool(prawo.rzedy(co[None])[0]) if rodzaj == "pytanie" else bool(prawo.plansze(np.vstack([e, co])[None])[0])
            u.wynik(rodzaj, co, lampa)
            assert u.seria == 0 and u.zyw[0] > h or h in u.zyw or u.od_nowa == 0 and u.seria == 0 and len(u.zyw) == len(P.z)


def test_losowy_i_g_plus(E):
    rng = np.random.default_rng(5)
    for prawo in B.G_PLUS_B:
        e = prawo.przyklad(rng)
        los = np.array([np.vstack([e, rng.permutation(N)[:6].reshape(2, 3)]) for _ in range(20000)])
        assert prawo.plansze(los).mean() <= B.P_MAX
        assert prawo.rzedy(los[:, 1], e).shape == (len(los),)
    rodzaj, co = E.Losowy(rng).akcja(None)
    assert rodzaj == "gotowe" and len(set(co.ravel().tolist())) == 6


def test_podzial_odklada_tylko_osobne_rodziny(P):
    et = B.podzial(P, rot=0)
    fam = np.array([RODZINY.index(m["rodzina"]) for m in META] + [-1])
    L = np.stack([P.i, P.j, P.k]).astype(int)
    ma = lambda r: (fam[L] == RODZINY.index(r)).any(0)
    assert ma(B.OSOBNE[0])[et == 1].all() and not ma(B.OSOBNE[0])[et != 1].any()
    assert not (ma(B.OSOBNE[0]) | ma(B.OSOBNE[1]))[et == 0].any() and (P.g[et == 3] == 3).all() and (P.g[et == 0] <= 2).all()
    assert (np.bincount(et, minlength=len(B.ETYKIETY)) > 0).all()


def test_przyklad_sprzeczny_z_posteriorem_nie_gubi_przykladu(E, P):
    """Błąd z pierwszego podejścia do biegu głównego: gdy nowy przykład przeczy wszystkim pozostałym prawom, uczeń zaczyna od nowa i MA nadal ten przykład."""
    rng = np.random.default_rng(7)
    u = E.Znawca(tryb="map", rng=rng)
    h = int(np.flatnonzero((P.g == 1) & (P.z == 0))[0])
    e = P.prawo(h).przyklad(rng)
    u.zyw = np.flatnonzero((P.z != 1) & ~P.linie(np.arange(len(P.z)), [B.ind(*e)])[:, 0])[:50]  # same prawa sprzeczne z przykładem
    rodzaj, co = u.akcja(e)
    assert u.od_nowa == 1 and u.e is e and h in u.zyw
    u.wynik(rodzaj, co, False)
