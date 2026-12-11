"""Podsumowanie logs/E1/gdzie_dane.json → logs/E1/gdzie_analiza.json (mediana po oknach, potem średnia po 12 ziarnach)."""
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "logs" / "E1"
W = json.loads((OUT / "gdzie_dane.json").read_text())
sr = lambda x: None if not (y := [v for v in x if v is not None]) else round(float(np.mean(y)), 3)
wyn = dict(zgodnych=sum(w["zgodna"] for w in W), biegow=len(W))
X = [w for w in W if w["fault"] == "U1"]  # gaworzenie to samo dla każdej usterki
wyn["przyklady_z_gaworzenia"] = dict(odleglosc_cm={n: [sr([x["przyklady_odl"][i] for x in X]), sr([x["przyklady_odl"][i] / sum(x["przyklady_odl"]) for x in X])] for i, n in enumerate(("<1", "1–3", ">3"))},
                                     korekta_Nm={n: [sr([x["przyklady_kor"][i] for x in X]), sr([x["przyklady_kor"][i] / sum(x["przyklady_kor"]) for x in X])] for i, n in enumerate(("<0,1", "0,1–0,3", ">0,3"))})
for k in sorted({k for w in W for k in w if "|" in k}):
    for f in ("U1", "U2", "U6"):
        Y = [w[k] for w in W if w["fault"] == f]
        if k.startswith("nowe") and f != "U1":
            continue
        if k.endswith("czas"):
            wyn[f"{k}|{f}"] = [sr([y[i] for y in Y]) for i in range(3)]
        else:
            wyn[f"{k}|{f}"] = [dict(okien=sr([y[i][0] for y in Y]), blad_mm=sr([y[i][1] for y in Y]), ruch_mm=sr([y[i][2] for y in Y]), wzgledny=sr([y[i][3] for y in Y])) for i in range(3)]
(OUT / "gdzie_analiza.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
for k, v in wyn.items():
    print(k, v if not isinstance(v, list) or not isinstance(v[0], dict) else " | ".join(f"n {x['okien']:.0f} błąd {x['blad_mm']} mm ruch {x['ruch_mm']} mm wzgl {x['wzgledny']}" if x["okien"] else "—" for x in v))
