"""E15: harmonogram zmian (zrównoważony), świat testowy niezależny od ramienia, przenoszenie wag, wznowienie składowych, reguły ćwiczeń."""
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "scripts"), str(Path(__file__).resolve().parents[1])]
import E15  # noqa: E402


def test_harmonogram_zrownowazony():
    L = E15.WYBRANE
    poz = [[E15.harmonogram(s, L)[j] for s in range(5)] for j in range(3)]
    assert all(sorted(p) == sorted(L) for p in poz)  # w cyklu 5 ziaren każda zmiana na każdej pozycji raz
    assert all(len(set(E15.harmonogram(s, L))) == 3 for s in range(12))


def test_cele_stale_i_rozlaczne_z_E9():
    a, b = E15.cele15("KW", 100), E15.cele15("KW", 100)
    assert all((x[0] == y[0]).all() and (x[1] == y[1]).all() for x, y in zip(a, b))
    c = E15.cele15("KW", 101)
    assert not np.allclose(a[0][1], c[0][1])
    e9 = E15.E9.zadania(E15.E9.BODIES["KW"], 100)
    assert not np.allclose(a[0][1], e9[0][1])


def test_ocena_niezalezna_od_ramienia_i_powtarzalna(tmp_path):
    M = E15.nowy_model(1)
    a, b = E15.ocena(M, "KW", 100, None, 0), E15.ocena(M, "KW", 100, None, 0)
    assert a == b  # ten sam model, ten sam t → ten sam wynik (świat testowy startuje identycznie)


def test_wagi_przenosza_sie_i_resume(tmp_path, monkeypatch):
    monkeypatch.setattr(E15, "OUT", tmp_path)
    M, hist, _ = E15.faza1("K3", "KW", 100, n_push=60)
    f = tmp_path / "m.pt"
    E15.zapisz_model(M, hist, f)
    M2, h2 = E15.wczytaj_model(f, 100)
    x = np.random.default_rng(0).normal(size=(3, 8))
    assert np.allclose(M(x)[0], M2(x)[0], atol=1e-6) and len(M2.X) == len(M.X)
    J = E15.Jednostka("KW", 100, "t")
    n = []
    J.zrob("a", lambda: (n.append(1), dict(x=1))[1])
    J2 = E15.Jednostka("KW", 100, "t")  # nowy proces: wczytuje zapisany wynik
    J2.zrob("a", lambda: (n.append(1), dict(x=2))[1])
    assert len(n) == 1 and J2.w["skladowe"]["a"]["x"] == 1


def test_regula_los_nie_uzywa_modelu_do_wyboru():
    w, k = E15.swiat("KW", 100, None, 5)
    M = E15.nowy_model(1)
    c = E15.Cwicz(M, k, w, np.random.default_rng(0), "los")
    wyn = [c.krok() for _ in range(5)]
    assert c.n == 5 and all(x is None or x[0].shape == (8,) for x in wyn) and not any(len(h) for h in c.hist)


def test_lancuch_zadanie1_startuje_od_N0(tmp_path, monkeypatch):
    """Łańcuch: zadanie 1 czyta wagi zadania 0 (to samo co niezależne N0), nie nieistniejące L0."""
    monkeypatch.setattr(E15, "OUT", tmp_path)
    monkeypatch.setattr(E15, "N2", 5)
    monkeypatch.setattr(E15, "OCENY2", (0, 5))
    J = E15.Jednostka("KW", 100, "t")
    M, hist, _ = E15.faza1("K1", "KW", 100, n_push=30)
    E15.zapisz_model(M, hist, J.dir / "f1_K1_KW_s100.pt")
    monkeypatch.setattr(E15, "faza2", lambda M, h, *a, **k: (dict(krzywa={"0": {"sukces": 0.0}}, stary={}, kroki_uczenia=0, pchniecia=0, czas_s=0), M, h))
    J.zad("K1", 0)
    J.zad("K1", 1, lancuch=True)
    assert "K1|cel|L1" in J.w["skladowe"]


def test_cele_obrot_ten_sam_xy_inny_kat():
    c = E15.cele_obrot("KW", 100)
    assert all(np.allclose(s[:2], g[:2]) for s, g in c)
    d = [abs((g[2] - s[2] + np.pi) % (2 * np.pi) - np.pi) for s, g in c]
    assert min(d) >= np.radians(59.9) and max(d) <= np.radians(150.1)


def test_aba_i_obrot(tmp_path, monkeypatch):
    monkeypatch.setattr(E15, "OUT", tmp_path)
    monkeypatch.setattr(E15, "N2", 5)
    J = E15.Jednostka("KW", 100, "t")
    M, hist, _ = E15.faza1("K1", "KW", 100, n_push=30)
    E15.zapisz_model(M, hist, J.dir / "f1_K1_KW_s100.pt")
    E15.zapisz_model(M, hist, J.dir / "m_K1_cel_L1_KW_s100.pt")
    monkeypatch.setattr(E15, "faza2", lambda M, h, b, s, zm, reg, idx, **k: (dict(krzywa={"0": {"sukces": 0.0}}, stary={}, kroki_uczenia=0, pchniecia=0, czas_s=0, idx=idx), M, h))
    r = J.aba("K1")
    assert r["idx"] == 20 and r["zmiana"] == E15.harmonogram(100, E15.zmiany_rdzenia())[0]
