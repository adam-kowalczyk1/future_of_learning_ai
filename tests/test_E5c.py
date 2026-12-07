"""E5c: przewidywanie klasyczne z klipu, interpolacja planu, równa wielkość planisty i jednego modelu, opóźnienie planu."""
import importlib.util
from pathlib import Path

import torch

spec = importlib.util.spec_from_file_location("E5c", Path(__file__).resolve().parents[1] / "scripts" / "E5c.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
B = E.E5b.BodyC1()


def test_klas_exact_on_quadratic_motion_and_reference_interpolates():
    a, b, c = torch.tensor([[1.0, 0.5]]), torch.tensor([[0.3, -0.2]]), torch.tensor([[0.1, 0.4]])
    tgt = lambda t: (a + b * t * 0.01 + c * (t * 0.01) ** 2, None)
    W = E.Klas(4).plan(None, None, E.clip(tgt, 300), 100, 5)
    want = torch.stack([tgt(300 + k)[0] for k in E.knot_times(4, 100, 5)], 1)
    assert torch.allclose(W, want, atol=1e-4)
    qr, vr = E.reference(W, 5 + 100 / 6, 100, 5)  # połowa pierwszego odcinka
    assert torch.allclose(qr, (W[:, 0] + W[:, 1]) / 2, atol=1e-5) and torch.allclose(vr, (W[:, 1] - W[:, 0]) / (100 / 3 * 0.01), atol=1e-4)


def test_one_model_same_size_as_planner():
    for K in E.KS:
        assert E.n_params(E.make("UCZ", B, K, 0, 100)) == E.n_params(E.make("JEDEN", B, K, 0, 100))


def test_plan_reaches_motor_after_delay_and_zero_before():
    q0, tgt = E.tasks_c(B, 2, 1)
    seen = []

    class Spy(E.Klas):
        def plan(s, q, dq, c, M, d):
            seen.append(c[:, 0].clone())
            return super().plan(q, dq, c, M, d)

    ex = (10.0, 0.5, B.gravity(), B.umax)
    torques = []
    plant = B.plant(B.world(5))

    def p(q, dq, u):
        torques.append(u.clone())
        return plant(q, dq, u)

    with torch.no_grad():
        E.rollout(Spy(2), p, q0, torch.zeros_like(q0), tgt, 30, 5, 20, ex)
    assert len(seen) == 2 and all(torques[t].abs().sum() == 0 for t in range(5)) and torques[5].abs().sum() > 0
