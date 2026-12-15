"""E19: geometria naruszeń, te same konfiguracje i wspólny planista dla ramion, zamrożone wagi, planista radzi sobie z ograniczeniami przy dokładnym modelu."""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import E19 as P  # noqa: E402


def test_naruszenie_zgodne_z_rastrem():
    rng = np.random.default_rng(0)
    g = np.stack(np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 41)), -1).reshape(-1, 2) * P.HALF
    box = (-0.015, 0.015, -0.21, -0.18)
    cel = P.Cel(np.array([0, -0.2, 0.0]), np.zeros(2), 10, zakazane=(box,))
    st = np.column_stack([rng.uniform(-0.07, 0.07, 400), rng.uniform(-0.26, -0.13, 400), rng.uniform(-3, 3, 400)])
    zgodne = 0
    for s, z in zip(st, cel.narusza(st)):
        R = np.array([[np.cos(s[2]), -np.sin(s[2])], [np.sin(s[2]), np.cos(s[2])]])
        q = g @ R.T + s[:2]
        zgodne += bool(((q[:, 0] >= box[0]) & (q[:, 0] <= box[1]) & (q[:, 1] >= box[2]) & (q[:, 1] <= box[3])).any()) == bool(z)
    assert zgodne >= 396  # różnice tylko na krawędzi siatki
    assert P.Cel(np.array([0, -0.2, 0.0]), np.zeros(2), 10, promien=0.03).narusza(np.array([[0.029, -0.2, 0], [0.031, -0.2, 0]])).tolist() == [False, True]


def test_start_i_cel_poza_strefa_a_przejscie_wymaga_obrotu():
    for i in range(200):
        for z in P.ZADANIA:
            c = P.zadanie(z, np.random.default_rng(i))
            assert not c.narusza(c.start) and not c.gotowe(c.start)
            assert np.array_equal(c.start, P.zadanie(z, np.random.default_rng(i)).start)
    c = P.zadanie("przejscie", np.random.default_rng(0))
    y = (c.zakazane[0][3] + c.zakazane[1][2]) / 2
    assert not c.narusza(np.array([0, y, 0.0])) and c.narusza(np.array([0, y, np.pi / 2]))


class Dokladny(P.Wzor):
    """Świat zabawka = model: skutek dokładnie według wzoru."""


def test_planista_omija_przeszkode_w_swiecie_zabawce():
    w, m, ok = P.swiat(0, 1), Dokladny(500.0), 0
    for i in range(6):
        c, rng = P.zadanie("przeszkoda", np.random.default_rng(i)), np.random.default_rng(i)
        st, zle = c.start.copy(), False
        for _ in range(12):
            if c.gotowe(st, 0.8) or zle:
                break
            A, J = P.planuj(m, w, c, st, rng, 4)
            a = A[int(np.argmin(J)), 0]
            nx = P.E9.nastepny(st, a[0], m(st[None], *a[:, None])[0])
            zle = bool(c.narusza(st + np.linspace(0, 1, 20)[:, None] * (nx - st)).any())
            st = nx
        ok += bool(c.gotowe(st) and not zle)
    assert ok >= 5


def test_proba_nie_zmienia_wag_i_zaczyna_bez_kontekstu():
    M = P.T.Kon(1, 1e-3, "ORACLE")
    w0 = [p.detach().clone() for p in M.parametry]
    s, w = P.Siec(M, "odkryty"), P.swiat(0, 1)
    s.reset()
    assert (M.z == 0).all()
    P.proba("ODK1000", s, w, P.zadanie("obrot", np.random.default_rng(0)), np.random.default_rng(0), 2)
    assert len(s.hx) > 0 and all(torch.equal(a, b) for a, b in zip(w0, M.parametry))
    s.reset()
    assert (M.z == 0).all() and s.hx == []
