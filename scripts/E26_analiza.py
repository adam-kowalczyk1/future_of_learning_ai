"""E26, etap 1: porównanie na egzaminie. python scripts/E26_analiza.py [plik egzaminu] → analiza.json obok. Przedziały: losowanie ruchów egzaminu, jeden robot, więc nic nie mówią o innych robotach."""
import json
import sys
from pathlib import Path

import numpy as np

F = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/E26/etap1/egzamin_s144.json"); E = json.loads(F.read_text()); g = np.random.default_rng(0); o = dict(zycia=E["zycia"], wyniki={}, testy={})
ci = lambda d: [float(np.mean(d)), *np.quantile(d[g.integers(len(d), size=(10000, len(d)))].mean(1), [0.025, 0.975]).tolist()]
for nm, q in E["proby"].items():
    k, R = np.array(q["rodzaj"]), np.array(q["ruszyl"]); W = [a for a in q if a not in ("rodzaj", "ruszyl")]
    for kat in ("przesunięty", "przewrócony", "uniesiony", "nietknięty"):
        i = (k == kat) & (R if kat != "nietknięty" else True)
        if i.sum() < 5:
            continue
        e = {w: {c: np.array(q[w][c])[i] for c in ("po_05s", "koniec")} for w in W}; o["wyniki"][f"{nm}: {kat}"] = dict(n=int(i.sum()), **{w: {c: float(v.mean()) for c, v in e[w].items()} for w in W})
        naj = {c: min(("regula ciekawosc", "regula z chwytem", "nic"), key=lambda w: e[w][c].mean()) for c in ("po_05s", "koniec")}  # najmocniejszy przeciwnik bez nauki
        o["testy"][f"{nm}: {kat}"] = {c: dict(wobec=n, roznica=ci(e["model ciekawosc"][c] - e[n][c]), wzglednie=float(e["model ciekawosc"][c].mean() / e[n][c].mean() - 1), ciekawosc_minus_oslep=ci(e["model ciekawosc"][c] - e["model oslep"][c])) for c, n in naj.items()}
t = [o["testy"][f"losowe: {a}"]["po_05s"] for a in ("przesunięty", "przewrócony")]; o["dalej"] = bool(all(x["roznica"][2] < 0 and x["wzglednie"] <= -0.10 for x in t))
(F.parent / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
print(json.dumps(o["zycia"], ensure_ascii=False)[:1500]); f = lambda v: "%+.1f [%+.1f; %+.1f]" % tuple(v)
for a, v in o["wyniki"].items():
    print(a, "n", v["n"], {w: (round(x["po_05s"], 1), round(x["koniec"], 1)) for w, x in v.items() if w != "n"}); print("   ", {c: (x["wobec"], f(x["roznica"]), "%.0f%%" % (100 * x["wzglednie"]), "ciek−oślep " + f(x["ciekawosc_minus_oslep"])) for c, x in o["testy"][a].items()})
print("DALEJ:", o["dalej"])
