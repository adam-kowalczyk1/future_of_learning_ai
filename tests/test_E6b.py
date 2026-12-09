"""E6b: szybka droga ze znacznikiem dostaje kąty stawów z chwili klatki i wiek klatki; kanał przecięty je usuwa; losowanie
opóźnienia obejmuje całą siatkę; planista zostaje zamrożony."""
import importlib.util
from pathlib import Path

import torch

spec = importlib.util.spec_from_file_location("E6b", Path(__file__).resolve().parents[1] / "scripts" / "E6b.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
E = B.E6
B1, B2 = E.E5b.BodyC1(), E.E5b.BodyC2()


def test_stamp_is_capture_time_pose_and_frame_age(monkeypatch):
    monkeypatch.setattr(E, "LAT", 6)
    q0, obj = E.tasks_e6(B1, 2, 3)
    calls, traj = [], {}

    class Spy:
        kind, Mp, znacznik = "SZYBKA", None, True

        def fast(s, k1, k0, f1, f0, q, dq, qr, q_cap, age):
            calls.append((len(traj) - 1, q_cap.clone(), age))
            return 0.05 * torch.ones_like(q)

    plant = B1.plant(B1.world(5))

    def p(q, dq, u):
        if not traj:
            traj[0] = q.clone()
        out = plant(q, dq, u)
        traj[len(traj)] = out[0].clone()
        return out

    with torch.no_grad():
        E.rollout(Spy(), B1, p, q0, torch.zeros_like(q0), obj, 60, 5, (10.0, 0.5, B1.gravity(), B1.umax))
    late = [(t, qc, age) for t, qc, age in calls if t >= 6]
    assert late and all(age == 6.0 for _, _, age in calls)
    assert all((qc - traj[t - 6]).abs().max() < 1e-6 for t, qc, _ in late)  # poza z chwili zrobienia klatki, nie bieżąca
    assert any((qc - traj[t]).abs().max() > 1e-4 for t, qc, _ in late)


def test_cut_channel_and_sizes():
    seen = {}

    class Inner(torch.nn.Module):
        def forward(s, k1, k0, f1, f0, q, dq, qr, q_cap, age):
            seen["x"] = (q_cap, age)
            return q

    q = torch.randn(3, 2)
    B.BezZnacznika(Inner())(None, None, None, None, q, q, q, q + 1, 8.0)
    assert seen["x"][0] is q and seen["x"][1] == 5.0
    for b in (B1, B2):
        assert E.n_params(B.FastZn(b.nj)) - E.n_params(E.Fast(b.nj)) == 32 * (b.nj + 1)


def test_latency_sampling_covers_grid_and_planner_stays_frozen():
    gen, seen = torch.Generator().manual_seed(0), set()
    before = B.sampler(B.LATS)
    for _ in range(60):
        before(gen)
        seen.add(E.LAT)
    assert seen == set(B.LATS)
    L = B.make("DWIE_ZN", B1, 90, E.OUT / "lr0.003_C1_PLAN_s90.pt")
    w_plan = [p.clone() for p in L.planner.parameters()]
    w_fast = [p.clone() for p in L.fast.parameters()]
    E.train_e6(L, B1, B1.train_plants(90), 2, 3e-3, gen, (10.0, 0.5, B1.gravity(), B1.umax), B=8, before=before)
    E.LAT = 2
    assert all(torch.equal(a, b) for a, b in zip(w_plan, L.planner.parameters()))
    assert any(not torch.equal(a, b) for a, b in zip(w_fast, L.fast.parameters()))


def test_analysis_main_measure_uses_exactly_the_unrotated_moving_keys():
    import json

    import pytest
    spec = importlib.util.spec_from_file_location("E6b_analyze", Path(__file__).resolve().parents[1] / "scripts" / "E6b_analyze.py")
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    for b, n in (("C1", 9), ("C2", 3)):
        o = json.load(open(E.OUT / f"kamera_{b}_DWIE_s0_FR2_LAT4.json"))["oceny"]
        keys = [k for k in o if k.endswith("_moving") and "obrot" not in k]
        assert len(keys) == n and "d5_obrot15_moving" in o
        assert abs(A.J(o, b) - sum(o[k] for k in keys) / n) < 1e-12
        assert A.J(o | {"d5_obrot15_moving": 99.0}, b) == A.J(o, b)  # obrócona kamera nie wchodzi do miary głównej
        with pytest.raises(AssertionError):
            A.J({k: v for k, v in o.items() if k != keys[0]}, b)
