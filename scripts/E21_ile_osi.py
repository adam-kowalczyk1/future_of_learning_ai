"""E21, krok 0b (pomiar w symulatorze, bez uczenia): ile osi jest w ogóle POTRZEBNYCH do przewidywania, gdy nachylenie, tarcie, masa i napęd zmieniają się niezależnie?
96 losowych światów × te same 60 pchnięć × 3 niezależne szumy. Osie (kierunki w przestrzeni skutków) z połowy światów, ocena na drugiej połowie; iloczyn krzyżowy dwóch zestawów szumu usuwa udział szumu.
  python scripts/E21_ile_osi.py [-P 5] → logs/E21/ile_osi.json"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E21_identyfikowalnosc as I  # noqa: E402

M, N = 96, 60
ZESTAWY = {"wszystkie 4": (0, 1, 2, 3), "nachylenie + tarcie + masa": (0, 1, 2), "nachylenie + tarcie": (0, 1), "nachylenie": (0,), "tarcie": (1,), "masa": (2,), "napęd": (3,)}


def swiat(a):
    nm, i = a
    u = np.zeros(4)
    u[list(ZESTAWY[nm])] = np.random.default_rng([i, 214]).uniform(-1, 1, 4)[list(ZESTAWY[nm])]
    return np.stack([I.skutki(u, I.zestaw(N, 777), True, 1000 + 3 * i + q)[0] for q in range(3)])


def udzialy(Y):
    """Y [świat, szum, n, 3] → (wariancja między światami na pchnięcie, skumulowany udział K osi)."""
    ok = np.isfinite(Y).all((0, 1, 3))
    Y = Y[:, :, ok]
    n = Y.shape[2]
    Y = Y.reshape(len(Y), 3, -1)
    tot, cum = [], []
    for s in range(20):
        p = np.random.default_rng(s).permutation(len(Y))
        a, b = Y[p[: len(Y) // 2]], Y[p[len(Y) // 2:]]
        m = a.mean((0, 1))
        V = np.linalg.svd(a.mean(1) - m, full_matrices=False)[2][:8]
        y1, y2 = b[:, 0] - b[:, 0].mean(0), b[:, 1] - b[:, 1].mean(0)
        t = (y1 * y2).sum()
        tot.append(t / (len(b) - 1) / n); cum.append(np.cumsum(((y1 @ V.T) * (y2 @ V.T)).sum(0)) / t)
    return float(np.mean(tot)), np.mean(cum, 0).tolist()


if __name__ == "__main__":
    P, wyn = int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 5, {}
    with Pool(P) as p:
        for nm in ZESTAWY:
            m = M if len(ZESTAWY[nm]) > 1 else M // 2
            w, c = udzialy(np.stack(p.map(swiat, [(nm, i) for i in range(m)], chunksize=2)))
            wyn[nm] = dict(wariancja=w, udzial_K_osi=c, swiatow=m)
            print(f"{nm:28s} wariancja między światami {w:.3f} (błąd modelu ok. 0,3) | udział 1…5 osi", np.round(c[:5], 2).tolist(), flush=True)
    Path("logs/E21/ile_osi.json").write_text(json.dumps(wyn, indent=1, ensure_ascii=False))
