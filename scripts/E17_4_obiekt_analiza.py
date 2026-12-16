"""E17-4 dopisek 3 (EKSPLORACYJNIE): analiza testu po zmianie obiektu. → logs/E17/analiza_e174_obiekt.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import KS, ci, iloraz, wzgl  # noqa: E402

pilot = "--pilot" in sys.argv
R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob("logs/E17/e174/" + ("pilot/" if pilot else "") + "obiekt/PR_s*.json"))]
o = dict(n=len(R), wagi_zamrozone=all(r["wagi_zamrozone"] for r in R), obiekty={})
for ob in R[0]["obiekty"]:
    L = {a: np.mean([np.log([r["obiekty"][ob]["blad"][a][d] for r in R]) for d in ("0", "14")], 0) for a in R[0]["obiekty"][ob]["blad"]}
    prz = (L["MIX"] - L["ORACLE"])[:, 0]
    v = dict(ORACLE_wobec_MIX=wzgl(-prz), wobec_MIX={a: [wzgl((L[a] - L["MIX"])[:, i]) for i in range(len(KS))] for a in L if a not in ("MIX", "ORACLE")}, auc=[ci([r["obiekty"][ob]["auc"][i] for r in R]) for i in range(len(KS))])
    v["jest_co_odzyskac"] = v["ORACLE_wobec_MIX"][2] < 0
    v["odzyskane_k5"] = {a: iloraz((L["MIX"] - L[a])[:, 4], prz) for a in v["wobec_MIX"]} if v["jest_co_odzyskac"] else None
    v["uzyteczna"] = {a: v["wobec_MIX"][a][4][2] < 0 for a in v["wobec_MIX"]}
    b = lambda a, d: np.log([np.ravel(r["obiekty"][ob]["blad"][a][d]) for r in R])
    v["po_swiatach_k5"] = {d: dict(ODKRYTY=wzgl(b("ODKRYTY", d)[:, 4] - b("MIX", d)[:, 0]), ORACLE=wzgl(b("ORACLE", d)[:, 0] - b("MIX", d)[:, 0])) for d in ("0", "14")}
    o["obiekty"][ob] = v
    f = lambda x: f"{x[0]:+.2f} [{x[1]:+.2f}; {x[2]:+.2f}]"
    print(f"{ob:18s} ORACLE {f(v['ORACLE_wobec_MIX'])} | k=5 wobec MIX", {a: f(x[4]) for a, x in v["wobec_MIX"].items()}, "| odzyskane ODKRYTY", v["odzyskane_k5"] and f(v["odzyskane_k5"]["ODKRYTY"]), "| AUC", [round(x[0], 2) for x in v["auc"]])
Path("logs/E17/analiza_e174_obiekt" + ("_pilot" if pilot else "") + ".json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
