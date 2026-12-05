import math

import pytest

from src.analysis.trials import (break_even_tasks, bootstrap_ci_median, cost_ledger, paired_permutation_test,
                                 sign_flip_p, summarize, trials_to_criterion)


def test_trials_to_criterion_first_and_sustained():
    assert trials_to_criterion([0.1, 0.5, 0.9, 0.95], 0.8) == 3
    assert trials_to_criterion([0.9, 0.1, 0.9, 0.9], 0.8, sustain=2) == 3
    assert trials_to_criterion([0.5, 0.4, 0.3], 0.35, higher_is_better=False) == 3
    assert trials_to_criterion([0.1, 0.2], 0.8) is None


def test_censored_values_are_capped_not_invented():
    s = summarize([3, 5, None, None, None], budget=20)
    assert s["osiagnelo"] == 2 and s["mediana"] == 21 and s["mediana_cenzurowana"]
    with pytest.raises(ValueError):
        summarize([25], budget=20)


def test_paired_permutation_detects_clear_difference_and_not_noise():
    a = [2, 3, 2, 4, 3, 2, 3, 2, 4, 3, 2, 3]
    b = [9, 11, None, 10, 12, 9, None, 10, 11, 9, 12, 10]
    r = paired_permutation_test(a, b, budget=15)
    assert r["srednia_roznica_b_minus_a"] > 0 and r["p_a_lepsze"] < 0.01
    same = paired_permutation_test(a, a, budget=15)
    assert same["p_dwustronne"] == 1.0


def test_ci_ledger_and_break_even():
    lo, hi = bootstrap_ci_median([4, 5, 6, 5, 4, 6, 5], budget=20)
    assert lo <= 5 <= hi
    led = cost_ledger(30, 10_000, 0.0, [4, 6, None], budget=20)
    assert led["lacznie_proby_rzeczywiste_mediana"] == 36
    assert break_even_tasks(100, 10) == 10 and math.isinf(break_even_tasks(100, 0))


def test_sign_flip_p_never_below_achievable_minimum():
    r = sign_flip_p([0.03] * 12)  # 12 par, wszystkie w tę samą stronę
    assert r["metoda"] == "dokladny" and abs(r["p_jednostronne"] - 1 / 4096) < 1e-12
    big = sign_flip_p([0.03] * 24, n_perm=2000)
    assert big["metoda"] == "monte_carlo_plus1" and big["p_jednostronne"] >= 1 / 2001
