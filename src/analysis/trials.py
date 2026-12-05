"""Liczenie prób do kryterium i porównanie uczniów przy tym samym budżecie (pomiary adaptacji robota).

Używane przez skill .claude/skills/pomiar-adaptacji-robota. Celowo bez zależności poza numpy.
Wynik „nie osiągnięto kryterium w budżecie” jest CENZUROWANY: zapisujemy go jako None i nigdy nie
zastępujemy liczbą, która udaje pomiar. Do testów statystycznych cenzurowane wyniki dostają wartość
budżet + 1 (najgorszy możliwy wynik, remis między sobą) — to podejście ostrożne: zaniża różnice.
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

import numpy as np


def trials_to_criterion(curve: Sequence[float], threshold: float, higher_is_better: bool = True,
                        sustain: int = 1) -> int | None:
    """Pierwsza próba (licząc od 1), od której wynik spełnia kryterium przez `sustain` kolejnych prób.

    curve: wynik po każdej prawdziwej próbie (np. odsetek sukcesu albo koszt J). None, jeśli nigdy.
    """
    ok = [(v >= threshold) if higher_is_better else (v <= threshold) for v in curve]
    run = 0
    for i, good in enumerate(ok):
        run = run + 1 if good else 0
        if run >= sustain:
            return i + 2 - sustain
    return None


def _capped(values: Iterable[int | None], budget: int) -> np.ndarray:
    out = []
    for v in values:
        if v is not None and v > budget:
            raise ValueError(f"wynik {v} przekracza budżet {budget}")
        out.append(budget + 1 if v is None else v)
    return np.asarray(out, dtype=float)


def summarize(values: Sequence[int | None], budget: int) -> dict:
    """Mediana (cenzurowane jako budżet + 1), odsetek osiągających kryterium, liczba ziaren."""
    x = _capped(values, budget)
    reached = sum(v is not None for v in values)
    med = float(np.median(x))
    return {"n": len(values), "osiagnelo": reached, "odsetek": reached / max(len(values), 1),
            "mediana": med, "mediana_cenzurowana": med > budget}


def bootstrap_ci_median(values: Sequence[int | None], budget: int, n_boot: int = 10000,
                        alpha: float = 0.05, seed: int = 0) -> tuple[float, float]:
    x = _capped(values, budget)
    rng = np.random.default_rng(seed)
    meds = np.median(rng.choice(x, size=(n_boot, len(x)), replace=True), axis=1)
    return float(np.quantile(meds, alpha / 2)), float(np.quantile(meds, 1 - alpha / 2))


def sign_flip_p(d: Sequence[float], n_perm: int = 20000, seed: int = 0, exact_max: int = 16) -> dict:
    """p-wartości testu ze zmianą znaku dla różnic par d (H1: średnia d > 0).

    Do `exact_max` par liczy DOKŁADNIE po wszystkich 2^n układach znaków; powyżej — Monte Carlo
    z poprawką (k + 1) / (n_perm + 1), żeby p nigdy nie spadło poniżej tego, co test potrafi wykazać.
    Przy n parach najmniejsze osiągalne p jednostronne to 1 / 2^n (np. 12 par → 0,000244).
    """
    d = np.asarray(d, dtype=float)
    n = len(d)
    obs = float(d.mean())
    if n <= exact_max:
        signs = 1.0 - 2.0 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1)
        null = (signs * d).mean(axis=1)
        p_one = float((null >= obs - 1e-12).mean())
        p_two = float((np.abs(null) >= abs(obs) - 1e-12).mean())
        method = "dokladny"
    else:
        rng = np.random.default_rng(seed)
        null = (rng.choice([-1.0, 1.0], size=(n_perm, n)) * d).mean(axis=1)
        p_one = float(((null >= obs - 1e-12).sum() + 1) / (n_perm + 1))
        p_two = float(((np.abs(null) >= abs(obs) - 1e-12).sum() + 1) / (n_perm + 1))
        method = "monte_carlo_plus1"
    return {"srednia": obs, "p_jednostronne": p_one, "p_dwustronne": p_two, "n_par": n,
            "p_minimalne_osiagalne": 2.0 ** -n, "metoda": method}


def paired_permutation_test(a: Sequence[int | None], b: Sequence[int | None], budget: int,
                            n_perm: int = 20000, seed: int = 0) -> dict:
    """Test ze zmianą znaku dla par (to samo ziarno, ta sama zmiana): czy a potrzebuje mniej prób niż b.

    Statystyka: średnia różnica b − a (dodatnia = a lepsze). Dokładny do 16 par, powyżej Monte Carlo z poprawką +1.
    """
    if len(a) != len(b):
        raise ValueError("pary muszą mieć tę samą długość (te same ziarna i zmiany)")
    d = _capped(b, budget) - _capped(a, budget)
    r = sign_flip_p(d, n_perm=n_perm, seed=seed)
    return {"srednia_roznica_b_minus_a": r["srednia"], "p_dwustronne": r["p_dwustronne"],
            "p_a_lepsze": r["p_jednostronne"], "n_par": r["n_par"], "metoda": r["metoda"]}


def cost_ledger(upfront_real_trials: int, upfront_sim_steps: int, upfront_gpu_hours: float,
                after_change_trials: Sequence[int | None], budget: int) -> dict:
    """Pełny rachunek kosztu ucznia: osobno koszt z góry i próby po zmianie. Bez przelicznika symulacja → rzeczywistość."""
    s = summarize(after_change_trials, budget)
    return {"z_gory_proby_rzeczywiste": upfront_real_trials, "z_gory_kroki_symulacji": upfront_sim_steps,
            "z_gory_godziny_gpu": upfront_gpu_hours, "po_zmianie": s,
            "lacznie_proby_rzeczywiste_mediana": None if s["mediana_cenzurowana"] else upfront_real_trials + s["mediana"]}


def break_even_tasks(upfront_cost: float, saving_per_task: float) -> float:
    """N* = koszt z góry / oszczędność na zadanie: po ilu nowych zadaniach koszt z góry się zwraca."""
    return math.inf if saving_per_task <= 0 else upfront_cost / saving_per_task
