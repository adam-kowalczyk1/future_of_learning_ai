"""Zestawienie części C (opisowo). python rozklad_analiza.py KATALOG"""
import json
import sys
from pathlib import Path

import numpy as np

W = {f.stem: json.load(open(f)) for f in sorted((Path(__file__).resolve().parents[2] / sys.argv[1]).glob("s*.json"))}
# mediana w robocie, potem mediana po robotach
md = lambda sel, get: (lambda x: round(float(np.median(x)), 3) if x else None)([float(np.median([get(w) for w in ws if sel(w)])) for ws in W.values() if any(sel(w) for w in ws)])
gr = dict(dom=lambda w: w["swiat"] == "P0", kamera=lambda w: ":K" in w["swiat"], napedy=lambda w: ":N" in w["swiat"]); out = dict(roboty=len(W))
for g, sel in gr.items():
    out[g] = dict(zero_px=md(sel, lambda w: w["zero"]), blad_wzgl_J_w5c=md(sel, lambda w: w["blad_Jw"]), blad_wzgl_J_sondy=md(sel, lambda w: w["blad_Js"]), ro_w5c=md(sel, lambda w: w["ro_w5"]), ro_sondy=md(sel, lambda w: w["ro_s"]), ro_prawdziwy=md(sel, lambda w: w["ro_p"]),
                  udzial_ro_ponizej_1=dict(w5c=round(float(np.mean([w["ro_w5"] < 1 for ws in W.values() for w in ws if sel(w)])), 2), sondy=round(float(np.mean([w["ro_s"] < 1 for ws in W.values() for w in ws if sel(w)])), 2)),
                  bledy_px_wg_kroku={str(L): dict(przesuniecie=md(sel, lambda w: w["ruchy"][i][1]), w5c=md(sel, lambda w: w["ruchy"][i][2]), w5c_zakotwiczony=md(sel, lambda w: w["ruchy"][i][3]), sondy=md(sel, lambda w: w["ruchy"][i][4])) for i, L in enumerate((0.05, 0.1, 0.2, 0.4))})
out["dryf_J_wg_oddalenia"] = {str(L): md(lambda w: True, lambda w: w["dryf"][i][1]) for i, L in enumerate((0.1, 0.2, 0.4))}
print(json.dumps(out, ensure_ascii=False, indent=1))
