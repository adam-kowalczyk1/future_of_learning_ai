"""R4: testy kodu (krótkie biegi w katalogu tymczasowym; tylko symulacja)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest
import torch

spec = importlib.util.spec_from_file_location("R4", Path(__file__).resolve().parents[1] / "scripts/R4.py")
R4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R4)
E9 = R4.E9


@pytest.fixture(scope="module")
def kat(tmp_path_factory):
    """Mały uczeń L z E9 (50 pchnięć) jako dane sprzed zmiany."""
    d = tmp_path_factory.mktemp("r4")
    R4.OUT, R4.SRC, E9.OUT = d / "R4", d / "E9", d / "E9"
    torch.set_num_threads(1)
    E9.bieg("L", "KW", 3, True, lr=1e-3, kroki=20, n_push=50, co_ile=50, n_celow=2, tag="main", zapisz_po=())
    (R4.SRC / "wybor.json").write_text(json.dumps(dict(KW=dict(lr=1e-3, kroki=20, k_obr=500.0))))
    return d


def test_baza_odtwarza_wagi_E9(kat):
    zap = torch.load(R4.SRC / "main_KW_lata1_L_s3.pt")
    for _ in range(2):  # drugi raz z pamięci podręcznej
        M, koszt = R4.baza("main", "KW", 3, 5)
        assert max(float((zap[n] - p).abs().max()) for n, p in M.Z.state_dict().items()) == 0.0
    assert koszt["proby"] == 50 and koszt["kroki_uczenia"] == 40 and len(M.X) > 40
    assert R4.baza("main", "KW", 3, 1)[0].Z.E == 1


def test_korekta_dodaje_ostatni_blad():
    reg = E9.heur(500.0)
    st, phi, s, d = np.zeros(3), np.array([0.0]), np.array([0.01]), np.array([0.04])
    for forma, skala in (("stala", 1.0), ("prop", 2.0)):
        k = R4.Korekta(reg, 0.5, forma, 4)
        assert np.allclose(k(st, phi, s, d), reg(st, phi, s, d))  # bez pamięci = sama reguła
        k.po(st, 0.0, 0.01, 0.02, np.array([0.03, 0.0, 0.0]))  # pchnięcie o 2 cm przesunęło klocek o 3 cm, bez obrotu
        e = np.array([0.03, 0.0, 0.0]) - reg(st, phi, s, np.array([0.02]))[0]
        assert np.allclose(k(st, phi, s, d), reg(st, phi, s, d) + 0.5 * e * skala)
        k.reset()
        assert np.allclose(k(st, phi, s, d), reg(st, phi, s, d))


def test_ucz_mix_bierze_tylko_nowe_przy_f_1(kat):
    for f, skazone in ((1.0, False), (None, True)):
        M, _ = R4.baza("main", "KW", 3, 5)
        M.od = len(M.X)
        M.X = [x * np.nan for x in M.X]  # stare przykłady zatrute
        for _ in range(6):
            M.dodaj(np.zeros(8), np.array([0.01, 0.0, 0.0]))
        M.ucz_mix(5, f)
        assert bool(torch.isnan(M.Z.W[0]).any()) == skazone


def test_pomieszane_miesza_tylko_nowe(kat):
    M, _ = R4.baza("main", "KW", 3, 5)
    stare, M.od, M.pom_po = [y.copy() for y in M.Y], len(M.Y), True
    nowe = [np.array([0.001 * i, 0.0, 0.0]) for i in range(1, 21)]
    for y in nowe:
        M.dodaj(np.zeros(8), y)
    assert all(np.array_equal(a, b) for a, b in zip(stare, M.Y[:M.od]))
    po = np.array(M.Y[M.od:])[:, 0] * E9.SK[0]
    assert np.allclose(sorted(po), sorted(y[0] for y in nowe)) and not np.allclose(po, [y[0] for y in nowe])


def test_ocen_jak_w_E9(kat):
    k, reg = E9.BODIES["KW"], E9.heur(500.0)
    zad = R4.cele("KW", 3, 3)[0]
    a = R4.ocen(reg, R4.Pchanie(k, seed=5), zad, np.random.default_rng(1), k.sym)
    b = E9.ocen(reg, R4.Pchanie(k, seed=5), zad, np.random.default_rng(1), k.sym, R4.KRYT)
    assert all(a[n] == b[n] for n in b)


def test_cele_stale_i_z_pliku(kat):
    a, ha = R4.cele("KW", 3, 4)
    b, hb = R4.cele("KW", 3, 4)
    assert ha == hb and (R4.OUT / "cele_KW_s3_n4.npy").exists() and all(np.array_equal(x[0], y[0]) and np.array_equal(x[1], y[1]) for x, y in zip(a, b))
    assert R4.cele("KW", 4, 4)[1] != ha


def test_podkladka_zmienia_tarcie():
    k = E9.BODIES["PR"]
    w = R4.Pchanie(k, seed=0, lata=False)
    R4.podkladka(w, k, 2.0)
    w.reset(np.array([0.0, -0.2, 0.0]))
    assert w.pchnij(np.pi / 2, 0.0, 0.03)["wykonane"] and np.isclose(w.m.geom_friction[w.gk, 0], 2 * k.fric)


@pytest.mark.parametrize("uczen", R4.UCZNIOWIE)
def test_bieg_kazdego_ucznia(kat, uczen):
    o = R4.bieg(uczen, "KW", 3, 0.5, "main", f=0.5, K=0.5, forma="prop", tag="t", n_po=10, oceny=(0, 5, 10), n_powrot=5, n_celow=2)
    po = R4.OUT / f"t_KW_z0.5_{uczen}_s3_po.pt"  # wagi po zmianie zapisane tylko u uczniów, którzy się douczają, i różne od wag sprzed zmiany
    assert po.exists() == (uczen in R4.UCZY_SIE)
    if po.exists():
        przed = torch.load(R4.OUT / f"baza_main_KW_lata1_L_s3_E{1 if uczen == 'B_JEDEN' else 5}.pt")
        assert any(not torch.equal(v, przed[k]) for k, v in torch.load(po).items())
    z = json.loads((R4.OUT / f"t_KW_z0.5_{uczen}_s3.json").read_text())
    assert set(z["po"]) == {"0", "5", "10"} and set(z["powrot"]) == {"0", "5"} and 0 <= z["przed"]["sukces"] <= 1
    assert z["cele"] == R4.cele("KW", 3, 2)[1]
    if uczen in R4.UCZY_SIE:
        assert 0 < z["pchniecia_cwiczebne"] <= 15 and z["kroki_uczenia_po_zmianie"] == 3 * 4 and z["koszt_z_gory"]["proby"] == 50
        assert (z["pchniecia"][0][2] is None) == (uczen == "B_JEDEN")
    else:
        assert z["pchniecia_cwiczebne"] == 0 and z["kroki_uczenia_po_zmianie"] == 0
    assert z["E"] == dict(A_KOREKTA=0, A0_HEUR=0, BK_ZAMR=1, B_JEDEN=1).get(uczen, 5) and o["czas_s"] > 0


def test_analiza_pole_i_odzyskanie():
    spec = importlib.util.spec_from_file_location("R4a", Path(__file__).resolve().parents[1] / "scripts/R4_analyze.py")
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    o = dict(oceny=[0, 10, 30], przed=dict(sukces=0.8), po={"0": dict(sukces=0.4), "10": dict(sukces=0.8), "30": dict(sukces=0.6)})
    assert np.isclose(A.pole(o), (0.6 * 10 + 0.7 * 20) / 30)
    assert A.odzyskanie(o) is None  # próg 0,72: tylko jedna ocena powyżej, potrzeba dwóch z rzędu
    o["po"]["30"]["sukces"] = 0.75
    assert A.odzyskanie(o) == 10
    assert A.mediana_cenz([10, None, 30]) == 30 and A.mediana_cenz([None, None, 30]) is None
    w = [[1, t, 0.1 + 0.01 * t, 0.2, float(t), float(t), 1.0, 0.0, 0.0] for t in range(60)]
    z = A.zgodnosc(dict(pchniecia=w))
    assert z["caly"]["zgodna_pomylka_10proc"] == 0.0 and z["caly"]["spearman_U"] > 0.99  # rozbieżność rośnie razem z błędem
