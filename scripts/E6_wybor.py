"""E6: wybór lr (etap lr) i długości uczenia (po pilocie) — ta sama reguła dla wszystkich rodzin, osobno dla ciała (jak E5b, E5c).
Użycie: E6_wybor.py lr | kroki → logs/E6/wybor.json"""
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parents[1] / "logs" / "E6"
LRS, FAMS = ("1e-4", "3e-4", "1e-3", "3e-3", "1e-2", "3e-2"), ("PLAN", "PLAN_PKT", "JEDEN", "SZYBKA", "DWIE")


def main(stage):
    f = D / "wybor.json"
    W = json.load(open(f)) if f.exists() else {}
    for b in ("C1", "C2"):
        for L in FAMS:
            w = W.setdefault(b, {}).setdefault(L, {"steps": 2400})
            if stage == "lr":
                lrs = [lr for lr in LRS if all((D / f"lr{lr}_{b}_{L}_s{s}.json").exists() for s in (90, 91))]
                if not lrs:
                    continue
                v = {lr: float(np.median([json.load(open(D / f"lr{lr}_{b}_{L}_s{s}.json"))["J_walidacja"] for s in (90, 91)])) for lr in lrs}
                i = min(range(len(lrs)), key=lambda k: v[lrs[k]])
                w.pop("lr_uwaga", None)
                if len(lrs) > 1 and i in (0, len(lrs) - 1):
                    j = 1 if i == 0 else len(lrs) - 2
                    gain = (v[lrs[j]] - v[lrs[i]]) / v[lrs[j]]
                    w["lr_uwaga"] = "rozszerz siatkę" if gain > 0.03 else f"krawędź, przewaga {gain:.1%} < 3% → sąsiad"
                    i = i if gain > 0.03 else j
                w["lr"], w["lr_walidacja"] = float(lrs[i]), {k: round(x, 5) for k, x in v.items()}
            else:
                r = [json.load(open(D / f"E6_{b}_{L}_s{s}.json"))["J_walidacja_po_krokach"] for s in (100, 101)]
                a, c = float(np.median([x["2400"] for x in r])), float(np.median([x["4800"] for x in r]))
                w["steps"], w["dlugosc"] = (4800 if (a - c) / a > 0.03 else 2400), {"2400": round(a, 5), "4800": round(c, 5)}
    json.dump(W, open(f, "w"), indent=1, ensure_ascii=False)
    for b in W:
        for L, w in W[b].items():
            print(b, L.ljust(9), {k: v for k, v in w.items() if k != "lr_walidacja"})


if __name__ == "__main__":
    main(sys.argv[1])
