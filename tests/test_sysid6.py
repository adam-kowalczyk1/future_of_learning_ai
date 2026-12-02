import numpy as np
import torch

from src.learning.sysid6 import WithFF, identify6
from src.sim.so100 import So100Params, So100Torque


def test_identify6_recovers_drive_parameters_gravity_and_delay_without_noise():
    arm = So100Torque(So100Params(delay=4, noise=0.0, T=200))
    gen = torch.Generator().manual_seed(0)
    q0, qt = arm.tasks(6, gen)
    rec = arm.rollout(arm.explore_ctrl(6, gen), q0, qt, gen, noise=0.15)[2]
    ident, info = identify6(rec, arm.p)
    assert info["delay"] == 4
    assert np.allclose(info["wirnik"], 0.1, atol=0.02)  # bezwładność wirnika 0,1 w każdym stawie
    q = arm.tasks(20, torch.Generator().manual_seed(1))[1]
    assert (ident.gravity_ff(q) - arm.gravity_ff(q)).abs().max() < 0.03  # moment znormalizowany limitem 3,5 N·m
    # zidentyfikowany model działa jako symulator: ten sam PD + własna kompensacja daje zbliżony błąd w obu
    K = torch.zeros(4, 6)
    ctrl = lambda q_, dq, qt_, buf: 2.0 * (qt_ - q_) - 0.4 * dq
    a0, at = arm.tasks(4, torch.Generator().manual_seed(2))
    Ja = WithFF(arm, arm.gravity_ff).rollout(ctrl, a0, at, torch.Generator().manual_seed(3))[0]
    Ji = WithFF(ident, ident.gravity_ff).rollout(ctrl, a0, at, torch.Generator().manual_seed(3))[0]
    assert torch.isfinite(Ji).all() and (Ja - Ji).abs().max() < 0.03 and K.sum() == 0


def test_identify6_with_com_parameters_absorbs_unknown_payload():
    """Ładunek o nieznanej masie i środku masy: bez parametrów środka masy kompensacja jest błędna, z nimi — dokładna."""
    arm = So100Torque(So100Params(delay=5, noise=0.0, T=200))
    b = arm.m.body("Fixed_Jaw").id
    arm.m.body_mass[b] *= 2.5
    arm.m.body_ipos[b] += np.array([0.03, 0.0, 0.0])
    gen = torch.Generator().manual_seed(0)
    q0, qt = arm.tasks(8, gen)
    rec = arm.rollout(arm.explore_ctrl(8, gen), q0, qt, gen, noise=0.15)[2]
    q = arm.tasks(20, torch.Generator().manual_seed(1))[1]
    err = {}
    for com in (False, True):
        ident, info = identify6(rec, arm.p, com=com)
        err[com] = float((ident.gravity_ff(q) - arm.gravity_ff(q)).abs().mean())
        assert info["delay"] == 5
    assert err[True] < 0.005 and err[True] < err[False] / 3


def test_identify6_residual_basis_absorbs_joint_springs():
    """Sprężystość w stawach (efekt spoza równań bryłowych): z bazą resztową moment statyczny jest odtwarzany dokładnie."""
    import mujoco

    arm = So100Torque(So100Params(delay=5, noise=0.0, T=200))
    for j in (1, 2):
        arm.m.jnt_stiffness[j] = 0.3
        arm.m.qpos_spring[j] = arm.m.jnt_range[j].mean()
    gen = torch.Generator().manual_seed(0)
    q0, qt = arm.tasks(8, gen)
    rec = arm.rollout(arm.explore_ctrl(8, gen), q0, qt, gen, noise=0.15)[2]
    q = arm.tasks(20, torch.Generator().manual_seed(1))[1]
    d, true = mujoco.MjData(arm.m), []
    for x in q.double().numpy():
        d.qpos[:], d.qvel[:] = x, 0
        mujoco.mj_forward(arm.m, d)
        true.append((d.qfrc_bias - d.qfrc_passive) / arm.TAU_MAX)
    true = torch.tensor(np.stack(true), dtype=torch.float32)
    err = {r: float((identify6(rec, arm.p, com=True, resid=r)[0].static_ff(q) - true).abs().mean()) for r in (False, True)}
    assert err[True] < 0.005 and err[True] < err[False] / 3
