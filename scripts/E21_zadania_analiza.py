"""E21, etap 5: analiza zadań (PREREG Iteracja 122, T4). python scripts/E21_zadania_analiza.py [kat] → <kat>/zadania/analiza.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/E21/bieg") / "zadania"
R = {}
for f in sorted(glob.glob(str(KAT / "S*_s*.json"))):
    r = json.loads(Path(f).read_text())
    R.setdefault(r["seed"], {})[r["scenariusz"][:2]] = r
R = {s: v for s, v in R.items() if len(v) == 2}
ARM = list(dict.fromkeys(q["arm"] for q in next(iter(R.values()))["S3"]["wyniki"]))


def m(a, co="sukces", sc=("S3", "S4"), zad=None):
    return np.array([np.mean([np.mean([q[co] for q in v[s]["wyniki"] if q["arm"] == a and zad in (None, q["zadanie"])]) for s in sc]) for v in R.values()])


d, zad = m("CREATE") - m("K0"), ("obrot", "przejscie", "przeszkoda")
t4 = ci(d, 5 / 3)
o = dict(n=len(R), prob_na_ramie=len(R) * 72, sukces={a: ci(m(a)) for a in ARM}, po_scenariuszach={s: {a: ci(m(a, sc=(s,))) for a in ARM} for s in ("S3", "S4")}, po_zadaniach={a: {z: ci(m(a, zad=z)) for z in zad} for a in ARM}, T4=dict(roznica=t4, spelniony=bool(t4[0] >= 0.05 and t4[1] > 0), wykluczone_0_05=bool(t4[2] < 0.05)),
         CREATE_K0_zadania={z: ci(m("CREATE", zad=z) - m("K0", zad=z)) for z in zad}, minus_K0={a: ci(m(a) - m("K0")) for a in ARM if a != "K0"}, CREATE_minus={a: ci(m("CREATE") - m(a)) for a in ARM if a != "CREATE"}, pchniec={a: float(m(a, "pchniec").mean()) for a in ARM}, naruszenie={a: float(m(a, "naruszenie").mean()) for a in ARM}, plan_ms={a: float(np.median(m(a, "plan_ms"))) for a in ARM}, diag={a: float(m(a, "diag").mean()) for a in ARM})
(KAT / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
for k in ("sukces", "minus_K0", "T4", "CREATE_K0_zadania", "po_scenariuszach", "pchniec", "plan_ms"):
    print(k, json.dumps(o[k], ensure_ascii=False))
