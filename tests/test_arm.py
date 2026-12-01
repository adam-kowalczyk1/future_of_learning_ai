import pytest
import torch

from src.eval.arm_eval import N_TEST
from src.eval.arm_eval import test_J as eval_J
from src.eval.controls import pid
from src.sim.arm import Arm, ArmParams

# wzmocnienia PID-oracle z Iteracji 2 (logs/iter02_arm.json); złote liczby z biegów sprzed migracji do src/
K_ORACLE = torch.tensor([5.254, 4.384, 22.34, 0.688, 0.383, 0.204])


def test_energy_conserved_without_friction_and_torque():
    arm = Arm(ArmParams(bv=0.0, tc=0.0))
    q, dq = torch.tensor([[1.0, 0.5]]), torch.zeros(1, 2)

    def energy(q, dq):
        c2 = torch.cos(q[:, 1])
        m11, m12, m22 = arm.A + 2 * arm.B * c2, arm.D - arm.p.ir + arm.B * c2, arm.D
        ke = 0.5 * (m11 * dq[:, 0] ** 2 + 2 * m12 * dq[:, 0] * dq[:, 1] + m22 * dq[:, 1] ** 2)
        return (ke + arm.G1 * torch.sin(q[:, 0]) + arm.G2 * torch.sin(q[:, 0] + q[:, 1])).item()

    e0 = energy(q, dq)
    for _ in range(5000):
        dq = dq + 1e-4 * arm.accel(q, dq, torch.zeros(1, 2))
        q = q + 1e-4 * dq
    assert abs(energy(q, dq) - e0) < 1e-3 * abs(e0)


@pytest.mark.parametrize("delay", [1, 5, 8])
def test_action_takes_effect_exactly_after_delay(delay):
    """Impuls w kroku 0: zapis obserwacji bez szumu musi być identyczny z biegiem bez impulsu aż do kroku `delay`."""
    arm = Arm(ArmParams(delay=delay, noise=0.0, T=20))
    q0, qt, g = torch.tensor([[1.0, 0.3]]), torch.tensor([[1.0, 0.3]]), torch.Generator().manual_seed(0)
    step = {"t": 0}

    def impulse(q, dq, qt_, buf):
        step["t"] += 1
        return torch.full((1, 2), 1.0 if step["t"] == 1 else 0.0)

    _, _, a = arm.rollout(lambda q, dq, qt_, buf: torch.zeros(1, 2), q0, qt, g)
    _, _, b = arm.rollout(impulse, q0, qt, g)
    same = [torch.equal(x[0], y[0]) for x, y in zip(a, b)]
    assert all(same[: delay + 1]) and not same[delay + 1]


def test_controller_sees_requested_history_window():
    arm = Arm(ArmParams(T=12))
    seen = []
    arm.rollout(lambda q, dq, qt, buf: (seen.append(buf.shape[1]), torch.zeros(2, 2))[1], torch.ones(2, 2), torch.ones(2, 2), torch.Generator().manual_seed(0), hist=10)
    assert set(seen) == {20}


def test_golden_pid_oracle_nominal_and_servo():
    rep = K_ORACLE.repeat(N_TEST, 1)
    arm = Arm()
    assert eval_J(arm, lambda: pid(rep, arm)) == (0.1391, 0.0242)
    servo = Arm(ArmParams(servo=True))
    assert eval_J(servo, lambda: pid(rep, servo)) == (0.1488, 0.0313)


def test_pid_integral_term_is_bounded():
    arm = Arm(ArmParams(T=50))
    K = torch.tensor([[0.0, 0.0, 60.0, 60.0, 0.0, 0.0]])
    us = []
    c = pid(K, arm)
    arm.rollout(lambda q, dq, qt, buf: (us.append(c(q, dq, qt, buf)), us[-1])[1], torch.tensor([[0.2, -1.8]]), torch.tensor([[2.9, 1.8]]), torch.Generator().manual_seed(0))
    assert max(u.abs().max().item() for u in us) <= arm.p.umax + 1e-6
