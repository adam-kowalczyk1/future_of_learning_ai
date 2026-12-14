"""E16: światy treningowe/walidacyjne/testowe rozłączne, polityka z cechami kandydatów, uczona wartość (zapis/odczyt), kontrola zamrożona, etykiety z własnych skutków."""
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "scripts"), str(Path(__file__).resolve().parents[1])]
import E15  # noqa: E402
import E16  # noqa: E402


def test_swiaty_deterministyczne_i_rozlaczne():
    a, b = E16.swiat_los("tr", 200, 1), E16.swiat_los("tr", 200, 1)
    assert a == b and E15.ZMIANY[a] == E15.ZMIANY[b]
    rodz = {E16.swiat_los("tr", 200, i).split("_")[1] for i in range(4)}
    assert rodz == set(E16.RODZ_TR)  # każda rodzina wchodzi
    # wartości treningowe leżą w zakresie; testowe (tarcie 2, rozmiar 1,3, stół 10°) poza nim
    for i in range(0, 40, 4):
        v = E15.ZMIANY[E16.swiat_los("tr", 201 + i, i)][0]["mnoznik"]
        assert E16.RODZ_TR["tarcie"][0] <= v <= E16.RODZ_TR["tarcie"][1] < 2.0
    assert E15.ZMIANY[E16.swiat_los("tr", 5, 3)][0]["deg"] <= 7.0 and abs(E15.ZMIANY[E16.swiat_los("tr", 5, 3)][0]["deg"]) < 10.0
    assert {z for z, _ in E16.swiaty_testowe()} == {"t_tarcie", "t_rozmiar", "t_stol", "klocek", "t_naped", "t_srodek"}
    assert E16.swiat_los("wal", 300, 0) != E16.swiat_los("tr", 300, 0)  # role dają różne światy


def test_polityka_e160_e161_i_etykiety(tmp_path):
    M, h, _ = E15.faza1("K0", "KW", 100, n_push=60)
    w, k = E15.swiat("KW", 100, None, 3)
    X = np.random.default_rng(0).normal(size=(200, E16.D_WEJ))
    v, r2 = E16.trenuj_wartosc(X, X[:, 0] + 0.1 * np.random.default_rng(1).normal(size=200), np.repeat(np.arange(10), 20).astype(str), 5)
    assert r2 > 0.3  # uczy się prostej zależności
    f = tmp_path / "v.pt"
    v.zapisz(f)
    assert np.allclose(E16.Wartosc.wczytaj(f)(X[:5]), v(X[:5]), atol=1e-5)
    for reg, par in (("e160", dict(w=[1, 0, 0, 0.5])), ("e161", None), ("cel", None), ("los", None)):
        p = E16.Pol(M, k, w, np.random.default_rng(0), reg, par, v, 0.1)
        wyn = [p.krok() for _ in range(6)]
        assert p.t == 6 and all(r is None or r[0].shape == (8,) for r in wyn)
        assert all(x.shape == (E16.D_WEJ,) for x in p.rec) and np.isfinite(np.array(p.rec)).all()


def test_adaptuj_etykiety_i_zamrozony():
    M, h, _ = E15.faza1("K0", "KW", 100, n_push=60)
    r, M2, prob = E16.adaptuj(M, "KW", 100, "klocek", "e161", 5, n=10, oceny=(0, 10), stare=False, vnet=E16.Wartosc(np.zeros(E16.D_WEJ), np.ones(E16.D_WEJ), __import__("torch").nn.Sequential(__import__("torch").nn.Linear(E16.D_WEJ, 1))), eps=0.1, sonda_n=8)
    assert len(prob) == 10 and r["pchniecia"] == 18 and np.isfinite(np.array(prob)).all() and "e0" in r and r["E"].shape == (3, 8) and len(r["S"]) == 10 and len(r["blk"]) == 10 and r["nn"].shape == (10, 5)
    zam = E16.zamrozony(M, "KW", 100, "klocek")
    assert set(zam) == {"sukces_300", "sukces_0", "stary_300", "stary_0"}
