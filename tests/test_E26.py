"""E26: geometria dotyku, reguła bez nauki i to, że model w ogóle umie się nauczyć prostego pchnięcia."""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "scripts"), str(Path(__file__).resolve().parents[1])]
import E26_dane as D  # noqa: E402
from src.learning import ruch_swiata as M  # noqa: E402


def _pchniecie(dy=0.0, yaw=0.0):
    rob = D.Robot("box", (0.03, 0.015, 0.015)); rob.poloz(st=np.array([0.0, -0.2, yaw])); z = [0.06, 0.015, 0.015, 0.015, 0.015, 0.08]
    return rob.wykonaj(np.array([[x, dy, z_, 0, 0, 0] for x, z_ in zip((-0.06, -0.06, -0.03, 0, 0.03, 0.03), z)])), rob.jaw


def test_obrot_i_normalne():
    R = M.obrot(torch.tensor([[0, 0, np.pi / 2]], dtype=torch.float32))[0]; assert torch.allclose(R @ torch.tensor([1.0, 0, 0]), torch.tensor([0, 1.0, 0]), atol=1e-5)
    for ks, h in (("box", (0.02, 0.015, 0.03)), ("walec", (0.02, 0.02, 0.03))):
        P, N, _ = D.powierzchnia(ks, h); assert np.allclose(np.linalg.norm(N, axis=1), 1) and ((P * N).sum(1) > 0).all()


def test_regula_przewiduje_proste_pchniecie():
    z, jaw = _pchniecie(); X = D.paczka([z], jaw); C, _ = M.rozwin(M.Regula(), X["c"][:, 0], X["R"][:, 0], X["P"], X["N"], X["kt"], X["G"], X["jaw"])
    assert np.linalg.norm(z["c"][-1] - z["c"][0]) > 0.04 and np.linalg.norm(C[0, -1].numpy() - z["c"][-1]) < 0.015


def test_model_uczy_sie_pchniecia():
    L = [_pchniecie(dy, y)[0] for dy in (-0.008, 0, 0.008) for y in (0, 0.5, 1.0)]; jaw = _pchniecie()[1]; X = D.paczka(L, jaw); m, _ = M.ucz(X, 0, kroki=400)
    with torch.no_grad():
        C, _ = M.rozwin(m, X["c"][:, 0], X["R"][:, 0], X["P"], X["N"], X["kt"], X["G"], X["jaw"])
    e = (C[:, -1] - X["c"][:, -1]).norm(dim=-1).mean(); assert e < 0.4 * (X["c"][:, 0] - X["c"][:, -1]).norm(dim=-1).mean()


def test_model_skladany_dodaje_dotyki():
    """M1: ruch od dwóch dotyków = suma ruchów od każdego z osobna (ponad to, co robi sama bryła)."""
    from src.learning.ruch_skladany import Suma
    z, jaw = _pchniecie(); X = D.paczka([z], jaw); torch.manual_seed(0); m = Suma(h=32, hb=16, ile=192).eval(); t = 45; st = (X["c"][:, t], X["R"][:, t], torch.zeros(1, 3), torch.eye(3)[None], X["P"], X["N"], X["kt"]); G0, G1 = X["G"][:, t], X["G"][:, t + 1]; J = X["jaw"][0, :, 0] > 0.5; daleko = torch.tensor([0.0, 0.0, 5.0])
    f = lambda a, b: m(*st, torch.where((J & a | ~J & b)[:, None], G0, G0 + daleko), torch.where((J & a | ~J & b)[:, None], G1, G1 + daleko), X["jaw"])[0] - st[0]; T, F = torch.ones_like(J), torch.zeros_like(J)
    with torch.no_grad():
        assert torch.allclose(f(T, T) - f(F, F), f(T, F) + f(F, T) - 2 * f(F, F), atol=1e-6)
