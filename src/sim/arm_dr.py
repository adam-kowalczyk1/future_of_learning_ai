"""Losowanie parametrów fizyki ramienia 2-członowego (TYLKO symulacja): zakres treningowy i pasmo TUŻ POZA nim (Iteracja 81).

Czynniki: masy członów (× 0,8–1,2), tarcie lepkie i Coulomba (× 0,7–1,3), opóźnienie aktuacji (4–6 kroków).
Pasmo poza zakresem: każdy czynnik osobno ląduje powyżej albo poniżej zakresu treningowego
(masy × 1,2–1,5 albo × 0,6–0,8; tarcia × 1,3–2,0 albo × 0,4–0,7; opóźnienie 2, 3, 7, 8 albo 9 kroków)."""
import torch

from src.sim.arm import Arm, ArmParams

MASS, FRIC, DELAY = (0.8, 1.2, 0.6, 1.5), (0.7, 1.3, 0.4, 2.0), ((4, 5, 6), (2, 3, 7, 8, 9))


def sample_arms(n: int, seed: int, ood: bool = False):
    g = torch.Generator().manual_seed(seed)
    r = lambda: torch.rand((), generator=g).item()

    def fac(lo, hi, olo, ohi):
        if not ood:
            return lo + (hi - lo) * r()
        return hi + (ohi - hi) * r() if r() < 0.5 else olo + (lo - olo) * r()

    arms = []
    for _ in range(n):
        sm1, sm2, sb, st = fac(*MASS), fac(*MASS), fac(*FRIC), fac(*FRIC)
        ds = DELAY[1] if ood else DELAY[0]
        arms.append(Arm(ArmParams(m1=0.25 * sm1, m2=0.20 * sm2, bv=0.2 * sb, tc=0.03 * st, delay=ds[min(int(len(ds) * r()), len(ds) - 1)])))
    return arms
