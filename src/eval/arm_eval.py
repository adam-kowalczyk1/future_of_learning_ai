"""ZAMROŻONY ewaluator robotyki. Nie edytować: sumy kontrolne w src/eval/FROZEN.sha256.

Metryka J: średni |q - q*| [rad] po czasie i stawach na 30 stałych zadaniach (ziarno 9999), szum czujników
ze stałego ziarna 4242 — identyczny dla każdego ocenianego regulatora. Niżej = lepiej. Drugi zwracany
element: błąd z ostatnich 0,5 s epizodu.
"""
import torch

from src.sim.arm import Arm, tasks

TEST_SEED, NOISE_SEED, N_TEST = 9999, 4242, 30


def test_tasks():
    return tasks(N_TEST, torch.Generator().manual_seed(TEST_SEED))


def test_J(arm: Arm, make_ctrl, hist=None):
    """make_ctrl(): świeży regulator dla wsadu N_TEST środowisk (PID trzyma stan całki)."""
    q0, qt = test_tasks()
    J, fin, _ = arm.rollout(make_ctrl(), q0, qt, torch.Generator().manual_seed(NOISE_SEED), hist=hist)
    return round(J.mean().item(), 4), round(fin.mean().item(), 4)
