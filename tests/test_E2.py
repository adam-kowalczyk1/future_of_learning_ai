"""E2: pętla symulacji w scripts/E2.py ma być wierna src/sim/arm.py, a położenie prawa sterowania znikać przy d = 0."""
import importlib.util
from pathlib import Path

import torch

from src.eval import arm_eval
from src.sim.arm import Arm, ArmParams

spec = importlib.util.spec_from_file_location("E2", Path(__file__).resolve().parents[1] / "scripts" / "E2.py")
E2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E2)


def test_nn_za_matches_arm_rollout():
    L, arm = E2.make("NN", 0), Arm(ArmParams(delay=5))
    q0, qt = arm_eval.test_tasks()
    z = torch.zeros(30, 2)

    def ctrl(q, dq, t, buf):
        with torch.no_grad():
            return E2.UMAX * L.plan(q, dq, t, z, buf / E2.UMAX)

    J_ref = arm.rollout(ctrl, q0, qt, torch.Generator().manual_seed(arm_eval.NOISE_SEED), hist=E2.HIST)[0]
    J = E2.J_of(L, arm, E2.static_tasks())
    assert torch.allclose(J, J_ref, atol=1e-5), (J - J_ref).abs().max()


def test_side_irrelevant_without_delay():
    arm = Arm(ArmParams(delay=0))
    for a, b in (("PD_za", "PD_przed"), ("PARA_za", "PARA_przed")):
        La, Lb = E2.make(a, 1), E2.make(b, 1)
        Lb.load_state_dict(La.state_dict())
        assert torch.allclose(E2.J_of(La, arm, E2.moving_tasks()), E2.J_of(Lb, arm, E2.moving_tasks()), atol=1e-6)


def test_side_matters_with_delay():
    arm = Arm(ArmParams(delay=8))
    La, Lb = E2.make("PD_za", 1), E2.make("PD_przed", 1)
    Lb.load_state_dict(La.state_dict())
    assert (E2.J_of(La, arm, E2.static_tasks()) - E2.J_of(Lb, arm, E2.static_tasks())).abs().max() > 1e-3


def test_trials_after():
    assert E2.trials_after([0.1, 0.1, 0.1, 0.1], 0.2) == 0
    assert E2.trials_after([0.5, 0.1, 0.1, 0.1], 0.2) == 1
    assert E2.trials_after([0.5, 0.1, 0.5, 0.1, 0.1], 0.2) is None
