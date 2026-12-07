"""Analiza E5c według plans/E5c.json (napisana przed pilotem). Użycie: E5c_analyze.py [pilot|main] → logs/E5c/analysis_<etap>.json
J = średnia z d 4–6 (i tarć C1) na celu ruchomym 0,5 Hz, M = 100; pary po ziarnie, sign_flip_p dokładny."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p, summarize

D, M, KS = ROOT / "logs" / "E5c", 100, (1, 2, 4, 8)
FAMS = ("UCZ", "JEDEN", "KLAS", "KLAS_KW")


def J(o, task, suffix=""):
    return float(np.mean([v for k, v in o.items() if k.endswith(f"_{task}{suffix}")]))


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    out, v = {"etap": stage, "ziarna": seeds, "ciala": {}}, {}
    for b in ("C1", "C2"):
        R = {}
        for L in FAMS + ("BEZ_PLANU",):
            for K in ((1,) if L == "BEZ_PLANU" else KS):
                fs = [D / f"E5c_{b}_{L}_K{K}_M{M}_s{s}.json" for s in seeds]
                if all(f.exists() for f in fs):
                    R[(L, K)] = [json.load(open(f))["oceny"] for f in fs]
        if not R:
            continue
        Jm = {k: np.array([J(o, "moving") for o in r]) for k, r in R.items()}
        Js = {k: np.array([J(o, "static") for o in r]) for k, r in R.items()}
        med = lambda x: round(float(np.median(x)), 5)
        c = {"J_ruchomy": {f"{L}_K{K}": med(x) for (L, K), x in Jm.items()}, "J_nieruchomy": {f"{L}_K{K}": med(x) for (L, K), x in Js.items()}}
        t = {}

        def test(a, bb):
            if a in Jm and bb in Jm:
                return {"stosunek": round(float(np.median(Jm[a]) / np.median(Jm[bb])), 4), "p": sign_flip_p(Jm[bb] - Jm[a])["p_jednostronne"]}
        for K in KS:
            for a, bb in ((("UCZ", K), ("JEDEN", K)), (("UCZ", K), ("KLAS", K)), (("UCZ", K), ("UCZ", 1)), (("JEDEN", K), ("JEDEN", 1))):
                r = test(a, bb)
                if r:
                    t[f"{a[0]}_K{a[1]}<{bb[0]}_K{bb[1]}"] = r
        if ("UCZ", 8) in Jm and ("BEZ_PLANU", 1) in Jm:
            t["UCZ_K8<BEZ_PLANU"] = test(("UCZ", 8), ("BEZ_PLANU", 1))
        c["testy"] = t
        c["K_gwiazdka"] = {}
        for L in FAMS:
            if all((L, K) in Jm for K in KS):
                ok = [K for K in KS if np.median(Jm[(L, K)]) <= 1.05 * np.median(Jm[(L, 8)])]
                c["K_gwiazdka"][L] = min(ok)
        if all(("UCZ", K) in Js for K in KS):
            m = [np.median(Js[("UCZ", K)]) for K in KS]
            c["kontrola_negatywna_rozrzut_K_UCZ"] = round(float(max(m) / min(m)), 4)
        c["atrapy_UCZ"] = {f"K{K}": round(float(np.median([J(o, "moving", "_atrapy") for o in R[("UCZ", K)]]) / np.median(Jm[("UCZ", K)])), 4)
                           for K in KS if ("UCZ", K) in R}
        A = {}
        for L in ("UCZ", "JEDEN", "KLAS"):
            for K in KS:
                fs = [D / f"adapt_E5c_{b}_{L}_K{K}_M{M}_s{s}.json" for s in seeds]
                if all(f.exists() for f in fs):
                    rs = [json.load(open(f)) for f in fs]
                    A[f"{L}_K{K}"] = summarize([r["proby_do_kryterium"] for r in rs], 10) | {
                        "J1_mediana": med([r["curve"][1] for r in rs]), "pole_mediana": med([np.mean(r["curve"]) for r in rs]),
                        "surowe": [r["proby_do_kryterium"] for r in rs]}
        c["proby_po_zmianie"] = A
        out["ciala"][b] = c
        if "UCZ_K8<UCZ_K1" in t and "UCZ_K8<JEDEN_K8" in t:
            a1, a2 = t["UCZ_K8<UCZ_K1"], t["UCZ_K8<JEDEN_K8"]
            v[b] = {"bogatszy_plan_pomaga": a1["stosunek"] <= 0.80 and a1["p"] < 0.01, "plan_lepszy_od_kawalka": a2["stosunek"] <= 0.80 and a2["p"] < 0.01,
                    "bogatszy_nie_pomaga": a1["stosunek"] >= 0.95, "kawalek_rowny": float(np.median(Jm[("JEDEN", 8)])) <= float(np.median(Jm[("UCZ", 8)]))}
    if len(v) == 2:
        pot = all(x["bogatszy_plan_pomaga"] and x["plan_lepszy_od_kawalka"] for x in v.values())
        odr = all(x["bogatszy_nie_pomaga"] for x in v.values()) or all(x["kawalek_rowny"] for x in v.values())
        v["werdykt"] = "POTWIERDZONE" if pot else "ODRZUCONE" if odr else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    D.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(D / f"analysis_{stage}.json", "w"), indent=1, ensure_ascii=False)
    for b, c in out["ciala"].items():
        print(b, "J ruchomy", c["J_ruchomy"])
        print("   K*", c["K_gwiazdka"], "| atrapy UCZ", c["atrapy_UCZ"], "| rozrzut K na nieruchomym", c.get("kontrola_negatywna_rozrzut_K_UCZ"))
        for k, x in c["testy"].items():
            print("  ", k.ljust(22), x)
        print("   próby", {k: (x["mediana"], x["osiagnelo"], x["J1_mediana"]) for k, x in c["proby_po_zmianie"].items()})
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
