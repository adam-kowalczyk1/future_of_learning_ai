import torch

from src.eval.controls import pid
from src.learning.sysid import IdentModel, explore, identify, true_theta
from src.learning.world_model import feat_m, to_data
from src.sim.arm import Arm, ArmParams, tasks


def _explore(arm, n, seed):
    return explore(arm, n, torch.Generator().manual_seed(seed))


def test_identify_recovers_parameters_and_delay_without_sensor_noise():
    for delay in (3, 5, 8):
        arm = Arm(ArmParams(delay=delay, noise=0.0))
        ident, info = identify(_explore(arm, 10, 0), arm.p)
        assert info["delay"] == delay
        for k, v in true_theta(arm).items():
            assert abs(info["theta"][k] - v) <= 0.1 * abs(v) + 2e-3, (delay, k, info["theta"][k], v)
        q = torch.tensor([[1.0, 0.5], [2.0, -1.0]])
        assert (ident.gravity(q) - arm.gravity(q)).abs().max() < 0.02


def test_identified_arm_is_a_working_simulator():
    arm = Arm(ArmParams())
    ident, _ = identify(_explore(arm, 10, 1), arm.p)
    gen = torch.Generator().manual_seed(5)
    q0, qt = tasks(4, gen)
    K = torch.tensor([[4.0, 4.0, 0.0, 0.0, 0.2, 0.2]]).repeat(4, 1)
    Ja = arm.rollout(pid(K, arm, arm.gravity), q0, qt, torch.Generator().manual_seed(6))[0]
    Ji = ident.rollout(pid(K, ident, ident.gravity), q0, qt, torch.Generator().manual_seed(6))[0]
    assert torch.isfinite(Ji).all() and (Ja - Ji).abs().max() < 0.03  # ten sam regulator daje zbliżony błąd w obu


def test_ident_model_reproduces_the_plant_step_for_step():
    """Opakowanie prawdziwego ramienia w interfejs modelu świata daje dokładnie te same przejścia co Arm.rollout (bez szumu)."""
    arm = Arm(ArmParams(delay=5, noise=0.0))
    D = to_data(explore(arm, 3, torch.Generator().manual_seed(2), hist=10))
    pred = IdentModel(arm, 10)(feat_m(D["q"], D["dq"], D["buf"], D["u"], arm.p.umax))
    assert torch.allclose(pred, D["y"], atol=2e-4)
