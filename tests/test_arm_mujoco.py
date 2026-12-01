import numpy as np
import pytest
import torch

mujoco = pytest.importorskip("mujoco")

from src.eval.arm_eval import N_TEST
from src.eval.arm_eval import test_J as eval_J
from src.eval.controls import pid
from src.sim.arm import Arm, ArmParams, tasks
from src.sim.arm_mujoco import MujocoArm, _mjcf


def test_gravity_and_inertia_match_analytic_model():
    """Niezależna kontrola równań ruchu: MuJoCo liczy tę samą grawitację i macierz bezwładności co src/sim/arm.py."""
    p = ArmParams()
    a, m = Arm(p), mujoco.MjModel.from_xml_string(_mjcf(p, 1))
    d = mujoco.MjData(m)
    for q in ([0.3, 0.5], [1.2, -0.7], [2.5, 1.0]):
        d.qpos[:], d.qvel[:] = q, 0
        mujoco.mj_forward(m, d)
        assert np.allclose(d.qfrc_bias, a.gravity(torch.tensor([q]))[0].numpy(), atol=1e-5)
        M = np.zeros((2, 2))
        mujoco.mj_fullM(m, d, M)
        c2 = np.cos(q[1])
        assert np.allclose(M, [[a.A + 2 * a.B * c2, a.D - p.ir + a.B * c2], [a.D - p.ir + a.B * c2, a.D]], atol=1e-6)


def test_trajectories_agree_without_dry_friction():
    pf = ArmParams(tc=0.0, noise=0.0, T=100)
    q0, qt = tasks(4, torch.Generator().manual_seed(0))

    def ctrl(q, dq, qt_, buf):
        return 0.6 * torch.sin(torch.arange(4.0)[:, None] + torch.tensor([[0.3, 0.7]]))

    _, _, r1 = Arm(pf).rollout(ctrl, q0, qt, torch.Generator().manual_seed(1))
    _, _, r2 = MujocoArm(pf).rollout(ctrl, q0, qt, torch.Generator().manual_seed(1))
    assert max((x[0] - y[0]).abs().max().item() for x, y in zip(r1, r2)) < 0.03  # 1 s ruchu o zakresie ~2,3 rad


def test_chunking_does_not_change_results():
    p = ArmParams(T=30)
    q0, qt = tasks(7, torch.Generator().manual_seed(0))
    K = torch.tensor([5.254, 4.384, 22.34, 0.688, 0.383, 0.204]).repeat(7, 1)
    a, b = MujocoArm(p, chunk=512), MujocoArm(p, chunk=3)
    Ja, _, _ = a.rollout(pid(K, a), q0, qt, torch.Generator().manual_seed(2))
    Jb, _, _ = b.rollout(pid(K, b), q0, qt, torch.Generator().manual_seed(2))
    assert torch.allclose(Ja, Jb, atol=1e-6)


def test_golden_pid_oracle_transfer_to_mujoco():
    """Wzmocnienia PID-oracle strojone we własnym symulatorze: J = 0,1391 tam, 0,1410 w MuJoCo."""
    arm = MujocoArm()
    K = torch.tensor([5.254, 4.384, 22.34, 0.688, 0.383, 0.204]).repeat(N_TEST, 1)
    assert eval_J(arm, lambda: pid(K, arm)) == (0.141, 0.0261)
