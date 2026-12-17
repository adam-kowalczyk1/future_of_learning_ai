"""E25: klasy A/B/C według reguł z PREREG Iteracji 126. → logs/E25/analiza.json"""
import glob
import json
from pathlib import Path

import numpy as np

K = Path("logs/E25"); RAM = ("obraz", "wspolrzedne", "wzor", "losowy", "symulator")
R = [q for f in sorted(glob.glob(str(K / "pilot/s5*.json"))) for q in json.loads(Path(f).read_text())]
S = sorted({q["seed"] for q in R}); g = np.random.default_rng(0); I = g.integers(len(S), size=(10000, len(S)))
ci = lambda x: [float(np.mean(x)), *np.quantile(np.asarray(x)[I].mean(1), [0.025, 0.975]).tolist()]
zy = lambda z, r, k="sukces": np.array([np.mean([q[k] for q in R if q["seed"] == s and q["zadanie"] == z and q["ram"] == r]) for s in S])
o = dict(zyc=len(S), prob=len(R), zadania={})
for z in dict.fromkeys(q["zadanie"] for q in R):
    d = {r: zy(z, r) for r in RAM if any(q["zadanie"] == z and q["ram"] == r for q in R)}; sym, wsp = d["symulator"].mean(), d["wspolrzedne"].mean(); luka = ci(d["symulator"] - d["wspolrzedne"])
    e = dict({r: ci(v) for r, v in d.items()}, luka_do_symulatora=luka, wiedza=ci(d["wspolrzedne"] - d["wzor"]), oczy=ci(d["wspolrzedne"] - d["obraz"]) if "obraz" in d else None,
             pchniec={r: float(np.mean([q["pchniec"] for q in R if q["zadanie"] == z and q["ram"] == r])) for r in d}, naruszenia={r: float(np.mean([q["naruszenie"] for q in R if q["zadanie"] == z and q["ram"] == r])) for r in d}, bez_czekania={r: float(zy(z, r, "sukces_bez_czekania").mean()) for r in d})
    e["klasa"] = "A" if sym >= .7 and wsp >= .7 else "B" if sym >= .7 and luka[1] > 0 else "C?" if sym < .3 else "między"
    e["wiedza_potrzebna"] = e["wiedza"][1] > 0; e["rozroznia"] = bool(d["losowy"].mean() < .5); o["zadania"][z] = e
o["sondy"] = {}
for f in sorted(glob.glob(str(K / "pilot/sonda_*.json"))):
    q = json.loads(Path(f).read_text()); x = np.array(q["dane"]); o["sondy"][q["co"]] = dict(n=q["n"], uniesienie_max_mm=x[:, 0].max(), uniesione_15mm=float(np.mean(x[:, 1] > 15)), przewrocone=float(np.mean(x[:, 2] > 60)), stoi_i_3cm=float(np.mean((x[:, 2] < 15) & (x[:, 4] > 30))))
U = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(K / "ruch/*_[0-9]*.json")))]
o["ruch"] = {z: dict(sukces=sum(q["sukces"] for q in U if q["zadanie"] == z), n=sum(q["zadanie"] == z for q in U), start=[round(q["blad_na_starcie_mm"], 1) for q in U if q["zadanie"] == z], blad=[round(q["blad_mm"], 1) for q in U if q["zadanie"] == z]) for z in dict.fromkeys(q["zadanie"] for q in U)}
if "dwa klocki" in o["ruch"]:  # miejsce docelowe to za mało: dolny klocek musi leżeć pod górnym
    wieza = lambda s: np.hypot(s[6] - s[13], s[7] - s[14]) < 0.015 and 0.025 < s[8] - s[15] < 0.035
    o["ruch"]["dwa klocki"]["wieza"] = int(sum(wieza(q["slad"][-1]) for q in U if q["zadanie"] == "dwa klocki"))
if (K / "ruch/losowe.json").exists():
    o["ruch_losowy"] = {c: {a: b for a, b in v.items() if a != "dane"} for c, v in json.loads((K / "ruch/losowe.json").read_text()).items()}
(K / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
f3 = lambda v: "%.2f [%.2f; %.2f]" % tuple(v)
for z, e in o["zadania"].items():
    print(f"{z:17s} {e['klasa']:6s}", *[f"{r[:5]} {e[r][0]:.2f}" for r in RAM if r in e], "| wiedza", f3(e["wiedza"]), "| oczy", f3(e["oczy"]) if e["oczy"] else "-", "| ruchów", {r[:3]: round(v, 1) for r, v in e["pchniec"].items()})
print(json.dumps({k: o[k] for k in ("sondy", "ruch", "ruch_losowy") if k in o}, ensure_ascii=False, indent=0))
