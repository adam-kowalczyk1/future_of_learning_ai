"""Połączenie dwóch ocen zdań na tych samych parach BLiMP (Iteracja 78): log-prawdopodobieństwo z modelu zliczeniowego na klasach
+ alfa · wynik dyskryminatora podmienionych słów. Alfa wybierana na parach parzystych, wynik raportowany na nieparzystych.
Użycie: .venv/bin/python scripts/blimp_combine.py logs/r78_s3_scores.npy [kolejne pliki] → logs/blimp_combine.json
"""
import json
import sys

import numpy as np

sys.path.insert(0, ".")
from src.eval.blimp_eval import load_blimp  # noqa: E402

pairs = load_blimp("data/blimp")
uid = np.array([p[0] for p in pairs])
uids = sorted(set(uid.tolist()))
half = np.arange(len(pairs)) % 2
lp = np.load("logs/blimp_count_lp_Cc512.npy")
assert len(lp) == 2 * len(pairs)


def acc(v):
    ok = v[: len(pairs)] > v[len(pairs) :]
    return {n: round(float(np.mean([ok[(uid == u) & m].mean() for u in uids])) * 100, 2) for n, m in (("dev", half == 0), ("test", half == 1), ("full", half >= 0))}


out = {"count_only": acc(lp)}
print("samo zliczanie:", out["count_only"])
for f in sys.argv[1:]:
    sc = np.load(f)
    grid = {al: acc(lp + al * sc) for al in (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)}
    best = max(grid, key=lambda al: grid[al]["dev"])
    out[f] = {"disc_only": acc(sc), "grid": {str(k): v for k, v in grid.items()}, "alpha_selected_on_dev": best, "selected": grid[best]}
    print(f, "sam dyskryminator:", out[f]["disc_only"], "| alfa", best, "→", grid[best], "| siatka (test):", {k: v["test"] for k, v in grid.items()})
json.dump(out, open("logs/blimp_combine.json", "w"), indent=1)
