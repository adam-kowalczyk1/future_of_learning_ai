"""E23: wzrok nie ma dostępu do stanu świata; nowe kształty i uszkodzenia działają; V1s domyślnie = V1."""
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / "scripts")]
import E23 as V  # noqa: E402


def test_wzrok_tylko_z_obrazu():
    w, k = V.swiat(np.zeros(6), 3); w.reset(np.array([0.03, -0.2, 0.5])); c = V.kamera(k, "gora", None, 1, w._droga); o = V.Wzrok("V1", c, V.puste("gora", 3))
    x = c.zdjecie(w); a = o(x); w.reset(np.array([-0.05, -0.18, 1.2])); b = o(x)  # podmiana stanu po zdjęciu nie zmienia odczytu
    assert a["x"] == b["x"] and a["kat"] == b["kat"]
    assert V.blad(a, np.array([0.03, -0.2, 0.5]))[0] < 2


def test_ksztalty_i_uszkodzenia():
    for ks in ("owal", "trojkat", "szesciokat"):
        w, k = V.swiat(np.zeros(6), 3, ks); w.reset(np.array([0.0, -0.2, 0.3])); w.oczy(V.Wzrok("V1", V.kamera(k, "gora", None, 1), V.puste("gora", 3)))
        st = w.stan(); r = w.pchnij(0.0, 0.0, 0.04, przed=st); d = w.stan() - st
        assert r["wykonane"] and abs(st[2] - 0.3) < 1e-6 and 0.01 < np.hypot(*d[:2]) < 0.08 and abs(w.d.qpos[w.bq + 2] - 0.015) < 0.003
    w, k = V.swiat(np.zeros(6), 3); q0, _ = w.ik(np.array([0.0, -0.2, 0.05]), V.PP.HOME)
    a = np.radians(3); w.zepsuj(zgiecie=np.array([np.cos(a / 2), np.sin(a / 2), 0, 0])); q1, _ = w.ik(np.array([0.0, -0.2, 0.05]), V.PP.HOME)
    assert np.allclose(q0, q1)  # robot o zgięciu nie wie
    w, k = V.swiat(np.zeros(6), 3); w.zepsuj(zero=np.r_[0.03, np.zeros(4)]); assert abs(w.ik(np.array([0.0, -0.2, 0.05]), V.PP.HOME)[0][0] - q0[0] - 0.03) < 1e-9
