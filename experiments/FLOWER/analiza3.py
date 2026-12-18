"""FLOWER-3: analiza według FLOWER3_PREREGISTRATION.md."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analiza import KAT, ci, naj, para, suk, wez  # noqa: E402

o = {}
for t in "SH":
    for m in ("D", "F0"):
        W = {k: wez("trzeci", t, m, d) for k, d in (("5", "_okno5"), ("20", "_okno20"), ("80", "_okno80"), ("wszystkie", ""))}
        o[f"{t} {m}"] = dict(opis={k: dict(n=len(v), blad=ci([naj(q) for q in v.values()]), sukces=ci([suk(q) for q in v.values()])) for k, v in W.items()}, okno5_minus_wszystkie=para(W["5"], W["wszystkie"], naj), okno20_minus_wszystkie=para(W["20"], W["wszystkie"], naj))
(KAT / "analiza3.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
for k, v in o.items():
    print(k, {a: (b["blad"][0], b["sukces"][0]) for a, b in v["opis"].items()}, "5 − wszystkie", v["okno5_minus_wszystkie"]["roznica"], "p", round(v["okno5_minus_wszystkie"]["p"], 4), "20 − wszystkie", v["okno20_minus_wszystkie"]["roznica"])
