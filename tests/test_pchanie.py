"""Świat E9: ramię SO-ARM100 pcha klocek. Pchnięcie przez kinematykę odwrotną ma naprawdę przesuwać klocek,
a stan klocka z szumem ma się zgadzać z symulatorem."""
import numpy as np
import pytest

from src.sim.pchanie import KWADRAT, LATA, PROSTOKAT, STOL, Pchanie, punkty_pchniecia, roznica_kata

SRODEK = np.array([0.0, -0.20, 0.0])


@pytest.fixture(scope="module")
def swiat():
    return Pchanie(seed=0)


def przesuniecie(w, stan, phi, s, d):
    w.reset(stan)
    przed = w.stan()
    r = w.pchnij(phi, s, d)
    po = w.stan()
    u = np.array([np.cos(stan[2] + phi), np.sin(stan[2] + phi)])
    return r, (po[:2] - przed[:2]) @ u, (po[:2] - przed[:2]) @ np.array([-u[1], u[0]]), roznica_kata(po[2], przed[2])


def test_pchniecie_w_srodek_przesuwa_klocek_o_zadana_dlugosc(swiat):
    for phi in (0.0, np.pi / 2, np.pi, -np.pi / 2):
        wzdluz = []
        for d in (0.02, 0.035, 0.05):
            r, a, b, th = przesuniecie(swiat, SRODEK, phi, 0.0, d)
            assert r["wykonane"] and not r["poza"]
            assert abs(a - d) < 0.015 and abs(b) < 0.012 and abs(np.degrees(th)) < 12, (phi, d, a, b, th)
            wzdluz.append(a)
        assert wzdluz[0] < wzdluz[1] < wzdluz[2]


def test_pchniecie_bokiem_obraca_klocek_w_strone_zalezna_od_punktu_styku(swiat):
    for phi in (0.0, np.pi):  # zamknięty chwytak jest niesymetryczny, więc próg jest luźny, ale znak musi się zgadzać
        lewo = przesuniecie(swiat, SRODEK, phi, 0.02, 0.05)[3]
        prawo = przesuniecie(swiat, SRODEK, phi, -0.02, 0.05)[3]
        assert np.degrees(lewo) < -15 and np.degrees(prawo) > 15


def test_stan_z_szumem_zgadza_sie_z_symulatorem(swiat):
    swiat.reset(np.array([0.03, -0.18, 0.7]))
    assert np.allclose(swiat.stan(), [0.03, -0.18, 0.7], atol=1e-6)
    o = np.array([swiat.obs() for _ in range(2000)]) - swiat.stan()
    assert np.all(np.abs(o.mean(0)) < 4 * swiat.sigma / np.sqrt(2000))
    assert np.allclose(o.std(0), swiat.sigma, rtol=0.1)
    r = swiat.pchnij(0.0, 0.0, 0.04)  # „przed” i „po” to obserwacje stanu sprzed i po pchnięciu
    assert np.all(np.abs(r["po"] - swiat.stan()) < 5 * swiat.sigma)
    assert np.all(np.abs(r["przed"] - [0.03, -0.18, 0.7]) < 5 * swiat.sigma)


def test_poza_lata_wynik_powtarzalny_a_w_lacie_losowy():
    def wyniki(stan, lata):
        w = Pchanie(seed=3, lata=lata, sigma_xy=0.0, sigma_th=0.0)
        out = []
        for _ in range(8):
            w.reset(stan)
            r = w.pchnij(np.pi, 0.0, 0.05)
            out.append((r["po"] - r["przed"], r["w_lacie"]))
        return np.array([o[0] for o in out]), [o[1] for o in out]
    w_lacie = np.array([(LATA[0] + LATA[1]) / 2, (LATA[2] + LATA[3]) / 2, 0.0])
    poza, flagi = wyniki(SRODEK, True)
    assert not any(flagi) and poza.std(0).max() < 1e-9
    los, flagi = wyniki(w_lacie, True)
    assert all(flagi) and los[:, :2].std(0).max() > 0.004
    bez, flagi = wyniki(w_lacie, False)  # łata wyłączona: to samo miejsce jest powtarzalne
    assert not any(flagi) and bez.std(0).max() < 1e-9


def test_klocek_wypchniety_poza_stol_jest_zglaszany_a_nieosiagalne_pchniecie_nie_rusza_klocka(swiat):
    swiat.reset(np.array([STOL[1] - 0.01, -0.19, 0.0]))
    assert swiat.pchnij(0.0, 0.0, 0.06)["poza"]
    swiat.reset(SRODEK)
    przed = swiat.stan()
    r = swiat.pchnij(0.0, 0.0, 0.6)  # koniec drogi 57 cm od klocka — poza zasięgiem
    assert not r["wykonane"] and np.allclose(swiat.stan(), przed)
    assert not swiat.mozna(SRODEK, 0.0, 0.0, 0.6)


def test_mapa_zasiegu_zgadza_sie_z_kinematyka(swiat):
    rng = np.random.default_rng(0)
    n = 300
    stany = np.stack([rng.uniform(STOL[0], STOL[1], n), rng.uniform(STOL[2], STOL[3], n), rng.uniform(-np.pi, np.pi, n)], 1)
    phi, s, d = rng.uniform(-np.pi, np.pi, n), rng.uniform(-0.03, 0.03, n), rng.uniform(0.005, 0.09, n)
    ok = swiat.mozna(stany, phi, s, d)
    assert 0.5 < ok.mean() < 0.95
    swiat.sigma = swiat.sigma * 0  # bez szumu, żeby sprawdzać dokładnie te same punkty
    for i in np.flatnonzero(ok)[:60]:  # pchnięcie uznane za osiągalne musi dać się wykonać
        swiat.reset(stany[i])
        assert swiat.pchnij(phi[i], s[i], d[i])["wykonane"]
    swiat.sigma = Pchanie(seed=0).sigma


def test_prostokat_to_inne_cialo():
    w = Pchanie(PROSTOKAT, seed=0)
    r, a, b, th = przesuniecie(w, SRODEK, np.pi / 2, 0.0, 0.05)
    assert r["wykonane"] and a > 0.02
    assert PROSTOKAT.sym == 2 and KWADRAT.sym == 4
    assert np.isclose(roznica_kata(np.pi * 0.99, 0.0, 2), -0.01 * np.pi) and np.isclose(roznica_kata(np.pi / 2 + 0.1, 0.0, 4), 0.1)
    a0, b0 = punkty_pchniecia(np.array([0.0, -0.2, np.pi / 2]), 0.0, 0.01, 0.05)
    assert np.allclose(a0, [-0.01, -0.25]) and np.allclose(b0, [-0.01, -0.18])
