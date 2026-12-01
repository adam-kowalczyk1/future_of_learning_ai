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


def test_model_arm_with_zero_model_keeps_state_and_matches_metric():
    """Model przewidujący zerową zmianę: stan stoi, więc J = średni |q0 - q*|, a regulator widzi okno `hist` akcji."""
    from src.learning.world_model import ModelArm

    zero = mlp(8 + 20, 8, 4)
    for prm in zero.parameters():
        torch.nn.init.zeros_(prm)
    marm = ModelArm({"model": zero, "ostd": torch.ones(4), "hist": 10}, ArmParams(T=20))
    q0, qt = tasks(6, torch.Generator().manual_seed(0))
    seen = []
    J, fin, _ = marm.rollout(lambda q, dq, qt_, buf: (seen.append(buf.shape[1]), torch.ones(6, 2))[1], q0, qt)
    assert torch.allclose(J, (q0 - qt).abs().mean(1), atol=1e-6) and torch.allclose(fin, J * 20 / 50, atol=1e-6) and set(seen) == {20}


def test_learned_gravity_ff_recovers_affine_model_solution():
    """Na modelu afinicznym w u (Δdq = a(q) + B·u) człon wyprzedzający musi dać u* = -B⁻¹·a dokładnie."""
    from src.learning.world_model import learned_gravity_ff

    Bm, hist, umax = torch.tensor([[0.8, 0.1], [0.2, 0.5]]), 3, 1.5

    class Affine(torch.nn.Module):
        def forward(self, f):  # f = [sin q, cos q, dq/5, buf/umax (hist*2), u/umax]
            a = torch.stack([0.3 * f[:, 2], -0.2 * f[:, 3]], 1)  # a(q) zależne od cos q
            u = f[:, -2:] * umax
            return torch.cat([torch.zeros(len(f), 2), a + u @ Bm.T], 1)

    ff = learned_gravity_ff({"model": Affine(), "ostd": torch.ones(4), "hist": hist}, umax)
    qt = torch.tensor([[0.4, -0.7], [1.9, 0.3]])
    a = torch.stack([0.3 * torch.cos(qt[:, 0]), -0.2 * torch.cos(qt[:, 1])], 1)
    assert torch.allclose(ff(qt), -torch.linalg.solve(Bm, a.T).T, atol=1e-4)
    assert ff(qt) is ff(qt)  # liczone raz na cel
