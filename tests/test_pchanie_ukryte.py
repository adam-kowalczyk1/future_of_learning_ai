"""Świat R4b z ukrytą przyczyną: każda przyczyna zmienia to, co ma zmieniać, a ruchy-pytania to pokazują."""
import numpy as np
import pytest

from src.sim import pchanie as P
from src.sim import pchanie_ukryte as U

ST = np.array([0.0, -0.20, 0.3])
KW = dict(sigma_xy=0.0, sigma_th=0.0, sigma_t=0.0, lata=False)


def swiat(*zm, **kw):
    w = U.Ukryty(P.KWADRAT, seed=0, zmiany=zm, **{**KW, **kw})
    w.reset(ST)
    return w


def test_bez_przyczyny_jak_swiat_bazowy():
    a, b = swiat(), P.Pchanie(P.KWADRAT, seed=0, lata=False, sigma_xy=0.0, sigma_th=0.0)
    b.reset(ST)
    a.pchnij(0.4, 0.01, 0.05), b.pchnij(0.4, 0.01, 0.05)
    assert np.allclose(a.stan(), b.stan(), atol=1e-9) and a.proby == 1


def test_epizody_powtarzalne_i_kazda_przyczyna_raz():
    e = U.losuj_epizody(7)
    assert e == U.losuj_epizody(7) and sorted(z["przyczyna"] for z in e) == sorted(U.LISTA)
    assert len({tuple(z["przyczyna"] for z in U.losuj_epizody(s)) for s in range(12)}) > 3 and len(U.skrot()) == 16


def test_kamera_przesuwa_obraz_nie_swiat():
    w = swiat(dict(przyczyna="kamera", przes_mm=10, kierunek_rad=0.0))
    assert np.allclose(w.obs()[:2] - w.stan()[:2], [0.010, 0]) and np.allclose(U.obraz_odwr(w.obs()[:2], w._przes, w._obrot), w.stan()[:2])
    r = w.pytanie_znacznik()
    n = swiat().pytanie_znacznik()  # serwa mają własny uchyb ok. 2 mm — liczy się różnica wobec świata bez przyczyny
    assert r["kontakt"] and np.allclose(np.array(r["roznica"]) - n["roznica"], [0.010, 0], atol=5e-4) and np.linalg.norm(n["roznica"]) < 0.004
    w = swiat(dict(przyczyna="kamera", obrot_deg=3.0))
    assert abs(w.obs()[2] - w.stan()[2] - np.radians(3)) < 1e-9


def test_naped_nie_dojezdza_a_naprawa_przywraca():
    w = swiat(dict(przyczyna="naped", droga=0.95))
    r = w.pytanie_znacznik()
    assert not r["kontakt"] and np.linalg.norm(r["roznica"]) > 0.004
    w.skala_polecen = 1 / 0.95
    assert w.pytanie_znacznik()["kontakt"] and w.proby == 2
    assert swiat().pytanie_znacznik()["kontakt"]


def test_opoznienie_widac_w_czasie_dojscia_i_nie_zmienia_pchniecia():
    a, b = swiat(), swiat(dict(przyczyna="opoznienie", kroki=3))
    ta, tb = a.pytanie_pusty()["czas"], b.pytanie_pusty()["czas"]
    assert 0.003 < tb - ta < 0.009
    a.reset(ST), b.reset(ST)
    a.pchnij(0.4, 0.01, 0.05), b.pchnij(0.4, 0.01, 0.05)
    assert np.linalg.norm(a.stan()[:2] - b.stan()[:2]) < 0.002


def test_tarcie_zmienia_skutek_pchniecia():
    a, b = swiat(), swiat(dict(przyczyna="tarcie", mnoznik=2.0))
    assert b.k.fric == pytest.approx(2 * a.k.fric)
    a.pchnij(0.4, 0.02, 0.06), b.pchnij(0.4, 0.02, 0.06)
    assert not np.allclose(a.stan(), b.stan(), atol=1e-4)


def test_dotkniecie_klocka_lapie_falszywy_obraz():
    """Cztery punkty 3 mm od krawędzi: bez przyczyny cztery styki (po odjęciu znanego uchybu serw), przy obrazie przesuniętym o 5 albo 10 mm — brak styku."""
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("R4b_lib", Path(__file__).resolve().parents[1] / "scripts/R4b_lib.py")
    L = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(L)
    kal, n = L.kalibruj(swiat())  # uchyb serw (do ok. 3 mm) zmierzony w świecie nominalnym
    popr = lambda p: -kal.uchyb(p)[0]
    assert n == 2 * 3 + 20
    w = swiat()
    w.reset(np.array([0.0, -0.20, 0.0]))
    r = w.dotknij_klocka(poprawka=popr)
    assert r["kontakt"] and r["styki"] == [True] * 4 and w.proby == 1
    for mm, kier in ((10, 0.0), (5, 0.0), (10, np.pi / 4), (5, -2.0)):  # 5 mm dokładnie po przekątnej (3,5 mm na oś) jest na granicy wykrycia
        w = swiat(dict(przyczyna="kamera", przes_mm=mm, kierunek_rad=kier))
        w.reset(np.array([0.0, -0.20, 0.0]))
        assert not w.dotknij_klocka(poprawka=popr)["kontakt"], (mm, kier)
    w = swiat(dict(przyczyna="opoznienie", kroki=3))
    w.reset(np.array([0.05, -0.18, 0.4]))
    assert w.dotknij_klocka(poprawka=popr)["kontakt"]
