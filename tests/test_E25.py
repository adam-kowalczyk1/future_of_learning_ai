"""E25: w każdym świecie zderza się to, co powinno. Bez tego testu dwa klocki przenikały się w pierwszym biegu."""
import sys
from pathlib import Path

import mujoco
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "scripts"), str(Path(__file__).resolve().parents[1])]
import E25_ruch as U  # noqa: E402
import E25_swiaty as S  # noqa: E402


def test_klocki_stoja_jeden_na_drugim():
    w, _ = S.swiat("dwa klocki", 1.0, 5); m, d = w.m, w.d; j = m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, "klocek2")]
    d.qpos[w.bq : w.bq + 7], d.qpos[j : j + 7] = [0, -0.2, 0.05, 1, 0, 0, 0], [0.002, -0.2, 0.015, 1, 0, 0, 0]; mujoco.mj_step(m, d, 1000)
    assert abs(d.qpos[w.bq + 2] - 0.045) < 1e-3


def test_szczeki_nie_wchodza_w_stol_szafke_ani_przedmioty():
    for co, xy in (("box", (0.08, -0.2)), ("szuflada", (0.08, -0.19)), ("dwa klocki", (0.0, -0.2))):  # cel 0,5 cm nad stołem: w wolne miejsce, w dach szafki, w drugi klocek
        w, _ = S.swiat(co, 1.0, 5); w.m.geom_conaffinity[mujoco.mj_name2id(w.m, mujoco.mjtObj.mjOBJ_GEOM, "stol")] = 4
        w.reset(np.array([-0.08, -0.2, 0.0])); q = U.ik(w, np.array([*xy, 0.1, 0, 0, 0.0]), S.PP.HOME); q2 = U.ik(w, np.array([*xy, -0.02 if co == "box" else 0.005, 0, 0, 0.0]), q)
        for a, b in ((S.PP.HOME, q), (q, q2)):
            for t in np.linspace(0, 1, 500):
                w.d.ctrl[:6] = a + t * (b - a); mujoco.mj_step(w.m, w.d)
        z = (w.d.xpos[w.jaw] + w.d.xmat[w.jaw].reshape(3, 3) @ U.SRODEK)[2]
        assert z > {"box": -0.004, "szuflada": 0.034, "dwa klocki": 0.026}[co], (co, z)
        assert any({int(c.geom1), int(c.geom2)} and w.m.geom_contype[[c.geom1, c.geom2]].max() == 4 for c in w.d.contact), co


def test_pokretlo_tylko_sie_obraca():
    w, _ = S.swiat("pokretlo", 0.0, 5); st = np.array([0.02, -0.2, 0.4]); w.reset(st); w.pchnij(np.pi / 2, 0.025, 0.06, przed=st); e = w.stan() - st
    assert np.hypot(*e[:2]) < 1e-3 and abs(np.degrees(e[2])) > 20 and w.przechyl() < 2


def test_kula_staje():
    w, _ = S.swiat("pilka", 0.0, 5); w.reset(np.array([0.0, -0.2, 0.0])); w.d.qvel[w.bv] = 0.08; w.d.qvel[w.bv + 4] = 4.0; mujoco.mj_step(w.m, w.d, 1500)
    assert np.abs(w.d.qvel[w.bv : w.bv + 2]).max() < 2e-3 and 0.005 < w.stan()[0] < 0.06
