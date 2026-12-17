"""E25: niezależne przeliczenie bez numpy i bez kodu analizy oraz kontrola sędziego: czy „otwarta” szuflada nadal siedzi w szafce, a nie została wyrwana.
  python scripts/E25_sprawdzenie.py liczby | szuflada -P 5"""
import glob
import json
import random
import sys
from pathlib import Path

K = Path("logs/E25")
if sys.argv[1] == "liczby":
    R = [q for f in glob.glob(str(K / "pilot/s5*.json")) for q in json.loads(Path(f).read_text())]; random.seed(3); T = {}
    for q in R:
        T.setdefault((q["zadanie"], q["ram"]), {}).setdefault(q["seed"], []).append(q["sukces"])
    m = lambda z, r: {s: sum(v) / len(v) for s, v in T[z, r].items()}
    print("prób", len(R), "żyć", len({q["seed"] for q in R}), "na komórkę", {len(v) * len(next(iter(v.values()))) for v in T.values()})
    for z in dict.fromkeys(q["zadanie"] for q in R):
        a, b = m(z, "wspolrzedne"), m(z, "wzor"); d = [a[s] - b[s] for s in a]; B = sorted(sum(random.choices(d, k=len(d))) / len(d) for _ in range(10000))
        print(f"{z:17s}", {r: round(sum(m(z, r).values()) / len(m(z, r)), 3) for r in ("obraz", "wspolrzedne", "wzor", "losowy", "symulator") if (z, r) in T}, "wiedza %.3f [%.3f; %.3f]" % (sum(d) / len(d), B[250], B[9749]))
    sys.exit()

sys.path[:0] = ["scripts", "."]
import pickle  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402

import E25_pilot as E  # noqa: E402
from E21 import *  # noqa: E402,F401,F403


def jeden(a):
    seed, ram, q = a; iz = list(E.ZADANIA).index("szuflada"); s_ = [seed, 270, iz, q]; nap = float(np.random.default_rng([*s_, 0]).uniform(-1, 1)); sw = 1_500_000_000 + 1000 * seed + 10 * iz + q; pl = E.P.planuj
    w, kl = E.S.swiat("szuflada", nap, sw); c = E.cel("szuflada", np.random.default_rng([*s_, 9]), kl.half)
    rob = E.N.Robot(pickle.load(open(f"logs/E23/bieg/s{seed}/S3_V0.pkl", "rb"))["mod"]) if ram == "wspolrzedne" else E.P.Wzor(E.K_OBR) if ram in ("wzor", "symulator") else None
    if ram == "symulator":
        w2, _ = E.S.swiat("szuflada", nap, sw + 5); E.P.planuj = lambda model, w_, cel_, st, rng, H: E.D1.planuj_sym(w2, cel_, st, rng)
    o = E.proba(ram, w, kl, rob, c, s_); E.P.planuj = pl; p = w.d.qpos[w.bq : w.bq + 3]
    return dict(seed=seed, ram=ram, konf=q, sukces=o["sukces"], z_mm=float(1e3 * (p[2] - 0.015)), y_mm=float(1e3 * (p[1] + 0.19)), skret=float(np.degrees(w.stan()[2])), przechyl=w.przechyl())


if __name__ == "__main__":
    st = {(q["seed"], q["ram"], q["konf"]): q["sukces"] for f in glob.glob(str(K / "pilot/s5*.json")) for q in json.loads(Path(f).read_text()) if q["zadanie"] == "szuflada"}
    with Pool(5) as p:
        O = p.map(jeden, sorted(st), chunksize=1)
    print("zgodnych z pilotem", sum(q["sukces"] == st[q["seed"], q["ram"], q["konf"]] for q in O), "z", len(O))
    ok = lambda q: q["sukces"] and q["z_mm"] < 5 and abs(q["y_mm"]) < 8 and abs(q["skret"]) < 10 and q["przechyl"] < 10
    W = {r: dict(prob=len(L := [q for q in O if q["ram"] == r]), sukces=sum(q["sukces"] for q in L), w_szafce=sum(map(ok, L))) for r in ("wspolrzedne", "wzor", "losowy", "symulator")}
    print(W); print("wyrwane", [{k: round(v, 1) if isinstance(v, float) else v for k, v in q.items()} for q in O if q["sukces"] and not ok(q)][:12])
    (K / "szuflada_kontrola.json").write_text(json.dumps(dict(podsumowanie=W, proby=O)))
