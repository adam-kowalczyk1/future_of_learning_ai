"""Analiza E5 według plans/E5.json i prerejestracji. Użycie: E5_analyze.py [pilot|main] → logs/E5/analysis_<etap>.json

Koszt w zakresie = średnia J z d ∈ {4, 5, 6}, wszystkich tarć i obu zadań; nachylenie jak w E2 (d 4–9). Wyniki M = 1 z E2
(logs/E2/E2_<uczeń>_s<z>.json) dla tych samych ziaren; p dokładne (sign_flip_p) dla par po ziarnie.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import paired_permutation_test, sign_flip_p, summarize

D, D2 = ROOT / "logs" / "E5", ROOT / "logs" / "E2"
E5L = ("PARA_przed_M10", "FLAGA_przed_M10", "PARA_za_M10", "JEDEN_M10")
E2L = ("PARA_przed", "PARA_za", "JEDEN", "NN")
SLOPE_D, IN_D, FRICS, TASKS = (4, 5, 6, 7, 8, 9), (4, 5, 6), (0.45, 1.0, 1.8), ("static", "moving")


def cell(g, d, suffix=""):
    return float(np.mean([g[f"d{d}_b{b}_{t}{suffix}"] for b in FRICS for t in TASKS]))


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    G = {}
    for L in E5L:
        fs = [D / f"E5_{L}_s{s}.json" for s in seeds]
        if all(f.exists() for f in fs):
            G[L] = [json.load(open(f))["grid"] for f in fs]
    for L in E2L:
        fs = [D2 / f"E2_{L}_s{s}.json" for s in seeds]
        if all(f.exists() for f in fs):
            G[L] = [json.load(open(f))["grid"] for f in fs]
    Jin = {L: np.array([np.mean([cell(g, d) for d in IN_D]) for g in v]) for L, v in G.items()}
    S = {L: np.array([np.polyfit(SLOPE_D, [cell(g, d) for d in SLOPE_D], 1)[0] for g in v]) for L, v in G.items()}
    med = lambda x: round(float(np.median(x)), 5)
    out = {"etap": stage, "ziarna": seeds, "J_w_zakresie": {L: med(v) for L, v in Jin.items()}, "nachylenie": {L: med(v) for L, v in S.items()}}
    p = lambda a, b: sign_flip_p(np.asarray(b) - np.asarray(a))["p_jednostronne"]
    tests = {}
    for a, b in (("PARA_przed_M10", "JEDEN_M10"), ("FLAGA_przed_M10", "PARA_przed_M10"), ("PARA_przed_M10", "PARA_za_M10"), ("JEDEN", "JEDEN_M10"), ("PARA_przed", "PARA_przed_M10")):
        if a in Jin and b in Jin:
            tests[f"{a}<{b}"] = {"J_stosunek_median": round(float(np.median(Jin[a]) / np.median(Jin[b])), 3), "p_J": p(Jin[a], Jin[b]),
                                 "nachylenie_stosunek": round(float(np.median(S[a]) / np.median(S[b])), 3), "p_nachylenie": p(S[a], S[b])}
    out["testy"] = tests
    if "PARA_przed_M10" in G:
        g = G["PARA_przed_M10"]
        out["kontrole_pary"] = {s or "normalnie": med([np.mean([cell(x, d, s) for d in IN_D]) for x in g]) for s in ("", "_ciety", "_atrapy")}
    A = {}
    for L in E5L:
        fs = [D / f"adapt_{L}_U4a_s{s}.json" for s in seeds]
        if all(f.exists() for f in fs):
            A[L] = [json.load(open(f))["proby_do_kryterium"] for f in fs]
    for L in ("PARA_przed", "PARA_za", "JEDEN"):
        fs = [D2 / f"adapt_{L}_U4a_s{s}.json" for s in seeds]
        if all(f.exists() for f in fs):
            A[L] = [json.load(open(f))["proby_do_kryterium"] for f in fs]
    out["proby_U4a"] = {L: summarize(v, 10) | {"surowe": v} for L, v in A.items()}
    if "PARA_przed_M10" in A and "JEDEN_M10" in A:
        out["proby_test"] = paired_permutation_test(A["PARA_przed_M10"], A["JEDEN_M10"], 10)
    v = {}
    need = ("PARA_przed_M10", "PARA_za_M10", "JEDEN_M10", "PARA_przed", "PARA_za")
    if all(L in Jin for L in need):
        j = out["J_w_zakresie"]
        t = tests["PARA_przed_M10<JEDEN_M10"]
        v["i"] = j["PARA_przed_M10"] <= 1.15 * j["PARA_przed"]
        v["ii"] = t["J_stosunek_median"] <= 0.8 and t["p_J"] < 0.01 and t["nachylenie_stosunek"] <= 0.8 and t["p_nachylenie"] < 0.01
        v["iii"] = j["PARA_za_M10"] / j["PARA_za"] > j["PARA_przed_M10"] / j["PARA_przed"]
        v["a"] = j["JEDEN_M10"] <= j["PARA_przed_M10"]
        v["b"] = j["PARA_przed_M10"] > 1.5 * j["PARA_przed"]
        v["werdykt"] = "POTWIERDZONE" if v["i"] and v["ii"] and v["iii"] else "ODRZUCONE" if v["a"] or v["b"] else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    json.dump(out, open(D / f"analysis_{stage}.json", "w"), indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("J w zakresie", out["J_w_zakresie"])
    print("nachylenie", out["nachylenie"])
    for k, x in tests.items():
        print(k, x)
    print("kontrole", out.get("kontrole_pary"))
    print("próby U4a", {L: (s["mediana"], s["osiagnelo"], s["surowe"]) for L, s in out["proby_U4a"].items()})
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
