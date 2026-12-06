"""Dokładka E3 (Iteracja 96): R_rff (płynny kod bez lokalności) wobec R_pop. Reguła: plans/E3.json → dokladka_96.
Użycie: E3b_analyze.py [pilot|main] → logs/E3/analysis_dok96_<etap>.json. Pary po ziarnie w jednym warunku (12), p dokładne."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p, summarize

D = ROOT / "logs" / "E3"
LS, CONDS, BUDGET = ("R_pop", "R_rff", "R_pop_pom", "R_abs", "R_rel"), ("A0", "G1", "G2", "D1", "C"), 10


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    R = {(L, c): [json.load(open(D / f"adapt_{L}_{c}_s{s}.json")) for s in seeds]
         for L in LS for c in CONDS if all((D / f"adapt_{L}_{c}_s{s}.json").exists() for s in seeds)}
    auc = {k: np.array([np.mean(r["curve"]) for r in v]) for k, v in R.items()}
    j0 = {k: np.array([r["curve"][0] for r in v]) for k, v in R.items()}
    out = {"etap": stage, "ziarna": seeds,
           "pole_mediana": {f"{L}|{c}": round(float(np.median(v)), 5) for (L, c), v in auc.items()},
           "J0_mediana": {f"{L}|{c}": round(float(np.median(v)), 5) for (L, c), v in j0.items()},
           "proby": {f"{L}|{c}": summarize([r["proby_do_kryterium"] for r in v], BUDGET) for (L, c), v in R.items()}}
    t = {}
    for a, b in (("R_pop", "R_rff"), ("R_rff", "R_pop_pom"), ("R_rff", "R_abs")):
        for c in CONDS:
            if (a, c) in auc and (b, c) in auc:  # a lepsze = mniejsze pole; różnica b − a > 0
                t[f"{a}<{b}|{c}"] = {"stosunek_median_pola": round(float(np.median(auc[(a, c)]) / np.median(auc[(b, c)])), 4),
                                     "p_pole": sign_flip_p(auc[(b, c)] - auc[(a, c)])["p_jednostronne"],
                                     "p_J0": sign_flip_p(j0[(b, c)] - j0[(a, c)])["p_jednostronne"]}
    out["testy"] = t
    v = {}
    if ("R_pop", "G1") in auc and ("R_rff", "G1") in auc:
        r, p = t["R_pop<R_rff|G1"]["stosunek_median_pola"], t["R_pop<R_rff|G1"]["p_pole"]
        v = {"stosunek_G1": r, "p_G1": p,
             "werdykt": "POTWIERDZONE" if r <= 0.95 and p < 0.05 else "ODRZUCONE" if r >= 1.0 else "NIEROZSTRZYGNIĘTE"}
    out["werdykt"] = v
    # analiza dodatkowa (lekcja z przeglądu): testy zarejestrowane z Iteracji 93 liczone po ziarnach — warunki dzielą ziarna,
    # więc różnice uśrednione po warunkach na ziarno (12 par); brak kryterium → 11
    R2 = {(L, c): [json.load(open(D / f"adapt_{L}_{c}_s{s}.json")) for s in seeds]
          for L in ("R_abs", "R_rel", "R_skrot", "R_pop", "R_pop_pom", "R_dwu", "KLASYKA") for c in CONDS
          if all((D / f"adapt_{L}_{c}_s{s}.json").exists() for s in seeds)}
    tr = lambda L, c: np.array([BUDGET + 1 if r["proby_do_kryterium"] is None else r["proby_do_kryterium"] for r in R2[(L, c)]])
    ar = lambda L, c: np.array([np.mean(r["curve"]) for r in R2[(L, c)]])
    pz = {}
    for a, b, cs in (("R_rel", "R_abs", ("G1", "G2")), ("R_dwu", "R_abs", ("G1", "G2")), ("R_dwu", "R_rel", ("D1",)), ("R_dwu", "R_rel", ("C",)),
                     ("R_skrot", "R_abs", ("G2",)), ("R_pop", "R_abs", ("G1",)), ("R_rel", "R_abs", ("A0",)), ("R_dwu", "KLASYKA", ("G1", "G2", "D1", "C")),
                     ("R_pop", "R_pop_pom", ("G1", "G2"))):
        if all((x, c) in R2 for x in (a, b) for c in cs):
            dt = np.mean([tr(b, c) - tr(a, c) for c in cs], 0)
            da = np.mean([ar(b, c) - ar(a, c) for c in cs], 0)
            pz[f"{a}<{b}|{'+'.join(cs)}"] = {"proby_srednia_roznica": round(float(dt.mean()), 3), "proby_p": sign_flip_p(dt)["p_jednostronne"],
                                             "pole_srednia_roznica": round(float(da.mean()), 5), "pole_p": sign_flip_p(da)["p_jednostronne"]}
    out["po_ziarnach_iteracja_93"] = pz
    json.dump(out, open(D / f"analysis_dok96_{stage}.json", "w"), indent=1, ensure_ascii=False)
    for k in sorted(out["pole_mediana"]):
        print(k.ljust(14), "pole", out["pole_mediana"][k], "J0", out["J0_mediana"][k], "próby", out["proby"][k]["mediana"])
    for k, x in t.items():
        print(k.ljust(22), x)
    print("werdykt", v)
    for k, x in pz.items():
        print("po ziarnach", k.ljust(30), x)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
