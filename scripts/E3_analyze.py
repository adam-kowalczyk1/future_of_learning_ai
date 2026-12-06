"""Analiza E3 według plans/E3.json i prerejestracji. Użycie: E3_analyze.py [pilot|main] → logs/E3/analysis_<etap>.json"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import bootstrap_ci_median, paired_permutation_test, sign_flip_p, summarize

D = ROOT / "logs" / "E3"
LEARNED = ("R_abs", "R_rel", "R_skrot", "R_pop", "R_pop_pom", "R_dwu")
ALL = LEARNED + ("KLASYKA",)
CONDS, BUDGET = ("A0", "G1", "G2", "D1", "C"), 10


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    R = {}
    for L in ALL:
        for c in CONDS:
            fs = [D / f"adapt_{L}_{c}_s{s}.json" for s in seeds]
            if all(x.exists() for x in fs):
                R[(L, c)] = [json.load(open(x)) for x in fs]
    T = {k: [r["proby_do_kryterium"] for r in v] for k, v in R.items()}
    auc = {k: [float(np.mean(r["curve"])) for r in v] for k, v in R.items()}
    out = {"etap": stage, "ziarna": seeds, "wyrocznie": {c: json.load(open(D / f"ref_{c}.json")) for c in CONDS if (D / f"ref_{c}.json").exists()}}
    out["podsumowanie"] = {f"{L}|{c}": summarize(v, BUDGET) | {
        "ci95": bootstrap_ci_median(v, BUDGET), "surowe": v,
        "J_po_probach_mediana": {k: float(np.median([r["curve"][k] for r in R[(L, c)]])) for k in (0, 1, 3, 10)},
        "pole_pod_krzywa_mediana": float(np.median(auc[(L, c)]))} for (L, c), v in T.items()}

    def pooled(L, cs, src=T):
        return [x for c in cs for x in src.get((L, c), [])] if all((L, c) in src for c in cs) else None

    tests = {}
    for a, b, cs in (("R_rel", "R_abs", ("G1", "G2")), ("R_dwu", "R_abs", ("G1", "G2")), ("R_dwu", "R_rel", ("D1",)), ("R_dwu", "R_rel", ("C",)),
                     ("R_skrot", "R_abs", ("G2",)), ("R_pop", "R_abs", ("G1",)), ("R_rel", "R_abs", ("A0",)), ("R_dwu", "KLASYKA", ("G1", "G2", "D1", "C"))):
        pa, pb = pooled(a, cs), pooled(b, cs)
        if pa is not None and pb is not None:
            tests[f"{a}|{b}|{'+'.join(cs)}"] = paired_permutation_test(pa, pb, BUDGET)
    out["testy"] = tests
    out["testy_pole_pod_krzywa"] = {}
    for a, b, cs in (("R_rel", "R_abs", ("G1", "G2")), ("R_dwu", "R_rel", ("D1",)), ("R_pop", "R_pop_pom", ("G1", "G2")), ("R_pop", "R_abs", ("G1",))):
        if all((x, c) in auc for x in (a, b) for c in cs):
            out["testy_pole_pod_krzywa"][f"{a}|{b}|{'+'.join(cs)}"] = sign_flip_p(np.array(pooled(b, cs, auc)) - np.array(pooled(a, cs, auc)))
    v = {}
    med = lambda L, c: out["podsumowanie"][f"{L}|{c}"]["mediana"]
    need = [(L, c) for L in LEARNED for c in CONDS if c != "A0"]
    if all(k in T for k in need) and all(k in tests for k in ("R_rel|R_abs|G1+G2", "R_dwu|R_abs|G1+G2", "R_dwu|R_rel|D1")):
        ok = lambda t: t["srednia_roznica_b_minus_a"] > 0 and t["p_a_lepsze"] < 0.05
        v["i"] = ok(tests["R_rel|R_abs|G1+G2"]) and ok(tests["R_dwu|R_abs|G1+G2"]) and ok(tests["R_dwu|R_rel|D1"])
        v["ii"] = med("R_dwu", "C") <= min(med(L, "C") for L in LEARNED) and med("R_dwu", "C") <= med("R_dwu", "D1") + 1
        v["a"] = any(all(med(L, c) <= med("R_dwu", c) for c in ("G1", "G2", "D1", "C")) for L in ("R_abs", "R_rel", "R_skrot", "R_pop"))
        pom = [np.median(auc[("R_pop_pom", c)]) <= 1.05 * np.median(auc[("R_pop", c)]) for c in ("G1", "G2")]
        v["b"] = all(pom)
        v["werdykt"] = "POTWIERDZONE" if v["i"] and v["ii"] else "ODRZUCONE" if v["a"] or v["b"] else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    json.dump(out, open(D / f"analysis_{stage}.json", "w"), indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    for k, s in out["podsumowanie"].items():
        print(k.ljust(16), "mediana", s["mediana"], f"{s['osiagnelo']}/{s['n']}", "J0/J1/J3/J10", [round(s["J_po_probach_mediana"][x], 4) for x in (0, 1, 3, 10)], "pole", round(s["pole_pod_krzywa_mediana"], 4))
    for k, t in tests.items():
        print(k.ljust(26), "różnica b−a", round(t["srednia_roznica_b_minus_a"], 2), "p", t["p_a_lepsze"], t["metoda"])
    print("pole pod krzywą:", {k: (round(x["srednia"], 4), x["p_jednostronne"]) for k, x in out["testy_pole_pod_krzywa"].items()})
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
