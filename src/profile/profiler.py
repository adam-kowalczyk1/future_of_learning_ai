"""Profil zasobów procesu na M1 Max bez sudo: czas ścienny, szczyt pamięci procesu, pamięć sterownika MPS.
Mocy NIE mierzymy (wymagałoby `sudo powermetrics`); dżule pochodzą wyłącznie z modelu w src/profile/energy.py."""
import resource
import time

import torch

MEM_LIMIT_GIB = 24.0  # twardy sufit pracy 24/7 z protokołu


def peak_rss_gib() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30  # macOS podaje bajty


def mps_gib() -> float:
    return torch.mps.driver_allocated_memory() / 2**30 if torch.backends.mps.is_available() else 0.0


class Profile:
    """with Profile() as p: ...; p.report() -> {wall_s, peak_rss_gib, mps_driver_gib, within_limit}."""

    def __enter__(s):
        s.t0 = time.perf_counter()
        return s

    def __exit__(s, *exc):
        s.wall_s = time.perf_counter() - s.t0
        return False

    def report(s) -> dict:
        rss, mps = peak_rss_gib(), mps_gib()
        return {"wall_s": round(getattr(s, "wall_s", time.perf_counter() - s.t0), 1), "peak_rss_gib": round(rss, 2),
                "mps_driver_gib": round(mps, 2), "within_limit": rss + mps <= MEM_LIMIT_GIB}
