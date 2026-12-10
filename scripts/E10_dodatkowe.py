"""E10: opis obok kryteriów (NIEZAREJESTROWANE, tylko opisowo) → logs/E10/dodatkowe_main.json."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.trials import sign_flip_p  # noqa: E402

D, S = Path("logs/E10"), range(12)
out = {}
for b in ("KW", "PR"):
    R = {v: [json.loads((D / f"main_{b}_{v}_s{s}.json").read_text()) for s in S] for v in ("A", "B", "C", "CLOS", "D", "LOS", "NEG")}
    T = {v: np.array([[x["sukces"] for x in o["rundy"]] for o in R[v]]) for v in R}
    K = {v: np.array([[(x.get("kandydat") or x)["sukces"] if x["runda"] else x["sukces"] for x in o["rundy"]] for o in R[v]]) for v in R}
    suf = np.array([json.loads((D / f"main_{b}_SUFIT-D_s{s}.json").read_text())["sukces"] for s in S])
    heur = np.array([json.loads((D / f"main_{b}_HEUR_s{s}.json").read_text())["sukces"] for s in S])
    t = lambda d: dict(srednia=round(float(np.mean(d)), 4), p_jednostronne=sign_flip_p(d)["p_jednostronne"], ziaren_powyzej_zera=int((np.asarray(d) > 0).sum()))
    o = out[b] = dict(runda0=round(float(T["A"][:, 0].mean()), 4), sufit=round(float(suf.mean()), 4), heur=round(float(heur.mean()), 4),
                      odch_miedzy_ziarnami={v: np.std(T[v], axis=0, ddof=1).round(4).tolist() for v in T}, odch_sufit=round(float(suf.std(ddof=1)), 4))
    o["luka_zamknieta_po_rundzie_3"] = {v: round(float((T[v][:, 3] - T[v][:, 0]).mean() / (suf - T[v][:, 0]).mean()), 3) for v in T}
    o["testy"] = {"A3 − B3 > 0": t(T["A"][:, 3] - T["B"][:, 3]), "C3 − B3 > 0": t(T["C"][:, 3] - T["B"][:, 3]), "A3 − C3 > 0": t(T["A"][:, 3] - T["C"][:, 3]),
                  "D3 − LOS3 > 0": t(T["D"][:, 3] - T["LOS"][:, 3]), "SUFIT − A3 > 0": t(suf - T["A"][:, 3]), "A2 − A1 > 0": t(T["A"][:, 2] - T["A"][:, 1]),
                  "A3 − A2 > 0": t(T["A"][:, 3] - T["A"][:, 2]), "A3 z bramką − A3 bez bramki > 0": t(T["A"][:, 3] - K["A"][:, 3]),
                  "runda 0 − kandydat NEG rundy 1 > 0": t(T["NEG"][:, 0] - K["NEG"][:, 1]), "D3 − D2 > 0": t(T["D"][:, 3] - T["D"][:, 2]), "LOS3 − LOS2 > 0": t(T["LOS"][:, 3] - T["LOS"][:, 2])}
    o["zatrzymane"] = {v: [dict(ziarno=x["seed"], po_rundzie=x["zatrzymana"], alarmy=[r.get("alarmy", []) for r in x["rundy"]]) for x in R[v] if x["zatrzymana"] is not None] for v in R}
    o["czas_h"] = {v: round(sum(x["czas_s"] for x in R[v]) / 3600, 2) for v in R}
(D / "dodatkowe_main.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, ensure_ascii=False, indent=None)[:6000])
