"""Analiza E6 według plans/E6.json (napisana przed pilotem). Użycie: E6_analyze.py [pilot|main] → logs/E6/analysis_<etap>.json
J = średnia z d 4–6 (i tarć C1) na obiekcie ruchomym 0,5 Hz; pary po ziarnie, sign_flip_p dokładny, jednostronny.
Dopisane po biegu głównym (Iteracja 99): zarejestrowane J ruchome niechcący obejmuje też klucz d5_obrot15_moving (kamera
obrócona, 1 z 10 składników). „E6_analyze.py main obrot” liczy to samo bez kluczy z „obrot” → analysis_main_bez_obrot.json;
bez trzeciego argumentu analiza jest taka jak zarejestrowana."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p, summarize

D = ROOT / "logs" / "E6"
FAMS = ("DWIE", "PLAN", "JEDEN", "PLAN_PKT", "SZYBKA", "KLAS", "KLAS_PLAN")
SKIP = ""  # fragment klucza pomijany w J; "" = analiza zarejestrowana


def J(o, suffix, d=None):
    return float(np.mean([v for k, v in o.items() if k.endswith(suffix) and k.startswith("d") and (d is None or k.startswith(f"d{d}_"))
                          and not (SKIP and SKIP in k)]))


def main(stage="main", skip=""):
    global SKIP
    SKIP = skip
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    out, v = {"etap": stage, "ziarna": seeds, "ciala": {}}, {}
    for b in ("C1", "C2"):
        R = {}
        for L in FAMS:
            fs = [D / f"E6_{b}_{L}_s{s}.json" for s in seeds]
            if all(f.exists() for f in fs):
                R[L] = [json.load(open(f))["oceny"] for f in fs]
        if not R:
            continue
        Jm = {L: np.array([J(o, "_moving") for o in r]) for L, r in R.items()}
        Js = {L: np.array([J(o, "_static") for o in r]) for L, r in R.items()}
        if "DWIE" in R:
            Jm["PRZECIETY"] = np.array([J(o, "_moving_przeciety") for o in R["DWIE"]])
            Jm["ATRAPY"] = np.array([J(o, "_moving_atrapy") for o in R["DWIE"]])
        med = lambda x: round(float(np.median(x)), 5)
        c = {"J_ruchomy": {L: med(x) for L, x in Jm.items()}, "J_nieruchomy": {L: med(x) for L, x in Js.items()},
             "J_obrot15": {L: med([o["d5_obrot15_moving"] for o in r]) for L, r in R.items()},
             "nachylenie_d6_minus_d4": {L: med([J(o, "_moving", 6) - J(o, "_moving", 4) for o in r]) for L, r in R.items()}}

        def test(a, bb):
            if a in Jm and bb in Jm:
                return {"stosunek": round(float(np.median(Jm[a]) / np.median(Jm[bb])), 4), "p": sign_flip_p(Jm[bb] - Jm[a])["p_jednostronne"]}

        t = {f"{a}<{bb}": test(a, bb) for a, bb in (("DWIE", "PLAN"), ("DWIE", "JEDEN"), ("DWIE", "KLAS"), ("KLAS", "DWIE"),
                                                    ("PLAN_PKT", "PLAN"), ("PLAN", "PLAN_PKT"), ("DWIE", "SZYBKA"), ("JEDEN", "PLAN"),
                                                    ("PLAN", "PRZECIETY"), ("PLAN", "ATRAPY"), ("KLAS", "KLAS_PLAN"))}
        c["testy"] = {k: x for k, x in t.items() if x}
        if "DWIE" in Js and "PLAN" in Js:
            c["kontrola_negatywna_nieruchomy_DWIE_do_PLAN"] = round(float(np.median(Js["DWIE"]) / np.median(Js["PLAN"])), 4)
        A = {}
        for L in ("KLAS", "DWIE") + FAMS[1:5]:
            fs = [D / f"adapt_E6_{b}_{L}_s{s}.json" for s in seeds]
            if all(f.exists() for f in fs):
                rs = [json.load(open(f)) for f in fs]
                A[L] = summarize([r["proby_do_kryterium"] for r in rs], 10) | {
                    "J0_mediana": med([r["curve"][0] for r in rs]), "J1_mediana": med([r["curve"][1] for r in rs]),
                    "pole_mediana": med([np.mean(r["curve"]) for r in rs]), "surowe": [r["proby_do_kryterium"] for r in rs]}
        c["proby_po_zmianie"] = A
        out["ciala"][b] = c
        if "DWIE<PLAN" in c["testy"] and "DWIE<JEDEN" in c["testy"]:
            a1, a2 = c["testy"]["DWIE<PLAN"], c["testy"]["DWIE<JEDEN"]
            v[b] = {"szybka_droga_pomaga": a1["stosunek"] <= 0.80 and a1["p"] < 0.01, "lepsza_od_jednego": a2["stosunek"] <= 0.80 and a2["p"] < 0.01,
                    "szybka_nie_pomaga": a1["stosunek"] >= 0.95, "jeden_rowny": float(np.median(Jm["JEDEN"])) <= float(np.median(Jm["DWIE"]))}
    if len(v) == 2:
        pot = all(x["szybka_droga_pomaga"] and x["lepsza_od_jednego"] for x in v.values())
        odr = all(x["szybka_nie_pomaga"] for x in v.values()) or all(x["jeden_rowny"] for x in v.values())
        v["werdykt"] = "POTWIERDZONE" if pot else "ODRZUCONE" if odr else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    json.dump(out, open(D / f"analysis_{stage}{'_bez_' + skip if skip else ''}.json", "w"), indent=1, ensure_ascii=False)
    for b, c in out["ciala"].items():
        print(b, "J ruchomy", c["J_ruchomy"])
        print("   nieruchomy", c["J_nieruchomy"], "| obrót 15°", c["J_obrot15"])
        print("   nachylenie d6−d4", c["nachylenie_d6_minus_d4"], "| DWIE/PLAN nieruchomy", c.get("kontrola_negatywna_nieruchomy_DWIE_do_PLAN"))
        for k, x in c["testy"].items():
            print("  ", k.ljust(20), x)
        print("   próby", {k: (x["mediana"], x["osiagnelo"], x["J1_mediana"]) for k, x in c["proby_po_zmianie"].items()})
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
