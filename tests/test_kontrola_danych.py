"""Kontrola danych wykrywa odtworzony błąd zjazdów (stół pochylony + łata tarcia) i przepuszcza poprawne światy."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from src.sim.kontrola_danych import sprawdz, wymagaj  # noqa: E402
import E17_4 as T  # noqa: E402


def sesja(body, deg, lata, n=200):
    k = T.E9.BODIES[body]
    w = T.E15.Ukryty(k, seed=5, zmiany=T.E16.spec("stol", float(deg), "x") if deg else [], lata=lata)
    X, Y = T.E16.sonda(w, k, np.random.default_rng(1), n)
    return X, Y


@pytest.mark.parametrize("body", ["PR", "KW"])
def test_poprawne_swiaty_przechodza(body):
    for deg, lata in ((0, True), (0, False), (14, False)):
        assert sprawdz(*sesja(body, deg, lata)) == [], (body, deg, lata)


def test_odtworzony_blad_zjazdow_jest_wykryty():
    X, Y = sesja("PR", 14, True)
    z = sprawdz(X, Y)
    assert any("przekątna stołu" in q for q in z) and any("odstających" in q for q in z)
    with pytest.raises(ValueError):
        wymagaj(X, Y)


def test_inne_usterki():
    X, Y = sesja("KW", 0, False, 120)
    assert sprawdz(X, np.where(np.arange(len(Y))[:, None] == 3, np.nan, Y)) == ["wartości nieskończone albo NaN"]
    assert any("powtórzonych" in q for q in sprawdz(X, np.repeat(Y[:1], len(Y), 0)))
    assert any("jednostkowym" in q for q in sprawdz(X * 1.1, Y))
