"""E5b: równa informacja o celu, opóźnienie wiadomości i momentu, budżet JEDEN, odcięty gradient, czytelne łącze OSOBNO."""
import importlib.util
from pathlib import Path

import torch

spec = importlib.util.spec_from_file_location("E5b", Path(__file__).resolve().parents[1] / "scripts" / "E5b.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
B = E.BodyC1()


def test_motor_side_sees_target_only_from_planning_moments_after_delay():
    """Klasyka przy napędzie: przed dotarciem pierwszej wiadomości moment 0; potem cel z chwili t_k, wiek = t − t_k ≥ d."""
    seen = []

    class Spy(E.Klasyka):
        def motor(s, q, dq, link, age):
            seen.append((link[0, 0].item(), age[0, 0].item()))
            return super().motor(q, dq, link, age)

    q0, tgt = B.eval_tasks()["moving"]
    C, d, M = Spy(10.0, 0.5, B.gravity(), B.umax), 5, 10
    rec = []
    with torch.no_grad():
        E.rollout(C, B.plant(B.world(d)), q0[:1], torch.zeros(1, 2), lambda t: (tgt(t)[0][:1], tgt(t)[1][:1]), 40, d, M, rec=rec)
    assert all(r[3].abs().sum() == 0 for r in rec[:d])  # zanim dotrze cel: napęd daje 0
    ages = [a for _, a in seen]
    assert min(ages) == d and max(ages) == d + M - 1
    k_first = tgt(0)[0][0, 0].item()
    assert seen[0][0] == k_first and seen[M - 1][0] == k_first  # w oknie ten sam cel z chwili planowania


def test_one_model_budget_and_held_delayed_torque():
    p = E.Pair("RAZEM_pelne", B)
    one = E.make("JEDEN", B, 0, 10)
    assert abs(E.n_params(one) - E.n_params(p)) / E.n_params(p) < 0.01
    M1 = E.m1_of(B, 10)
    budget_pair = (100 / 10) * E.n_params(p.planner) + 100 * E.n_params(p.executor)
    assert abs(100 / M1 * E.n_params(one) - budget_pair) / budget_pair < 0.25
    rec, q0, tgt = [], *B.eval_tasks()["static"]
    with torch.no_grad():
        E.rollout(one, B.plant(B.world(5)), q0[:2], torch.zeros(2, 2), lambda t: (tgt(t)[0][:2], tgt(t)[1][:2]), 20, 5, 10, M1, rec=rec)
    u = torch.stack([r[3] for r in rec])
    assert u[:5].abs().sum() == 0  # moment dociera po d krokach
    assert torch.equal(u[5], u[5 + M1 - 1]) and not torch.equal(u[5], u[5 + M1])  # trzymany przez M1 kroków


def test_cut_gradient_only_in_razem_odciete():
    q, dq, tgt = E.batch_tasks(B, 8, torch.Generator().manual_seed(0))
    for kind, expect in (("RAZEM_pelne", True), ("RAZEM_odciete", False)):
        L = E.Pair(kind, B)
        link, _ = L.plan(q, dq, *tgt(0))
        u = L.motor(q, dq, link, torch.full((8, 1), 7.0))
        g = torch.autograd.grad(u.pow(2).sum(), list(L.planner.parameters()), allow_unused=True)
        assert any(x is not None and x.abs().sum() > 0 for x in g) == expect


def test_osobno_starts_with_readable_target_command_and_executor_learns_law():
    torch.manual_seed(0)
    L = E.Pair("OSOBNO", B)
    q, dq, tgt = E.batch_tasks(B, 4, torch.Generator().manual_seed(1))
    qt, dqt = tgt(0)
    link, _ = L.plan(q, dq, qt, dqt)
    assert torch.allclose(link[:, :2], qt) and torch.allclose(link[:, 2:4], dqt) and link[:, 4:].abs().max() == 0
    err = E.pretrain_executor(L, B, torch.Generator().manual_seed(2), steps=1000)  # 600 dawało 0,046–0,050 zależnie od losowych wag, tuż przy progu
    assert err < 0.05  # naśladowanie prawa impedancji (błąd względny do UMAX²)
