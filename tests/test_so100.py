from pathlib import Path

import pytest
import torch

pytest.importorskip("mujoco")
from src.eval.controls_nd import direct, pid_nd, sample_K_nd
from src.eval.controls_nd import test_J_nd as eval_J
from src.sim.so100 import XML, So100, So100Params

pytestmark = pytest.mark.skipif(not Path(XML).exists(), reason="wymaga pobranego modelu SO-ARM100 (data/dl_menagerie)")


def test_tasks_inside_joint_ranges():
    arm = So100()
    q0, qt = arm.tasks(200, torch.Generator().manual_seed(0))
    rng = torch.tensor(arm.m.jnt_range, dtype=torch.float32)
    assert q0.shape == (200, 6) and (q0 >= rng[:, 0]).all() and (qt <= rng[:, 1]).all()


def test_whole_command_is_delayed():
    """Przed dotarciem pierwszej komendy serwo trzyma pozycję startową: ruch < 0,01 rad przez `delay` kroków."""
    arm = So100(So100Params(delay=5, noise=0.0, T=30))
    q0, qt = arm.tasks(3, torch.Generator().manual_seed(0))
    _, _, rec = arm.rollout(direct(arm), q0, qt, torch.Generator().manual_seed(1))
    moved = [(r[0] - rec[0][0]).abs().max().item() for r in rec]
    assert max(moved[:6]) < 0.01 and moved[20] > 0.1


def test_thread_count_does_not_change_results():
    q0, qt = So100().tasks(5, torch.Generator().manual_seed(0))
    K = sample_K_nd(5, 6, torch.Generator().manual_seed(1))
    outs = []
    for th in (1, 8):
        arm = So100(So100Params(T=40), threads=th)
        outs.append(arm.rollout(pid_nd(K, arm), q0, qt, torch.Generator().manual_seed(2))[0])
    assert torch.equal(outs[0], outs[1])


def test_pid_nd_output_bounded_by_integral_clamp():
    arm = So100(So100Params(T=5))
    K = torch.zeros(2, 3, 6)
    K[:, 1] = 30.0
    c = pid_nd(K, arm)
    for _ in range(200):
        u = c(torch.zeros(2, 6), torch.zeros(2, 6), torch.full((2, 6), 3.0), None)
    assert u.abs().max() <= arm.p.umax + 1e-6


def test_golden_direct_baseline():
    arm = So100()
    assert eval_J(arm, lambda: direct(arm)) == (0.1038, 0.0031)


def test_record_holds_absolute_commands_consistent_with_delay():
    """Zapis dla modelu świata: historia komend bezwzględnych zaczyna się od pozycji startowej, a wysłana komenda = cel."""
    arm = So100(So100Params(noise=0.0, T=8))
    q0, qt = arm.tasks(2, torch.Generator().manual_seed(0))
    _, _, rec = arm.rollout(direct(arm), q0, qt, torch.Generator().manual_seed(1), hist=10)
    assert torch.allclose(rec[0][2], q0.repeat(1, 10), atol=1e-6) and torch.allclose(rec[0][3], qt, atol=1e-6)
    assert torch.allclose(rec[3][2][:, -18:], qt.repeat(1, 3), atol=1e-6) and torch.allclose(rec[3][2][:, :42], q0.repeat(1, 7), atol=1e-6)


def test_torque_variant_has_motors_and_zero_torque_falls():
    from src.sim.so100 import So100Torque

    arm = So100Torque(So100Params(noise=0.0, T=150))
    assert arm.m.nu == 6 and (arm.m.actuator_biastype == 0).all() and tuple(arm.m.actuator_ctrlrange[0]) == (-3.5, 3.5)
    q0, _ = arm.tasks(4, torch.Generator().manual_seed(0))
    J0, _, rec = arm.rollout(direct(arm), q0, q0.clone(), torch.Generator().manual_seed(1))
    assert J0.mean() > 0.05 and rec[0][2].abs().max() == 0  # bez momentu ramię opada; historia akcji startuje od zer
    ff = arm.gravity_ff(q0)
    Jh, _, _ = arm.rollout(lambda q, dq, qt_, buf: ff, q0, q0.clone(), torch.Generator().manual_seed(1))
    assert Jh.mean() < 0.2 * J0.mean()  # sam moment grawitacji z prawdziwego modelu prawie utrzymuje pozycję
