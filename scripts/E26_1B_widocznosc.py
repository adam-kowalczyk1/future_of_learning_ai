"""E26.1B, dodatek eksploracyjny (po wynikach): czy na wejściu modelu w ogóle widać, że przedmiot jest trzymany z dwóch stron? Dla kroków, w których przedmiot jedzie w górę razem z chwytakiem w udanych podniesieniach: odległość każdej szczęki od przedmiotu i udział kroków z dotykiem dwustronnym przy luźniejszym progu. → logs/E26/1B/widocznosc.json"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E26_1B as B  # noqa: E402
import E26_dane as D  # noqa: E402
from src.learning import ruch_swiata as M  # noqa: E402

torch.set_num_threads(2); Z = pickle.load(open("logs/E26/1B/egzamin.pkl", "rb")); U = [z for z in Z["podniesienie"] if z["rodzaj"] == "uniesiony"]; L, jaw = B.zycia()


def licz(L, warunek):
    X = D.paczka(L, jaw); J = X["jaw"][0]; o = {f"{p} mm": [] for p in (1, 2, 3, 5)}; o["szczęka dalsza, odległość mm"] = []; n = 0
    for t in range(X["G"].shape[1] - 1):
        dz = 1e3 * (X["c"][:, t + 1, 2] - X["c"][:, t, 2]); m = warunek(t, dz, X)
        if not m.any():
            continue
        p, nn_, d, _ = M.styki(X["c"][m, t], X["R"][m, t], X["P"][m], X["N"][m], X["G"][m, t]); dd = (X["G"][m, t] - p).norm(dim=-1); dd = torch.where(d < 0, -d, dd); a, b = (dd.masked_fill(J[:, k] < 0.5, 9).min(1) for k in (0, 1)); na, nb = (nn_[torch.arange(len(dd)), dd.masked_fill(J[:, k] < 0.5, 9).argmin(1)] for k in (0, 1))
        daleka = torch.maximum(a.values, b.values); prz = (na * nb).sum(-1) < -0.5; o["szczęka dalsza, odległość mm"] += (1e3 * daleka).tolist(); n += int(m.sum())
        for q in (1, 2, 3, 5):
            o[f"{q} mm"] += ((daleka < q / 1e3) & prz).float().tolist()
    return dict(krokow=n, **{k: (float(np.mean(v)) if "odl" not in k else np.quantile(v, [0.1, 0.5, 0.9]).round(2).tolist()) for k, v in o.items()})


o = {"udane podniesienia, przedmiot jedzie w górę > 3 mm/krok po 4 s": licz(U, lambda t, dz, X: (dz > 3) if t >= 80 else dz > 1e9), "oba życia, przedmiot w górę > 3 mm/krok": licz(L, lambda t, dz, X: dz > 3)}
Path("logs/E26/1B/widocznosc.json").write_text(json.dumps(o, indent=1, ensure_ascii=False)); print(json.dumps(o, indent=1, ensure_ascii=False))
