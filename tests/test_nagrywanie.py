"""Nagrywanie nie zmienia symulacji i wiernie odtwarza stany, zdarzenia i zdjęcia."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.sim import pchanie as P  # noqa: E402
from src.sim.nagrywanie import Nagranie  # noqa: E402


def _bieg(n=None):
    w = P.Pchanie(P.PROSTOKAT, seed=1, lata=False); w.reset(np.array([0.0, -0.2, 0.3]))
    if n:
        n.scena(w.m, w.d, dict(nazwa="próba"))
    w.pchnij(0.2, 0.005, 0.05); return w


def test_nagranie(tmp_path):
    a = _bieg().d.qpos.copy(); n = Nagranie(dict(x=1))
    with n.sledz():
        w = _bieg(n); n.zdarzenie("koniec", prawda=w.stan()); x = np.zeros((8, 8, 3), np.uint8) + 120; n.obraz("oko", x)
    assert np.array_equal(a, w.d.qpos)  # ten sam przebieg co do bitu
    n.zapisz(tmp_path / "n"); m = Nagranie.wczytaj(tmp_path / "n")
    assert np.allclose(m.Q[-1], a, atol=1e-6) and abs(m.T[-1] - w.d.time) < 0.02 and np.diff(m.T).min() >= 0 and np.diff(m.T).max() < 0.06
    assert m.zdarzenia[0]["typ"] == "koniec" and np.abs(m.obrazek(0).astype(int) - x).max() < 4 and m.qpos(0.0)[1] == 0
