"""E22-0: niezależne przeliczenie najważniejszych liczb z plików surowych (bez kodu analizy) i rozkład powodów porażki. → logs/E22/diagnoza/sprawdzenie.json"""
import json
from collections import defaultdict
from pathlib import Path

K, M = Path("logs/E22/diagnoza"), Path("logs/E21/bieg/zadania")
ziarna, T = range(480, 504), ("obecny", "stała", "oceniona", "idealna wielkość", "pełna")
n, o = defaultdict(lambda: defaultdict(list)), {}
naj = 0
for s in ziarna:
    for sc in ("S3", "S4"):
        L = [dict(q, tryb="obecny") for q in json.loads((M / f"{sc}_s{s}.json").read_text())["wyniki"] if q["arm"] == "CREATE" and q["konf"] == 0]
        L += json.loads((K / f"g_{sc}_s{s}.json").read_text())["wyniki"]
        for q in L:
            naj = max(naj, q["pchniec"]); n[q["tryb"]][s].append(q)
for t in T:
    W = [q for v in n[t].values() for q in v]
    assert len(W) == 864 and len({len(v) for v in n[t].values()}) == 1, (t, len(W))
    p = [q for q in W if not q["sukces"]]
    o[t] = dict(prob=len(W), sukces=sum(q["sukces"] for q in W) / len(W), naruszenie=sum(q["naruszenie"] for q in W) / len(W),
                porazka_bez_naruszenia=sum(not q["naruszenie"] for q in p) / len(W), w_tym_na_limicie_pchniec=sum(not q["naruszenie"] and q["pchniec"] == naj for q in p) / len(W),
                pchniec=sum(q["pchniec"] for q in W) / len(W))
o["limit_pchniec_z_danych"] = naj
for a, b in (("idealna wielkość", "stała"), ("stała", "obecny"), ("oceniona", "stała")):
    d = [sum(q["sukces"] for q in n[a][s]) / 36 - sum(q["sukces"] for q in n[b][s]) / 36 for s in ziarna]
    o[f"{a} − {b}"] = dict(srednia=sum(d) / 24, ziaren_na_plus=sum(x > 0 for x in d), ziaren_na_minus=sum(x < 0 for x in d))
(K / "sprawdzenie.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
for k, v in o.items():
    print(k, v if isinstance(v, int) else {a: round(b, 3) for a, b in v.items()})
