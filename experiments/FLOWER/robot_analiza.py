"""Transfer do robota: analiza zamrożona przed biegiem. Uniesienie = spód przedmiotu na końcu ruchu (po 0,5 s bezruchu) ponad 15 mm wyżej niż na początku. Jednostka = życie (ziarno)."""
import json
import sys
from pathlib import Path

import numpy as np

KAT = Path(__file__).resolve().parents[2] / "logs/FLOWER/robot"; R = np.random.default_rng(0)


def ci(x):
    x = np.asarray(x, float); b = x[R.integers(len(x), size=(10000, len(x)))].mean(1); return [round(float(v), 3) for v in (x.mean(), *np.quantile(b, [0.025, 0.975]))]


D = {}
for f in sorted(KAT.glob("*_*_*.json")):
    q = json.loads(f.read_text()); S = np.array(q["skutek"]); u = S[:, 1] > 15; D.setdefault((q["syt"], q["reg"]), {})[q["seed"]] = dict(u1000=int(u[:1000].sum()), u2000=int(u.sum()), pierwsze=int(np.argmax(u)) + 1 if u.any() else None, chwilowe1000=int((S[:1000, 0] > 15).sum()), maks1000=float(S[:1000, 0].max()), ostatnie200=float(u[-200:].mean()), nowe=float(np.mean([z[0] == "uniesiony" for z in q["nowe"]])), poruszyl=float((S[:1000, 3] > 5).mean()))
o = {}
for k, v in D.items():
    L = list(v.values()); t = [q["pierwsze"] or 10**6 for q in L]; o[" ".join(k)] = dict(n=len(L), zycia_z_uniesieniem_1000=ci([q["u1000"] > 0 for q in L]), zycia_z_uniesieniem_2000=ci([q["u2000"] > 0 for q in L]), uniesien_w_1000=ci([q["u1000"] for q in L]), uniesien_w_2000=ci([q["u2000"] for q in L]), pierwsze_mediana=float(np.median(t)) if np.median(t) < 10**6 else ">2000", udzial_uniesien_w_ostatnich_200=ci([q["ostatnie200"] for q in L]), chwilowe_1000=ci([q["chwilowe1000"] for q in L]), porusza_przedmiot=ci([q["poruszyl"] for q in L]), nowe_przedmioty=ci([q["nowe"] for q in L]))
P = {}
for a, b in [((s, r), (s, "slepy")) for s in ("e26", "powt", "jeden") for r in ("zmiana", "zamiar", "kamien", "oba", "pomiesz")] + [((s, "zamiar"), (s, "pomiesz")) for s in ("e26", "powt", "jeden")] + [(("jeden", "zamiar"), ("e26", "zamiar")), (("powt", "zamiar"), ("e26", "zamiar")), (("jeden", "zamiar"), ("powt", "zamiar")), (("jeden", "cma"), ("jeden", "zamiar")), (("jeden", "oba"), ("jeden", "zamiar"))]:
    if a in D and b in D:
        s = sorted(set(D[a]) & set(D[b])); d = np.array([(D[a][k]["u1000"] > 0) - int(D[b][k]["u1000"] > 0) for k in s], float); zn = R.choice([-1, 1], (20000, len(d))); P[f"{' '.join(a)} − {' '.join(b)}"] = dict(n=len(s), zycia_z_uniesieniem=ci(d), p=float((1 + (np.abs((zn * d).mean(1)) >= abs(d.mean()) - 1e-12).sum()) / 20001), uniesien=ci([D[a][k]["u1000"] - D[b][k]["u1000"] for k in s]), nowe=ci([D[a][k]["nowe"] - D[b][k]["nowe"] for k in s]))
(KAT / "analiza.json").write_text(json.dumps(dict(opis=o, pary=P), indent=1, ensure_ascii=False))
for k, v in o.items():
    print(f"{k:16s}", {a: v[a] for a in ("zycia_z_uniesieniem_1000", "uniesien_w_1000", "pierwsze_mediana", "udzial_uniesien_w_ostatnich_200", "nowe_przedmioty")})
for k, v in P.items():
    print(k, v["zycia_z_uniesieniem"], "p", round(v["p"], 4), "uniesień", v["uniesien"], "nowe", v["nowe"])
