"""E1: pętla z celem ruchomym ma być wierna Arm.rollout, a usterki mają działać tak, jak opisano."""
import importlib.util
from pathlib import Path

import torch

from src.sim.arm import Arm, ArmParams, tasks

spec = importlib.util.spec_from_file_location("E1", Path(__file__).resolve().parents[1] / "scripts" / "E1.py")
E1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E1)


def test_rollout_matches_arm_rollout_for_static_target():
    arm, (q0, qt) = Arm(ArmParams(T=60)), tasks(4, torch.Generator().manual_seed(0))
    K = torch.tensor([3.0, 2.0])
    J_ref = arm.rollout(lambda q, dq, t, b: K * (t - q) - 0.2 * dq, q0, qt, torch.Generator().manual_seed(1), hist=E1.HIST)[0]
    J, rec = E1.rollout(arm, lambda q, dq, t, dt_, b: K * (t - q) - 0.2 * dq, q0, E1.E2.static_target(qt), torch.Generator().manual_seed(1))
    assert torch.allclose(J, J_ref, atol=1e-6) and len(rec) == 60


def test_faults():
    q, dq, u = torch.tensor([[1.0, 0.5]]), torch.tensor([[0.3, -0.4]]), torch.tensor([[0.1, 0.1]])
    healthy = Arm().accel(q, dq, u)
    assert torch.allclose(E1.FaultArm(None).accel(q, dq, u), healthy)
    assert torch.allclose(E1.FaultArm("U6").accel(q, dq, u), Arm().accel(q, dq, torch.zeros(1, 2)))  # |u| < martwa strefa
    assert not torch.allclose(E1.FaultArm("U1").accel(q, dq, u), healthy)
    arm = E1.FaultArm("U2", ArmParams(T=80))
    q0, qt = tasks(3, torch.Generator().manual_seed(2))
    _, rec = E1.rollout(arm, lambda q, dq, t, dt_, b: 3 * (t - q), q0, E1.E2.static_target(qt), torch.Generator().manual_seed(3))
    assert (rec[-1][0][:, 1] - q0[:, 1]).abs().max() < 0.02  # staw 2 stoi (tylko szum czujnika)


def test_identify_act_recovers_fault_structure():
    """L4p: z dwóch epizodów ruchu po usterce identyfikacja napędu odzyskuje wzmocnienie (U1), martwą strefę (U6), blokadę (U2)."""
    def data(fault):
        gen = torch.Generator().manual_seed(5)
        q0, qt = tasks(2, gen)
        kp = 1 + 5 * torch.rand(2, 2, generator=gen)
        _, rec = E1.rollout(E1.FaultArm(fault), lambda q, dq, t, dt_, b: kp * (t - q) - 0.2 * dq, q0, E1.E2.static_target(qt), gen, act_noise=0.15)
        return rec

    _, i1 = E1.identify_act(data("U1"))
    assert abs(i1["k"][0] - 0.5) < 0.1 and abs(i1["k"][1] - 1.0) < 0.15 and not i1["zablokowany_2"]
    _, i6 = E1.identify_act(data("U6"))
    assert all(abs(z - E1.DB) <= 0.05 for z in i6["dz"])
    m2, i2 = E1.identify_act(data("U2"))
    assert i2["zablokowany_2"] and abs(i2["k"][0] - 1.0) < 0.15
    assert torch.equal(m2.inverse(torch.tensor([[0.3, 0.4]]))[:, 1], torch.zeros(1))
