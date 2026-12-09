"""E9: geometria skutku pchnięcia, model w przód (zespół), kontrola pomieszana, rejony i krótki bieg każdego ucznia."""
import importlib.util
import json

import numpy as np
import pytest

from src.sim.pchanie import LATA, STOL

spec = importlib.util.spec_from_file_location("E9", "scripts/E9.py")
E9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E9)


def test_skutek_i_nastepny_sa_odwrotne_a_blad_kata_uwzglednia_symetrie():
    rng = np.random.default_rng(0)
    przed, phi, out = rng.uniform(-0.1, 0.1, (50, 3)), rng.uniform(-3, 3, 50), rng.uniform(-0.05, 0.05, (50, 3))
    po = E9.nastepny(przed, phi, out)
    assert np.allclose(E9.skutek(przed, po, phi, 1), out)
    p, a = E9.koszt(np.array([0.003, 0.004, np.pi / 2 + 0.1]), np.array([0.0, 0.0, 0.0]), 4)
    assert np.isclose(p, 5.0) and np.isclose(a, np.degrees(0.1))
    assert E9.blisko(p, a, (5.0, 6.0)) and not E9.blisko(p, a, (5.0, 5.0))


def test_lata_szumu_to_jedna_komorka_polozenia_w_podziale_na_rejony():
    srodek = np.array([(LATA[0] + LATA[1]) / 2, (LATA[2] + LATA[3]) / 2, 0.1])
    r = int(E9.rejon(srodek, 4))
    assert r // E9.REG[2] == E9.REG[0] * E9.REG[1] - 1  # ostatnia komórka położenia
    naroznik = np.array([STOL[0] + 0.001, STOL[2] + 0.001, 0.1])
    assert int(E9.rejon(naroznik, 4)) == 0
    assert len({int(E9.rejon(np.array([x, y, th]), 2)) for x in np.linspace(STOL[0], STOL[1], 9) for y in np.linspace(STOL[2], STOL[3], 5) for th in np.linspace(0, 3.1, 7)}) == E9.K_REG


def test_zespol_uczy_sie_skutku_a_pomieszane_etykiety_nie_bija_sredniej():
    rng = np.random.default_rng(1)
    X = rng.uniform(-1, 1, (400, 8))
    Y = np.stack([0.04 * X[:, 7], 0.01 * X[:, 6], -0.2 * X[:, 6] * X[:, 7]], 1)  # skutek zależny od punktu styku i długości
    bledy = {}
    for pom in (False, True):
        M = E9.Model(0, 3e-3, pomieszane=pom)
        for x, y in zip(X[:300], Y[:300]):
            M.dodaj(x, y)
        M.ucz(1500)
        mu, U, V = M(X[300:])
        assert mu.shape == (100, 3) and U.shape == (100,) and V.shape == (100,)
        bledy[pom] = np.abs(mu - Y[300:]).mean() / np.abs(np.mean(M.Y, 0) * E9.SK - Y[300:]).mean()
    assert bledy[False] < 0.3  # dużo lepiej niż przewidywanie samej średniej
    assert bledy[True] > 0.9  # pomieszane: nie lepiej niż średnia


def test_niezgoda_zespolu_jest_wieksza_poza_danymi():
    rng = np.random.default_rng(2)
    X = rng.uniform(-1, 0, (300, 8))
    M = E9.Model(0, 3e-3)
    for x in X:
        M.dodaj(x, np.array([0.04 * x[7], 0.0, 0.0]))
    M.ucz(1500)
    assert M(rng.uniform(1, 2, (200, 8)))[1].mean() > 5 * M(rng.uniform(-1, 0, (200, 8)))[1].mean()


@pytest.mark.parametrize("uczen", E9.UCZNIOWIE)
def test_krotki_bieg_kazdego_ucznia_zapisuje_komplet_miar(uczen, tmp_path, monkeypatch):
    monkeypatch.setattr(E9, "OUT", tmp_path)
    o = E9.bieg(uczen, "KW", 0, True, n_push=50, co_ile=50, n_celow=3, zapisz_po=(25,))
    assert o["pchniecia"] == [25, 50] and set(o["ocena"]) == {"15", "5"}
    assert len(o["ocena"]["5"]["sukces"]) == 2 and len(o["model"]) == 2 and len(o["udzial_rejonow"][-1]) == E9.K_REG
    z = o["zmarnowane"][-1]
    d = np.load(tmp_path / f"dane_E9_KW_lata1_{uczen}_s0.npz")
    assert len(d["X"]) == len(d["dane"]) == 50 - z["brak_kandydatow"] - z["kinematyka"]
    assert json.loads((tmp_path / f"E9_KW_lata1_{uczen}_s0.json").read_text())["koszt_z_gory"]["proby"] == 50
    assert sum(o["udzial_rejonow"][-1]) == len(d["X"])
    assert np.all(np.diff(d["dane"][:, 0]) > 0) and d["dane"][-1, 0] <= 49  # numer pchnięcia rośnie
    assert (tmp_path / f"E9_KW_lata1_{uczen}_s0_t25.pt").exists()  # stan pośredni (w biegu głównym po 500 pchnięciach)


def test_heurystyka_i_losowe_bez_uczenia(tmp_path, monkeypatch):
    monkeypatch.setattr(E9, "OUT", tmp_path)
    h = E9.ocena_bez_uczenia("HEUR", "KW", 0, True, n_celow=12)
    los = E9.ocena_bez_uczenia("LOS0", "KW", 0, True, n_celow=12)
    assert h["ocena"]["15"]["sukces"] > los["ocena"]["15"]["sukces"] and h["ocena"]["15"]["sukces"] >= 0.5
    out = E9.heur(500.0)(None, np.zeros(2), np.array([0.01, -0.01]), np.array([0.05, 0.05]))
    assert np.allclose(out[:, 0], 0.05) and out[0, 2] < 0 < out[1, 2]


def test_analiza_pchniecia_do_kryterium_wymagaja_dwoch_ocen_z_rzedu_a_pole_pomija_wczesne_oceny():
    spec = importlib.util.spec_from_file_location("E9_analyze", "scripts/E9_analyze.py")
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    o = {"pchniecia": [25, 50, 100, 200, 300, 400], "ocena": {"5": {"sukces": [0.9, 0.1, 0.62, 0.5, 0.6, 0.7]}}}
    assert A.do_kryterium(o, "5") == 300  # 0,62 przy 100 nie liczy się, bo następna ocena spada poniżej progu
    assert np.isclose(A.pole(o, "5"), np.mean([0.62, 0.5, 0.6, 0.7]))
    o["ocena"]["5"]["sukces"] = [0.1] * 6
    assert A.do_kryterium(o, "5") is None
    assert A.med([100, None, 300]) == 300 and A.med([100, None, None]) is None
