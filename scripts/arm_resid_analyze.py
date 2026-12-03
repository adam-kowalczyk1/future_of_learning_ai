"""Analiza Iteracji 82: sama sieć wobec „PD + sieć” (różne wzmocnienia) po pełnym treningu; koszt w zakresie, poza zakresem i przy jednym
czynniku poza zakresem. Wynik: logs/arm_resid.json"""
import glob
import json

import numpy as np

arms = {"nn": "r82nn", "pd_tuned(4.0,0.2)": "r82pdt", "pd_soft(1.0,0.1)": "r82pds", "pd_stiff(7.0,0.4)": "r82pdh"}
keys = ("in_mean", "nominal", "out_mean", "out_q90", "servo", "one_delay", "one_mass", "one_fric")
out = {}
for name, tag in arms.items():
    rs = [json.load(open(f))["checkpoints"]["600"] for f in sorted(glob.glob(f"logs/{tag}_*_s*.json"))]
    out[name] = {k: {"mean": round(float(np.mean([r[k] for r in rs])), 4), "seeds": [round(r[k], 4) for r in rs]} for k in keys}
    print(name.ljust(20), {k: out[name][k]["mean"] for k in keys}, "| poza zakresem po seedach:", out[name]["out_mean"]["seeds"])
ref = out["nn"]
for name in arms:
    if name != "nn":
        out[name]["gap_vs_nn_pct"] = {k: round((out[name][k]["mean"] / ref[k]["mean"] - 1) * 100, 1) for k in keys}
        sep = min(out[name]["out_mean"]["seeds"]) > max(ref["out_mean"]["seeds"])
        out[name]["full_separation_out"] = bool(sep)
        print(name.ljust(20), "różnica wobec samej sieci [%]:", out[name]["gap_vs_nn_pct"], "| pełna separacja poza zakresem:", sep)
json.dump(out, open("logs/arm_resid.json", "w"), indent=1, ensure_ascii=False)
