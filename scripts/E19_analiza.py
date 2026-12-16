"""E19: analiza wg PREREG Iteracja 119. python scripts/E19_analiza.py [--pilot] → logs/E19/analiza_e19.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci, iloraz  # noqa: E402

KAT, ZAD, SW = Path("logs/E19"), ("obrot", "przejscie", "przeszkoda"), (0, 14)
P = 5 / 3  # 98,3%


def werdykt(p1, p2, p3):
    if p1[1] > 0 and p1[0] >= 0.20 and p2[1] > 0 and p3 is not None and p3[1] > 0.5:
        return "POTWIERDZONE"
    return "ODRZUCONE" if p2[2] < 0.05 else "NIEROZSTRZYGNIĘTE"


def main(pilot=False):
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str((KAT / "pilot" if pilot else KAT) / "s*.json")))]
    R = [r for r in R if r["czasy"].get("calosc")]
    arms = [a for a in ("ODK1000", "MIX1000", "MIX200", "WIELOMIAN1000", "ODK4000", "NIEUCZONY", "HEUR", "ODK1000_H1", "HEUR_H1", "LOSOWY", "BOGATY") if a in R[0]["wyniki"]]

    def miara(r, arm, f, zad=ZAD, sw=SW, konf=99):
        return float(np.mean([np.mean([f(q["proby"]) for q in r["wyniki"][arm] if q["zadanie"] == z and q["deg"] == s and q["konf"] < konf]) for z in zad for s in sw]))
    pierwsza, trzy = lambda p: p[0]["sukces"], lambda p: any(x["sukces"] for x in p)
    M = {a: np.array([miara(r, a, pierwsza) for r in R]) for a in arms}
    o = dict(n=len(R), pierwsza_proba={a: ci(v) for a, v in M.items()}, do_3_prob={a: ci([miara(r, a, trzy) for r in R]) for a in arms}, zysk_z_kolejnych={a: ci([miara(r, a, trzy) - miara(r, a, pierwsza) for r in R]) for a in arms},
             naruszenia={a: ci([miara(r, a, lambda p: p[0]["naruszenie"]) for r in R]) for a in arms}, pchniec={a: ci([miara(r, a, lambda p: p[0]["pchniec"]) for r in R]) for a in arms}, plan_ms={a: float(np.median([miara(r, a, lambda p: p[0]["plan_ms"]) for r in R])) for a in arms},
             po_zadaniach={a: {f"{z}|{s}": ci([miara(r, a, pierwsza, (z,), (s,)) for r in R]) for z in ZAD for s in SW} for a in arms}, po_zadaniu={a: {z: ci([miara(r, a, pierwsza, (z,)) for r in R]) for z in ZAD} for a in arms}, po_swiecie={a: {str(s): ci([miara(r, a, pierwsza, ZAD, (s,)) for r in R]) for s in SW} for a in arms})
    G = [r for r in R if "PRAWDA" in r["wyniki"]]
    pr = np.array([miara(r, "PRAWDA", pierwsza) for r in G])
    o["prawda"] = dict(n=len(G), pierwsza_proba=ci(pr), po_zadaniu={z: ci([miara(r, "PRAWDA", pierwsza, (z,)) for r in G]) for z in ZAD}, po_swiecie={str(s): ci([miara(r, "PRAWDA", pierwsza, ZAD, (s,)) for r in G]) for s in SW}, te_same_konfiguracje={a: ci([miara(r, a, pierwsza, konf=4) for r in G]) for a in arms})
    p1, p2 = ci(M["ODK1000"] - M["NIEUCZONY"], P), ci(M["ODK1000"] - M["HEUR"], P)
    p3 = iloraz([miara(r, "ODK1000", pierwsza, konf=4) for r in G], pr, P) if pr.mean() > 0 else None
    o["kryteria"] = dict(P1=p1, P2=p2, P3=p3, werdykt=werdykt(p1, p2, p3))
    o["roznice"] = {f"ODK1000 - {a}": ci(M["ODK1000"] - M[a]) for a in arms if a != "ODK1000"}
    o["roznice_14st"] = {f"ODK1000 - {a}": ci([miara(r, "ODK1000", pierwsza, ZAD, (14,)) - miara(r, a, pierwsza, ZAD, (14,)) for r in R]) for a in arms if a != "ODK1000"}
    if "HEUR_H1" in M:
        o["model_x_planista"] = dict(planowanie_dla_modelu=ci(M["ODK1000"] - M["ODK1000_H1"]), planowanie_dla_wzoru=ci(M["HEUR"] - M["HEUR_H1"]), model_przy_H4=ci(M["ODK1000"] - M["HEUR"]), model_przy_H1=ci(M["ODK1000_H1"] - M["HEUR_H1"]))
    o["zasoby"] = dict(godziny_procesow=sum(r["czasy"]["calosc"] for r in R) / 3600, min_na_ziarno=float(np.mean([r["czasy"]["calosc"] for r in R])) / 60, rss_max_mb=max(r["rss_mb"] for r in R), trening_s={k: float(np.nanmedian([r["czasy"].get(k, np.nan) for r in R])) for k in ("trening_A1000", "trening_A")})
    Path("logs/E19/analiza_e19" + ("_pilot" if pilot else "") + ".json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    f = lambda v: f"{v[0]:.2f} [{v[1]:.2f}; {v[2]:.2f}]"
    print("n =", o["n"], "| PRAWDA n =", len(G), f(o["prawda"]["pierwsza_proba"]), {z: round(v[0], 2) for z, v in o["prawda"]["po_zadaniu"].items()})
    for a in arms:
        print(f"{a:11s} 1. próba {f(o['pierwsza_proba'][a])} do 3 prób {f(o['do_3_prob'][a])} naruszenia {o['naruszenia'][a][0]:.2f} pchnięć {o['pchniec'][a][0]:.1f} plan {o['plan_ms'][a]:.0f} ms |", {k: round(v[0], 2) for k, v in o["po_zadaniach"][a].items()})
    for k in ("kryteria", "roznice", "roznice_14st", "model_x_planista"):
        print(k, {a: (v if isinstance(v, str) or v is None else np.round(v, 3).tolist()) for a, v in o.get(k, {}).items()})
    print(o["zasoby"])


def test():
    assert werdykt([0.4, 0.3, 0.5], [0.1, 0.02, 0.2], [0.8, 0.6, 1]) == "POTWIERDZONE" and werdykt([0.4, 0.3, 0.5], [0.0, -0.03, 0.04], [0.8, 0.6, 1]) == "ODRZUCONE"
    assert werdykt([0.4, 0.3, 0.5], [0.05, -0.03, 0.1], [0.8, 0.6, 1]) == "NIEROZSTRZYGNIĘTE" == werdykt([0.1, 0.05, 0.2], [0.1, 0.02, 0.2], [0.8, 0.6, 1])


if __name__ == "__main__":
    test()
    main("--pilot" in sys.argv)
