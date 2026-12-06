"""E3: kinematyka, cele w rejonie, kinematyka odwrotna klasyki i brak ciągłości kodu kontrolnego."""
import importlib.util
import math
from pathlib import Path

import torch

spec = importlib.util.spec_from_file_location("E3", Path(__file__).resolve().parents[1] / "scripts" / "E3.py")
E3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E3)


def test_fk_and_targets_in_region():
    assert torch.allclose(E3.fk(torch.tensor([[math.pi / 2, 0.0]]), (0.0, 0.0)), torch.tensor([[0.0, 0.26]]), atol=1e-6)
    for cond in ("A0", "G1", "G2"):
        region, _, base = E3.COND[cond]
        p = E3.sample_targets(200, region, base, torch.Generator().manual_seed(0)) - torch.tensor(base)
        ang = torch.rad2deg(torch.atan2(p[:, 1], p[:, 0]))
        lo, hi = E3.REGION[region]
        assert ((ang >= lo) & (ang <= hi)).all() and ((p.norm(dim=1) >= E3.RMIN) & (p.norm(dim=1) <= E3.RMAX)).all()


def test_ik_reaches_target():
    base = (0.06, 0.0)
    q0, tg = E3.tasks3(50, "G2", torch.Generator().manual_seed(1))
    C = E3.ClassicIK(4.0, 0.2, E3.Arm(), base)
    q = C.ik(q0, tg)
    assert (E3.fk(q, base) - tg).norm(dim=1).max() < 1e-4


def test_scrambled_code_is_discontinuous():
    L = E3.Learner("R_pop_pom", 0)
    w = (E3.BOX[1] - E3.BOX[0]) / E3.NB
    x0 = E3.BOX[0] + 10.5 * w  # środek pola 10
    p = torch.tensor([[x0, 0.1], [x0 + 0.2 * w, 0.1], [x0 + 1.0 * w, 0.1]])
    c = L.code(p)
    assert torch.allclose(c[0], c[1])  # to samo pole → ten sam kod
    assert (c[0] - c[2]).abs().sum() > 0.5 * (E3.pop_code(p[:1]) - E3.pop_code(p[2:])).abs().sum()  # sąsiednie pole → kod daleki


def test_rff_code_smooth_like_population_but_global():
    """R_rff: 72 wejścia, podobieństwo kodów maleje z odległością jak w populacji (to samo jądro), ale cechy są globalne."""
    L = E3.Learner("R_rff", 0)
    gen = torch.Generator().manual_seed(3)
    p = torch.stack([E3.BOX[0] + 0.66 * torch.rand(400, generator=gen), E3.BOX[2] + 0.36 * torch.rand(400, generator=gen)], 1)
    for dist in (0.03, 0.15):
        q = p + dist * torch.nn.functional.normalize(torch.randn(400, 2, generator=gen), dim=1)
        k_rff = (L.code(p) * L.code(q)).sum(1).mean() / (L.code(p) ** 2).sum(1).mean()
        k_th = math.exp(-dist**2 / (4 * E3.SIGMA**2))  # jądro populacji o szerokości σ√2
        assert abs(k_rff - k_th) < 0.12, (dist, k_rff, k_th)
    assert (L.code(p).abs() > 0.5).float().mean() > 0.4  # większość cech aktywna wszędzie
    assert (E3.pop_code(p) > 0.5).float().mean() < 0.1  # komórki miejsca: aktywne nieliczne
