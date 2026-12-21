"""E30, PO FAKCIE (nie z prerejestracji): ile trafień zabiera samo widzenie (te same cele, idealny pomiar) i jak rośnie błąd śledzenia w kolejnych ruchach celu."""
import json
from pathlib import Path

import numpy as np

from e30_analiza import R, boot, wczytaj

T = {**wczytaj("logs/E30/egzT"), **wczytaj("logs/E30/poT")}; g = lambda w, s, k: float(np.mean([sum(c["trafiony"] for c in o["cele"]) for o in T[w][s] if k == "wszystkie" or f":{k}" in o["nazwa"] or o["nazwa"] == k])); W = dict(roboty={w: len(v) for w, v in T.items()})
for k in ("wszystkie", "P0", "K", "N"):
    W[k] = {w: round(float(np.mean([g(w, s, k) for s in T[w]])), 2) for w in T}
    for a, b in (("ideal", "stare"), ("ideal+Wkotu", "pew+Wkotu"), ("ideal+Wkotu", "ideal")):
        d = [g(a, s, k) - g(b, s, k) for s in sorted(T[a])]; W[k][f"{a} - {b}"] = [round(float(np.median(d)), 2), boot(d)]
for w in ("stare", "pew+Wkotu", "kom+Wkotu"):
    W[f"śledzenie {w}: [mediana px, ≤5 px] po ruchu 1..8"] = {k: [[round(float(np.median(x)), 1), round(float(np.mean(np.array(x) <= 5)), 2)] for i in range(8) for x in [[c["kroki"][i]["sled"] for Z in T[w].values() for o in Z if (o["nazwa"] == k or f":{k}" in o["nazwa"]) for c in o["cele"] if len(c["kroki"]) > i]] if x] for k in ("P0", "K", "N")}
t = json.dumps(W, ensure_ascii=False, indent=1); (R / "logs/E30/po_fakcie.json").write_text(t); print(t.replace("\n    ", " ").replace("\n   ", " "))
