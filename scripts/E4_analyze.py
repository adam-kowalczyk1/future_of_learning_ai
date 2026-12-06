"""Analiza E4 według plans/E4.json i prerejestracji. Użycie: E4_analyze.py [pilot|main] → logs/E4/analysis_<etap>.json

Miara wewnętrzna główna: czułość na podmianę historii odczytów (średnia z podmian „wzmocnienie” i „opóźnienie”), mierzona
przed usterką; drugorzędna: R² sondy liniowej. Koszt po usterce: J w zerowym strzale, średnia z 5 usterek.
Korelacje Spearmana po ziarnach × reżimach z kanałem (H_stale, H_wzm, H_opozn, H_szeroko).
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p

D = ROOT / "logs" / "E4"
LEARNERS = ("H_stale", "H_wzm", "H_opozn", "H_szeroko", "BEZ_wzm", "POM_wzm", "OBCA_wzm")
H_REG = ("H_stale", "H_wzm", "H_opozn", "H_szeroko")
FAULTS = ("U1", "U4", "U2", "U3", "U5")


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    R = {}
    for L in LEARNERS:
        fs = [D / f"E4_{L}_s{s}.json" for s in seeds]
        if all(f.exists() for f in fs):
            R[L] = [json.load(open(f)) for f in fs]
    sens = {L: np.array([np.mean(list(r["czulosc"].values())) for r in v]) for L, v in R.items()}
    sens_w = {L: np.array([r["czulosc"]["wzm"] for r in v]) for L, v in R.items()}
    r2 = {L: {k: np.array([r["sonda_r2"][k] for r in v]) for k in ("wzm", "opozn")} for L, v in R.items()}
    j0 = {L: {f: np.array([r["J_zero"][f] for r in v]) for f in FAULTS} for L, v in R.items()}
    j1 = {L: {f: np.array([r["J_po_1_probie"][f] for r in v]) for f in FAULTS} for L, v in R.items()}
    jp = {L: np.array([r["J_przed"] for r in v]) for L, v in R.items()}
    out = {"etap": stage, "ziarna": seeds, "ref": json.load(open(D / "ref.json")) if (D / "ref.json").exists() else None}
    out["mediany"] = {L: {"czulosc": round(float(np.median(sens[L])), 4), "czulosc_wzm": round(float(np.median(sens_w[L])), 4),
                          "r2_wzm": round(float(np.median(r2[L]["wzm"])), 4), "r2_opozn": round(float(np.median(r2[L]["opozn"])), 4),
                          "J_przed": round(float(np.median(jp[L])), 5),
                          "J_zero": {f: round(float(np.median(j0[L][f])), 5) for f in FAULTS},
                          "J_po_1": {f: round(float(np.median(j1[L][f])), 5) for f in FAULTS}} for L in R}

    def less(a, b):  # p, że a < b (pary po ziarnie)
        return sign_flip_p(np.asarray(b) - np.asarray(a))["p_jednostronne"]

    tests = {}
    for f in FAULTS:
        for a, b in (("H_wzm", "H_stale"), ("H_wzm", "BEZ_wzm"), ("H_opozn", "H_stale"), ("H_opozn", "BEZ_wzm"), ("H_wzm", "OBCA_wzm"), ("H_wzm", "POM_wzm")):
            if a in R and b in R:
                tests[f"{a}<{b}|{f}"] = {"rozn_mediana": round(float(np.median(j0[b][f] - j0[a][f])), 5), "p": less(j0[a][f], j0[b][f])}
    out["testy_J_zero"] = tests
    corr = None
    if all(L in R for L in H_REG):
        x_in = np.concatenate([sens[L] for L in H_REG])
        x_r2 = np.concatenate([(r2[L]["wzm"] + r2[L]["opozn"]) / 2 for L in H_REG])
        x_pre = np.concatenate([jp[L] for L in H_REG])
        y = np.concatenate([np.mean([j0[L][f] for f in FAULTS], 0) for L in H_REG])
        corr = {"rho_czulosc": round(spearman(x_in, y), 3), "rho_r2": round(spearman(x_r2, y), 3), "rho_J_przed": round(spearman(x_pre, y), 3), "n": len(y)}
    out["korelacje"] = corr
    v = {}
    if all(L in R for L in ("H_stale", "H_wzm", "H_opozn", "BEZ_wzm", "POM_wzm")) and corr:
        floor_s, floor_r = float(np.quantile(sens["POM_wzm"], 0.95)), float(np.quantile(r2["POM_wzm"]["wzm"], 0.95))
        out["progi_z_POM"] = {"czulosc_95": round(floor_s, 4), "r2_wzm_95": round(floor_r, 4)}
        m = out["mediany"]
        v["i"] = m["H_stale"]["czulosc"] < floor_s and m["H_stale"]["r2_wzm"] < floor_r and m["H_wzm"]["czulosc"] > floor_s and m["H_wzm"]["r2_wzm"] > floor_r
        fam_w = tests["H_wzm<H_stale|U1"]["p"] < 0.05 and tests["H_wzm<BEZ_wzm|U1"]["p"] < 0.05
        fam_o = tests["H_opozn<H_stale|U4"]["p"] < 0.05 and tests["H_opozn<BEZ_wzm|U4"]["p"] < 0.05
        v["ii"] = bool(fam_w or fam_o)
        v["iii"] = abs(corr["rho_czulosc"]) > abs(corr["rho_J_przed"]) and abs(corr["rho_czulosc"]) >= 0.3
        v["a"] = abs(m["H_stale"]["czulosc_wzm"] - m["H_wzm"]["czulosc_wzm"]) < 0.2 * abs(m["H_wzm"]["czulosc_wzm"])
        v["b"] = abs(corr["rho_czulosc"]) < 0.3
        v["c"] = m["H_wzm"]["J_zero"]["U1"] > 0.95 * m["BEZ_wzm"]["J_zero"]["U1"]
        v["werdykt"] = "POTWIERDZONE" if v["i"] and v["ii"] and v["iii"] else "ODRZUCONE" if v["a"] or v["b"] or v["c"] else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    json.dump(out, open(D / f"analysis_{stage}.json", "w"), indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    for L, m in out["mediany"].items():
        print(L.ljust(10), "czułość", m["czulosc"], "(wzm", m["czulosc_wzm"], ") R² wzm/opóźn", m["r2_wzm"], m["r2_opozn"], "J przed", m["J_przed"], "J0", m["J_zero"])
    print("korelacje", corr)
    print({k: x for k, x in tests.items() if x["p"] < 0.05})
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
