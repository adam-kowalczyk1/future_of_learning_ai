import pytest
import torch

from src.eval.arm_eval import test_J as eval_J
from src.learning.world_model import fit_model, macs, mlp, policy_ctrl, to_data, train_wm
from src.sim.arm import Arm, ArmParams, tasks


def test_to_data_pairs_consecutive_observations():
    arm, g = Arm(ArmParams(T=10)), torch.Generator().manual_seed(0)
    q0, qt = tasks(3, g)
    _, _, rec = arm.rollout(lambda q, dq, qt_, buf: torch.zeros(3, 2), q0, qt, g)
    D = to_data(rec)
    assert D["q"].shape == (27, 2) and D["buf"].shape == (27, 10) and D["y"].shape == (27, 4)
    assert torch.allclose(D["y"][:3, :2], rec[1][0] - rec[0][0])


def test_fit_model_learns_real_dynamics():
    arm, g = Arm(ArmParams(T=100)), torch.Generator().manual_seed(0)
    torch.manual_seed(0)
    q0, qt = tasks(20, g)
    _, _, rec = arm.rollout(lambda q, dq, qt_, buf: 0.5 * torch.randn(20, 2, generator=g), q0, qt, g)
    D, model = to_data(rec), mlp(8 + 10, 128, 4)
    _, loss = fit_model(model, D, g, arm.p.umax, steps=400)
    assert loss < 0.3  # cel znormalizowany do wariancji 1: model musi wyjaśniać większość zmienności


def test_macs_formula():
    assert macs(5) == (5632, 19200) and macs(10) == (6272, 20480)


@pytest.mark.slow
def test_golden_world_model_seed0_first_round():
    """Złota liczba sprzed migracji: seed 0 po 10 epizodach J = 0,1069 (logs/iter02_arm.json)."""
    arm, out = Arm(), []
    train_wm(arm, 0, rounds=1, on_round=lambda r, pi, ml: out.append(eval_J(arm, lambda: policy_ctrl(pi, arm.p.umax))))
    assert out[0][0] == pytest.approx(0.1069, abs=2e-4)
