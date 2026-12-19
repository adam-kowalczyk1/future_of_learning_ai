"""E27.3, E27.5, E27.6, testy przyczynowe: analiza według części 2 prerejestracji. Tylko roboty 0–11. → logs/E27/analiza2.json"""
import json
from pathlib import Path

import numpy as np

from analiza import ci

K = Path(__file__).resolve().parents[2] / "logs/E27"; SEEDS = range(12); R = np.random.default_rng(1)


def para(a, b):
    d = np.array(a, float) - np.array(b, float); zn = R.choice([-1, 1], (20000, len(d))); return dict(roznica=ci(d), p=float((1 + (np.abs((zn * d).mean(1)) >= abs(d.mean()) - 1e-12).sum()) / 20001))


def e27_3():
    D = {}
    for f in (K / "e27_3").glob("*_s*.json"):
        q = json.loads(f.read_text())
        if q["seed"] in SEEDS:
            D.setdefault(q["reg"], {})[q["seed"]] = q["punkty"]
    if not D:
        return {}
    o = dict(opis={}, pary={})
    for g, v in sorted(D.items()):
        o["opis"][g] = {p: {m: ci([v[s][p][m] for s in v]) for m in ("MLP T0", "MLP T3", "łańcuch T0", "łańcuch T3")} for p in ("50", "100", "200")}
    s_ = lambda g, p, m, h="A": [D[g][s][p][m] for s in SEEDS if s in D[g] and s in D[h]]  # pary tylko po robotach obecnych w obu
    for g in D:
        if g != "A":
            o["pary"][f"{g} − A"] = {f"{m} po {p}": para(s_(g, p, m), s_("A", p, m, g)) for p in ("50", "100") for m in ("MLP T3", "łańcuch T3")}
            o["pary"][f"{g} − A"]["MLP średnio po 100"] = para([(a + b) / 2 for a, b in zip(s_(g, "100", "MLP T0"), s_(g, "100", "MLP T3"))], [(a + b) / 2 for a, b in zip(s_("A", "100", "MLP T0", g), s_("A", "100", "MLP T3", g))])
    return o


def e27_5():
    D = {}
    for f in (K / "e27_5").glob("n*_s*.json"):
        q = json.loads(f.read_text())
        if q["seed"] in SEEDS:
            D.setdefault((q["N0"], q["reg"]), {})[q["seed"]] = q
    if not D:
        return {}
    suk = lambda q: sum(c["prob_do_sukcesu"] is not None for c in q["cele"]); prob = lambda q: sum(c["prob_do_sukcesu"] or 25 for c in q["cele"]); o = dict(opis={}, pary={})
    for (n, g), v in sorted(D.items()):
        o["opis"][f"{n} {g}"] = dict(cele=ci([suk(q) for q in v.values()]), interakcje=ci([prob(q) for q in v.values()]), cele_w_pudelku=ci([sum(c["prob_do_sukcesu"] is not None for c in q["cele"][:4]) for q in v.values()]), cele_poza=ci([sum(c["prob_do_sukcesu"] is not None for c in q["cele"][4:]) for q in v.values()]), model_T3_po=ci([q["model"]["T3"] for q in v.values()]), model_T3_przed=ci([q["model"]["T3 przed"] for q in v.values()]), model_T0_po=ci([q["model"]["T0"] for q in v.values()]), powtorka_mm=ci([np.median(q["powtorka_mm"]) for q in v.values() if q["powtorka_mm"]]))
    P = lambda a, b, f=suk: para([f(D[a][s]) for s in SEEDS if s in D[a] and s in D[b]], [f(D[b][s]) for s in SEEDS if s in D[a] and s in D[b]])
    both = lambda a, b: para([suk(D[(n, a)][s]) for n in (100, 1000) for s in SEEDS], [suk(D[(n, b)][s]) for n in (100, 1000) for s in SEEDS])
    pr = o["pary"]
    pr["R1 D − Bc (1000)"] = P((1000, "D"), (1000, "Bc")); pr["R1 D − A (1000)"] = P((1000, "D"), (1000, "A")); pr["R2 interakcje D 1000 − D 100"] = P((1000, "D"), (100, "D"), prob)
    pr["R3 D6 − B6"] = both("D6", "B6"); pr["R3 D6 − C6"] = both("D6", "C6"); pr["R4 D6 − D"] = both("D6", "D"); pr["R5 F6 − D6"] = both("F6", "D6"); pr["R5 E6 − D6"] = both("E6", "D6")
    pr["R6 T3 po: D6 − B6"] = para([D[(n, "D6")][s]["model"]["T3"] for n in (100, 1000) for s in SEEDS], [D[(n, "B6")][s]["model"]["T3"] for n in (100, 1000) for s in SEEDS])
    pr["C − D (zamrożony wobec douczanego, 1000)"] = P((1000, "C"), (1000, "D")); pr["Fj − D (1000)"] = P((1000, "Fj"), (1000, "D")); pr["G − D (1000)"] = P((1000, "G"), (1000, "D"))
    return o


def przyczyny():
    L = [json.loads(f.read_text()) for f in sorted((K / "przyczyny").glob("s*.json"))]
    if not L:
        return {}
    def zbierz(q, pref=""):
        o = {}
        for k, v in q.items():
            if isinstance(v, dict):
                o.update(zbierz(v, pref + k + " / "))
            elif isinstance(v, (int, float)) and k not in ("seed", "czas_s"):
                o[pref + k] = v
        return o
    W = [zbierz(q) for q in L]; return {k: ci([w[k] for w in W]) for k in W[0]}


if __name__ == "__main__":
    o = dict(e27_3=e27_3(), e27_5=e27_5(), przyczyny=przyczyny()); (K / "analiza2.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    for k, v in o["e27_3"].get("opis", {}).items():
        print("E27.3", k, {p: {m: q[m][0] for m in q} for p, q in v.items()})
    for k, v in o["e27_3"].get("pary", {}).items():
        print("  ", k, {m: (q["roznica"], round(q["p"], 4)) for m, q in v.items()})
    for k, v in o["e27_5"].get("opis", {}).items():
        print("E27.5", k, {m: q[0] for m, q in v.items()})
    for k, v in o["e27_5"].get("pary", {}).items():
        print("  ", k, v["roznica"], round(v["p"], 4))
    for k, v in o["przyczyny"].items():
        print("P", k, v)
