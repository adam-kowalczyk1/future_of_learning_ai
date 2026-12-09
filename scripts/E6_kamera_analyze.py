"""Analiza dokładki E6 pod kamerę (Iteracja 99b; napisana przed pomiarem). Użycie: E6_kamera_analyze.py → logs/E6/analysis_kamera.json
J = średnia z d 4–6 (i tarć C1) na obiekcie ruchomym, bez klucza z obróconą kamerą; pary po ziarnie, sign_flip_p jednostronny.
Punkt (FR, LAT) „przechodzi”, gdy na obu ciałach J(DWIE) ≤ 0,80 × J(PLAN) i ≤ 0,80 × J(JEDEN), każde p < 0,01."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p

D = ROOT / "logs" / "E6"
FAMS = ("DWIE", "PLAN", "JEDEN", "PLAN_PKT", "SZYBKA", "KLAS", "KLAS_PLAN")
SIATKI = {"OV9281": (2, (2, 4, 6, 8)), "D415": (3, (2, 6, 10, 13))}


def J(o):
    return float(np.mean([v for k, v in o.items() if k.endswith("_moving") and "obrot" not in k]))


def main():
    out = {"ziarna": list(range(12)), "punkty": {}}
    for cam, (fr, lats) in SIATKI.items():
        for lat in lats:
            pt = {}
            for b in ("C1", "C2"):
                Jm = {L: np.array([J(json.load(open(D / f"kamera_{b}_{L}_s{s}_FR{fr}_LAT{lat}.json"))["oceny"]) for s in range(12)]) for L in FAMS}
                t = lambda a, c: {"stosunek": round(float(np.median(Jm[a]) / np.median(Jm[c])), 4), "p": sign_flip_p(Jm[c] - Jm[a])["p_jednostronne"],
                                  "lepszy_w": int((Jm[a] < Jm[c]).sum())}
                c = {"J": {L: round(float(np.median(x)), 5) for L, x in Jm.items()},
                     "testy": {f"{a}<{c}": t(a, c) for a, c in (("DWIE", "PLAN"), ("DWIE", "JEDEN"), ("KLAS", "DWIE"), ("DWIE", "KLAS"), ("DWIE", "SZYBKA"), ("SZYBKA", "DWIE"))}}
                c["przechodzi"] = all(c["testy"][k]["stosunek"] <= 0.80 and c["testy"][k]["p"] < 0.01 for k in ("DWIE<PLAN", "DWIE<JEDEN"))
                pt[b] = c
            pt["przechodzi"] = pt["C1"]["przechodzi"] and pt["C2"]["przechodzi"]
            out["punkty"][f"{cam}_FR{fr}_LAT{lat}"] = pt
    P = out["punkty"]
    base = {cam: P[f"{cam}_FR{fr}_LAT{lats[0]}"] for cam, (fr, lats) in SIATKI.items()}
    for k, pt in P.items():  # pogorszenie względem punktu biegu głównego (FR 2, LAT 2)
        for b in ("C1", "C2"):
            pt[b]["wzgledem_biegu"] = {L: round(pt[b]["J"][L] / P["OV9281_FR2_LAT2"][b]["J"][L], 3) for L in FAMS}
    ov = [P[f"OV9281_FR2_LAT{lat}"] for lat in SIATKI["OV9281"][1]]
    last = ov[-1]
    pot = all(p["przechodzi"] for p in ov)
    odr = all(last[b]["testy"]["DWIE<PLAN"]["stosunek"] >= 0.95 for b in ("C1", "C2")) or all(last[b]["J"]["JEDEN"] <= last[b]["J"]["DWIE"] for b in ("C1", "C2"))
    out["werdykt"] = "POTWIERDZONE" if pot else "ODRZUCONE" if odr else "NIEROZSTRZYGNIĘTE"
    json.dump(out, open(D / "analysis_kamera.json", "w"), indent=1, ensure_ascii=False)
    for k, pt in P.items():
        print(k, "przechodzi" if pt["przechodzi"] else "NIE przechodzi")
        for b in ("C1", "C2"):
            c = pt[b]
            print("  ", b, {L: round(c["J"][L], 4) for L in ("DWIE", "SZYBKA", "KLAS", "PLAN", "JEDEN")}, "| DWIE/PLAN", c["testy"]["DWIE<PLAN"]["stosunek"], c["testy"]["DWIE<PLAN"]["p"],
                  "| DWIE/JEDEN", c["testy"]["DWIE<JEDEN"]["stosunek"], c["testy"]["DWIE<JEDEN"]["p"], "| KLAS lepsza od DWIE w", c["testy"]["KLAS<DWIE"]["lepszy_w"], "p", c["testy"]["KLAS<DWIE"]["p"],
                  "| DWIE wzgl. biegu ×", c["wzgledem_biegu"]["DWIE"], "KLAS ×", c["wzgledem_biegu"]["KLAS"])
    print("werdykt", out["werdykt"])


if __name__ == "__main__":
    main()
