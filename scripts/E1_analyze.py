"""Analiza E1 według plans/E1.json i prerejestracji. Użycie: E1_analyze.py [pilot|main] → logs/E1/analysis_<etap>.json"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import bootstrap_ci_median, paired_permutation_test, summarize

D = ROOT / "logs" / "E1"
LEARNERS, FAULTS, BUDGET = ("L0", "L2", "L3", "L4", "L2pom", "L2init"), ("U1", "U2", "U6"), 20


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    R = {}
    for L in LEARNERS:
        for f in FAULTS:
            fs = [D / f"{L}_{f}_s{s}.json" for s in seeds]
            if all(x.exists() for x in fs):
                R[(L, f)] = [json.load(open(x)) for x in fs]
    T = {k: [r["proby_do_kryterium"] for r in v] for k, v in R.items()}
    out = {"etap": stage, "ziarna": seeds, "wyrocznie": {f: json.load(open(D / f"ref_{f}.json")) for f in FAULTS + ("H",) if (D / f"ref_{f}.json").exists()}}
    out["podsumowanie"] = {f"{L}|{f}": summarize(v, BUDGET) | {"ci95": bootstrap_ci_median(v, BUDGET), "surowe": v,
                                                                "J0_mediana": float(np.median([r["curve"][0] for r in R[(L, f)]])),
                                                                "J_koniec_mediana": float(np.median([r["curve"][-1] for r in R[(L, f)]])),
                                                                "J_po_probach_mediana": {k: float(np.median([r["curve"][k] for r in R[(L, f)]])) for k in (0, 1, 4, 16)},
                                                                "pole_pod_krzywa_mediana": float(np.median([np.mean(r["curve"]) for r in R[(L, f)]]))}
                           for (L, f), v in T.items()}

    def pooled(L, faults):
        return [x for f in faults for x in T.get((L, f), [])] if all((L, f) in T for f in faults) else None

    tests = {}
    for a, b, faults in (("L2", "L0", FAULTS), ("L2", "L4", ("U2", "U6")), ("L2", "L4", ("U1",)), ("L3", "L2", FAULTS), ("L2pom", "L0", FAULTS), ("L2", "L2pom", FAULTS), ("L2", "L2init", FAULTS), ("L2init", "L0", FAULTS)):
        pa, pb = pooled(a, faults), pooled(b, faults)
        if pa is not None and pb is not None:
            tests[f"{a}|{b}|{'+'.join(faults)}"] = paired_permutation_test(pa, pb, BUDGET)
    out["testy"] = tests
    # miary bez progu (zarejestrowane jako drugorzędne): pole pod krzywą kosztu, pary po ziarnie i usterce
    from src.analysis.trials import sign_flip_p
    auc = {k: [float(np.mean(r["curve"])) for r in v] for k, v in R.items()}
    out["testy_pole_pod_krzywa"] = {}
    for a, b, faults in (("L2", "L0", FAULTS), ("L2", "L4", ("U2", "U6")), ("L2", "L4", FAULTS), ("L3", "L2", FAULTS), ("L2", "L2init", FAULTS)):
        if all((x, f) in auc for x in (a, b) for f in faults):
            d = [auc[(b, f)][i] - auc[(a, f)][i] for f in faults for i in range(len(seeds))]
            out["testy_pole_pod_krzywa"][f"{a}|{b}|{'+'.join(faults)}"] = sign_flip_p(d)
    v = {}
    t1, t2 = tests.get("L2|L0|U1+U2+U6"), tests.get("L2|L4|U2+U6")
    if t1 and t2 and all((L, f) in T for L in ("L2", "L4") for f in FAULTS):
        v["i"] = t1["srednia_roznica_b_minus_a"] >= 1 and t1["p_a_lepsze"] < 0.05
        v["ii"] = t2["srednia_roznica_b_minus_a"] > 0 and t2["p_a_lepsze"] < 0.05
        v["a"] = t1["srednia_roznica_b_minus_a"] < 0.5
        v["b"] = all(out["podsumowanie"][f"L4|{f}"]["mediana"] <= out["podsumowanie"][f"L2|{f}"]["mediana"] for f in FAULTS)
        v["werdykt"] = "POTWIERDZONE" if v["i"] and v["ii"] else "ODRZUCONE" if v["a"] or v["b"] else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    json.dump(out, open(D / f"analysis_{stage}.json", "w"), indent=1, ensure_ascii=False)
    for k, s in out["podsumowanie"].items():
        print(k.ljust(10), "mediana", s["mediana"], "osiągnęło", f"{s['osiagnelo']}/{s['n']}", "J0", round(s["J0_mediana"], 4), "J_koniec", round(s["J_koniec_mediana"], 4), s["surowe"])
    for k, t in tests.items():
        print(k.ljust(20), "różnica b−a", round(t["srednia_roznica_b_minus_a"], 2), "p", t["p_a_lepsze"], t["metoda"])
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
