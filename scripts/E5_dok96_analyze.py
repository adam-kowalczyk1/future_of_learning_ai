"""Dokładka E5 (Iteracja 96): rzadszy planista (M = 25, 100) i cel tylko z chwili planowania (_ct). Reguła: plans/E5.json →
dokladka_96. Użycie: E5_dok96_analyze.py [pilot|main] → logs/E5/analysis_dok96_<etap>.json. Miary jak w E5_analyze (J w zakresie,
nachylenie); M = 1 z E2 dla tych samych ziaren; pary po ziarnie, p dokładne."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p, summarize

D, D2 = ROOT / "logs" / "E5", ROOT / "logs" / "E2"
FAM = {"a": {1: ("E2", "PARA_przed"), 10: ("E5", "PARA_przed_M10"), 25: ("E5", "PARA_przed_M25"), 100: ("E5", "PARA_przed_M100")},
       "b": {1: ("E2", "PARA_przed"), 10: ("E5", "PARA_przed_M10_ct"), 25: ("E5", "PARA_przed_M25_ct"), 100: ("E5", "PARA_przed_M100_ct")},
       "c": {1: ("E2", "JEDEN"), 10: ("E5", "JEDEN_M10"), 25: ("E5", "JEDEN_M25"), 100: ("E5", "JEDEN_M100")}}
SLOPE_D, IN_D, FRICS, TASKS = (4, 5, 6, 7, 8, 9), (4, 5, 6), (0.45, 1.0, 1.8), ("static", "moving")


def cell(g, d, tasks=TASKS):
    return float(np.mean([g[f"d{d}_b{b}_{t}"] for b in FRICS for t in tasks]))


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    G = {}
    for fam in FAM.values():
        for src, L in fam.values():
            fs = [(D if src == "E5" else D2) / f"{src}_{L}_s{s}.json" for s in seeds]
            if all(f.exists() for f in fs):
                G[L] = [json.load(open(f))["grid"] for f in fs]
    Jin = {L: np.array([np.mean([cell(g, d) for d in IN_D]) for g in v]) for L, v in G.items()}
    Jmov = {L: np.array([np.mean([cell(g, d, ("moving",)) for d in IN_D]) for g in v]) for L, v in G.items()}
    S = {L: np.array([np.polyfit(SLOPE_D, [cell(g, d) for d in SLOPE_D], 1)[0] for g in v]) for L, v in G.items()}
    med = lambda x: round(float(np.median(x)), 5)
    out = {"etap": stage, "ziarna": seeds, "J_w_zakresie": {L: med(v) for L, v in Jin.items()},
           "J_w_zakresie_cel_ruchomy": {L: med(v) for L, v in Jmov.items()}, "nachylenie": {L: med(v) for L, v in S.items()}}
    p = lambda a, b: sign_flip_p(np.asarray(b) - np.asarray(a))["p_jednostronne"]
    t = {}
    for M in (10, 25, 100):
        for fa, fb in (("b", "c"), ("a", "b"), ("a", "c")):
            a, b = FAM[fa][M][1], FAM[fb][M][1]
            if a in Jin and b in Jin:
                t[f"{a}<{b}"] = {"J_stosunek": round(float(np.median(Jin[a]) / np.median(Jin[b])), 3), "p_J": p(Jin[a], Jin[b]),
                                 "nachylenie_stosunek": round(float(np.median(S[a]) / np.median(S[b])), 3), "p_nachylenie": p(S[a], S[b])}
    out["testy"] = t
    out["granica_M"] = {}
    for f, fam in FAM.items():
        ref = FAM["a"][1][1] if f in ("a", "b") else FAM["c"][1][1]
        if ref in Jin:
            ok = [M for M in (10, 25, 100) if fam[M][1] in Jin and np.median(Jin[fam[M][1]]) <= 1.15 * np.median(Jin[ref])]
            out["granica_M"][f] = {"M_gwiazdka": max(ok) if ok else None,
                                   "stosunek_do_M1": {M: round(float(np.median(Jin[fam[M][1]]) / np.median(Jin[ref])), 3) for M in (10, 25, 100) if fam[M][1] in Jin}}
    A = {}
    for fam in FAM.values():
        for src, L in fam.values():
            fs = [(D if src == "E5" else D2) / f"adapt_{L}_U4a_s{s}.json" for s in seeds]
            if all(f.exists() for f in fs):
                A[L] = summarize([json.load(open(f))["proby_do_kryterium"] for f in fs], 10)
    out["proby_U4a"] = A
    v = {}
    if all(L in Jin for L in ("PARA_przed_M10_ct", "JEDEN_M10", "PARA_przed")):
        x, r = t["PARA_przed_M10_ct<JEDEN_M10"], np.median(Jin["PARA_przed_M10_ct"]) / np.median(Jin["PARA_przed"])
        v = {"i": bool(r <= 1.15), "ii": x["J_stosunek"] <= 0.8 and x["p_J"] < 0.01 and x["nachylenie_stosunek"] <= 0.8 and x["p_nachylenie"] < 0.01,
             "a": bool(r > 1.5), "b": bool(np.median(Jin["PARA_przed_M10_ct"]) >= np.median(Jin["JEDEN_M10"])), "stosunek_do_M1": round(float(r), 3)}
        v["werdykt"] = "POTWIERDZONE" if v["i"] and v["ii"] else "ODRZUCONE" if v["a"] or v["b"] else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    json.dump(out, open(D / f"analysis_dok96_{stage}.json", "w"), indent=1, ensure_ascii=False)
    for k in ("J_w_zakresie", "J_w_zakresie_cel_ruchomy", "nachylenie", "granica_M"):
        print(k, out[k])
    for k, x in t.items():
        print(k.ljust(38), x)
    print("próby U4a", {L: (s["mediana"], s["osiagnelo"]) for L, s in A.items()})
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
