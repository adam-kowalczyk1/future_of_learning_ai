"""Dokładka E1 (Iteracja 96): L2 wobec klasyki o poprawnej budowie usterek (L4p). Reguła: plans/E1.json → dokladka_96.
Użycie: E1b_analyze.py [pilot|main] → logs/E1/analysis_dok96_<etap>.json. Test po ziarnie: średnia z trzech usterek na ziarno
(usterki dzielą ziarna), sign_flip_p dokładny; brak kryterium w budżecie → 21."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p, summarize

D = ROOT / "logs" / "E1"
LS, FAULTS, BUDGET = ("L2", "L4", "L4v", "L4p", "L0"), ("U1", "U2", "U6"), 20


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    R = {(L, f): [json.load(open(D / f"{L}_{f}_s{s}.json")) for s in seeds]
         for L in LS for f in FAULTS if all((D / f"{L}_{f}_s{s}.json").exists() for s in seeds)}
    tr = {k: np.array([BUDGET + 1 if r["proby_do_kryterium"] is None else r["proby_do_kryterium"] for r in v]) for k, v in R.items()}
    auc = {k: np.array([np.mean(r["curve"]) for r in v]) for k, v in R.items()}
    out = {"etap": stage, "ziarna": seeds,
           "podsumowanie": {f"{L}|{f}": summarize([r["proby_do_kryterium"] for r in R[(L, f)]], BUDGET) | {
               "J0_mediana": round(float(np.median([r["curve"][0] for r in R[(L, f)]])), 5),
               "J_koniec_mediana": round(float(np.median([r["curve"][-1] for r in R[(L, f)]])), 5),
               "pole_mediana": round(float(np.median(auc[(L, f)])), 5)} for (L, f) in R}}
    t, v = {}, {}
    for a, b in (("L2", "L4p"), ("L2", "L4v"), ("L4v", "L4"), ("L4p", "L4v")):
        if all((x, f) in R for x in (a, b) for f in FAULTS):
            dt = np.mean([tr[(b, f)] - tr[(a, f)] for f in FAULTS], 0)  # > 0: a potrzebuje mniej prób
            da = np.mean([auc[(b, f)] - auc[(a, f)] for f in FAULTS], 0)
            t[f"{a}<{b}"] = {"proby_srednia_roznica": round(float(dt.mean()), 3), "proby_p": sign_flip_p(dt)["p_jednostronne"],
                             "ziaren_na_korzysc_a": int((dt > 0).sum()), "pole_srednia_roznica": round(float(da.mean()), 5),
                             "pole_p": sign_flip_p(da)["p_jednostronne"], "pole_mediana_a_mniejsze": bool(np.median(da) > 0)}
    out["testy"] = t
    if "L2<L4p" in t:
        x = t["L2<L4p"]
        v = {"werdykt": "POTWIERDZONE" if x["proby_srednia_roznica"] > 0 and x["proby_p"] < 0.05 and x["pole_srednia_roznica"] > 0 and x["pole_p"] < 0.05
             else "ODRZUCONE" if x["proby_srednia_roznica"] <= 0 and not x["pole_mediana_a_mniejsze"] else "NIEROZSTRZYGNIĘTE"}
    out["werdykt"] = v
    json.dump(out, open(D / f"analysis_dok96_{stage}.json", "w"), indent=1, ensure_ascii=False)
    for k, s in out["podsumowanie"].items():
        print(k.ljust(8), f"{s['osiagnelo']}/{s['n']}", "mediana", s["mediana"], "J0", s["J0_mediana"], "koniec", s["J_koniec_mediana"], "pole", s["pole_mediana"])
    print(t)
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
