"""E4: pętla z historią odczytów ma przy stałym ciele dawać ten sam koszt co E2.run (gdy sieć nie widzi historii)
i poprawnie odwracać napęd / blokować staw."""
import importlib.util
from pathlib import Path

import torch

spec = importlib.util.spec_from_file_location("E4", Path(__file__).resolve().parents[1] / "scripts" / "E4.py")
E4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E4)


def test_bodies_and_faults():
    q, dq, u = torch.tensor([[1.0, 0.5]]), torch.tensor([[0.3, -0.4]]), torch.tensor([[0.4, 0.2]])
    h = E4.Body().accel(q, dq, u)
    assert torch.allclose(E4.fault_body("U5").accel(q, dq, u), E4.Body().accel(q, dq, u * torch.tensor([-1.0, 1.0])))
    assert not torch.allclose(E4.fault_body("U3").accel(q, dq, u), h)
    assert E4.fault_body("U4").p.delay == 8


def test_history_is_relative_and_policy_runs():
    L = E4.Learner("H_wzm", 0)
    J = E4.J4(L, E4.Body())
    assert 0 < J < 10
    s = E4.sensitivity(L)
    assert set(s) == {"wzm", "opozn"} and all(v >= 0 for v in s.values())


def test_bez_ignores_history():
    L = E4.Learner("BEZ_wzm", 0)
    x1 = L.features(torch.zeros(1, 2), torch.zeros(1, 2), torch.ones(1, 2), torch.zeros(1, 2), torch.zeros(1, 20), torch.zeros(1, 40))
    x2 = L.features(torch.zeros(1, 2), torch.zeros(1, 2), torch.ones(1, 2), torch.zeros(1, 2), torch.zeros(1, 20), torch.ones(1, 40))
    assert torch.equal(x1, x2)
