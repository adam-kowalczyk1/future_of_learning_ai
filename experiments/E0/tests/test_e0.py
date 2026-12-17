import dataclasses
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import models as M  # noqa: E402
import run as R  # noqa: E402
from env import ACTIONS, E, Observation, Slider, correct_action, success  # noqa: E402
from ode import displacement_mm  # noqa: E402

S = Slider()


@pytest.mark.parametrize("b", [1.0, 4.0])
@pytest.mark.parametrize("u", ACTIONS)
def test_mujoco_matches_closed_form(b, u):
    r = S.stage(b, u, 2.0); assert abs(r["dx_mm"] - displacement_mm(b, u, E["stage_s"])) < 1e-4 and abs(r["v_end"]) < 1e-6 and r["limit_contacts"] == 0 and r["peak_mm"] < E["safe_mm"]


def test_reset_is_bit_identical_after_different_worlds():
    S.stage(1.0, 1.0, 5.0); S.reset(1.0); a = S.state(); S.stage(4.0, 0.25, -5.0); S.reset(1.0); assert np.array_equal(a, S.state())


def test_observation_carries_nothing_about_the_world():
    assert [f.name for f in dataclasses.fields(Observation)] == ["probe_u", "probe_dx_mm", "nuisance", "goal_mm"]


def test_pair_differs_only_in_probe_outcome():
    for a, b in R.make_pairs(S, 7, 5):
        assert a["x2"] == b["x2"] and a["obs"].nuisance == b["obs"].nuisance and np.array_equal(a["state"], b["state"]) and abs((b["obs"].probe_dx_mm - a["obs"].probe_dx_mm) - (b["probe_true"] - a["probe_true"])) < 1e-9


def test_key_and_controls():
    assert (correct_action(4.0), correct_action(1.0)) == (1.0, 0.25) and success(44) and not success(44.1)
    o = lambda x: Observation(0.5, x, 0.3, 40.0)
    for f in (M.c2_analytic, M.c3_threshold):
        assert ACTIONS[f(o(20.0))] == 1.0 and ACTIONS[f(o(80.0))] == 0.25


def test_m0_cannot_see_memory_and_m1_learns_from_logged_transitions_only():
    d = R.collect(S, 99, 32); assert set(d[0]) == {"obs", "u", "dx_obs_mm", "hit"}
    m0, m1 = M.Learned(0, memory=False).fit(d), M.Learned(0).fit(d); o = lambda x: Observation(0.5, x, 0.3, 40.0)
    assert np.array_equal(m0.outputs(o(20.0)), m0.outputs(o(80.0))) and [ACTIONS[m1(o(x))] for x in (20.0, 80.0)] == [1.0, 0.25]


def test_train_test_streams_do_not_share_draws():
    tr = {round(q["obs"].probe_dx_mm, 9) for q in R.collect(S, 3, 32)}; te = {round(q["obs"].probe_dx_mm, 9) for br in R.make_pairs(S, 3, 32) for q in br}; assert not tr & te
