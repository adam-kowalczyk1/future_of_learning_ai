"""E5: przy M = 1 i bez flagi pętla E5 daje dokładnie ten sam koszt co E2.run; przy M > 1 wiadomość jest trzymana."""
import importlib.util
from pathlib import Path

import torch

spec = importlib.util.spec_from_file_location("E5", Path(__file__).resolve().parents[1] / "scripts" / "E5.py")
E5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E5)
spec2 = importlib.util.spec_from_file_location("E2orig", Path(__file__).resolve().parents[1] / "scripts" / "E2.py")
E2orig = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(E2orig)


def test_m1_equals_e2():
    arm = E5.Arm(E5.ArmParams(delay=5))
    L = E5.Learner5("imp", "przed", 64, M=1, flag=False)
    torch.manual_seed(0)
    for p in L.parameters():
        p.data.normal_(0, 0.1)
    q0, tgt = E2orig.moving_tasks()
    z = torch.zeros(30, L.k * E5.HIST)
    with torch.no_grad():
        a = E5.run5(L, arm, q0, torch.zeros_like(q0), tgt, 120, z, gen=torch.Generator().manual_seed(1), noise=1.0)[0]
        b = E2orig.run(L, arm, q0, torch.zeros_like(q0), tgt, 120, z, gen=torch.Generator().manual_seed(1), noise=1.0)[0]
    assert torch.allclose(a, b, atol=1e-6)


def test_message_held_for_M_steps():
    L = E5.make5("JEDEN_M10", 0)
    log = []
    q0, tgt = E2orig.static_tasks()
    with torch.no_grad():
        E5.run5(L, E5.Arm(), q0, torch.zeros_like(q0), tgt, 25, torch.zeros(30, 2 * E5.HIST), raw_log=log)
    assert torch.equal(log[0], log[9]) and not torch.equal(log[9], log[10])


def test_flag_runs():
    L = E5.make5("FLAGA_przed_M10", 0)
    J = E5.E2.J_of(L, E5.Arm(), E2orig.static_tasks())
    assert torch.isfinite(J).all()


def test_ct_reference_only_at_plan_time():
    """_ct: przy M = 1 albo celu nieruchomym koszt jak przy strumieniu celu; przy M > 1 i celu ruchomym inny."""
    arm, z = E5.Arm(E5.ArmParams(delay=5)), torch.zeros(30, 8 * E5.HIST)

    def J(M, ct, task):
        L = E5.Learner5("imp", "przed", 64, M=M, ct=ct)
        torch.manual_seed(0)
        for p in L.parameters():
            p.data.normal_(0, 0.1)
        q0, tgt = task
        with torch.no_grad():
            return E5.run5(L, arm, q0, torch.zeros_like(q0), tgt, 120, z, gen=torch.Generator().manual_seed(1), noise=1.0)[0]

    mov, sta = E2orig.moving_tasks(), E2orig.static_tasks()
    assert torch.allclose(J(1, True, mov), J(1, False, mov), atol=1e-6)
    assert torch.allclose(J(25, True, sta), J(25, False, sta), atol=1e-6)
    assert not torch.allclose(J(25, True, mov), J(25, False, mov), atol=1e-4)
