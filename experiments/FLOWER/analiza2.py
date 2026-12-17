"""FLOWER-2: analiza według FLOWER2_PREREGISTRATION.md (po wynikach S, nowe ziarna)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analiza import KAT, ci, naj, para, suk, wez  # noqa: E402

o = dict(opis={}, pary={}, dlugi={}, poprawka={})
D = {m: wez("drugi", "S", m) for m in ("A", "B2", "D", "F0", "F1", "FT", "FO", "BG", "Z", "G")}; D["F0 bez pustych"] = wez("drugi", "S", "F0", "_bez_pustych"); D["F0 krótka"] = wez("drugi", "S", "F0", "_krotka")
for m, v in D.items():
    o["opis"][m] = dict(n=len(v), blad=ci([naj(q) for q in v.values()]), sukces=ci([suk(q) for q in v.values()]), slad=ci([np.mean(q["slad"]) for q in v.values()]), nowe=ci([np.mean(q["nowe_model"]) for q in v.values()]), wiedza_rys=ci([q["wiedza_rysowanie"] for q in v.values()]))
for a, b in [("F0", x) for x in ("F1", "D", "FT", "FO", "BG", "B2", "Z", "G", "A", "F0 bez pustych", "F0 krótka")] + [("BG", "B2"), ("D", "A"), ("F1", "A")]:
    o["pary"][f"{a} − {b}"] = dict(blad=para(D[a], D[b], naj), sukces=para(D[a], D[b], suk))
for m in ("A", "B2", "D", "G", "Z", "F0"):
    v = wez("dlugi", "S", m); E = np.array([np.minimum.accumulate(q["e"]) for q in v.values()])
    if len(E):
        o["dlugi"][m] = dict(n=len(E), **{f"po_{k}": ci(E[:, k - 1]) for k in (400, 800, 1500)}, sukces_1500=ci((E[:, -1] < 0.1).astype(float)))
for t in "WSLH":
    P, F = wez("poprawka", t, "D"), wez("glowny", t, "F")
    if P:
        o["poprawka"][t] = dict(D=ci([naj(q) for q in P.values()]), sukces=ci([suk(q) for q in P.values()]), F_minus_D=para(F, P, naj), D_minus_A=para(P, wez("glowny", t, "A"), naj))
(KAT / "analiza2.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
for k, v in o["opis"].items():
    print(f"{k:16s} błąd {v['blad']} sukces {v['sukces']} ślad {v['slad'][0]} nowe {v['nowe'][0]}")
for k, v in o["pary"].items():
    print(f"{k:22s} błąd {v['blad']['roznica']} p {v['blad']['p']:.4f} sukces {v['sukces']['roznica']}")
for k, v in {**o["dlugi"], **o["poprawka"]}.items():
    print(k, v)
