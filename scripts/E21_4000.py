"""E21, budżet 4000: brakujący pomiar końcowy. Nauka co 200 pchnięć od 100. wypada w chwilach 100, 300, …, 3900, więc warunek „t w {…, 4000}” w E21.zyj nigdy nie zaszedł.
S3, S4: pomiar na zapisanych modelach z końca życia. S1: CREATE nie utworzył osi (= K0), a modele K0–K6 są odtwarzane tą samą nauką; zgodność z biegiem sprawdzana na zapisanych błędach ostatnich 100 pchnięć.
  python scripts/E21_4000.py [-P 5] → logs/E21/bieg/ocena_4000/*.json"""
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E21 as G  # noqa: E402
from E21 import *  # noqa: E402,F401,F403

KAT = G.OUT / "bieg"


def jednostka(a):
    sc, seed = a
    s, f = sc.split()[0], KAT / "ocena_4000" / f"{sc.split()[0]}_s{seed}.json"
    if f.exists():
        return f.name
    stare = json.loads((KAT / f"{s}_4000_s{seed}.json").read_text())
    test = G.testy(G.ZEST_SC[sc], seed)
    if s == "S1":
        assert stare["K_koncowe"] == 0
        X, Y, *_ = G.zycie(sc, seed, 4000)
        M = {f"K{k}": G.Osie(k) for k in G.STALE}
        for t in range(G.T0, 4001, 200):
            Pz = G.Przeszlosc(X[:t], Y[:t])
            for m in M.values():
                m.ucz(Pz)
        M["CREATE"] = M["K0"]
        b = max(float(np.abs(G.blad(Y[t:4000] - m.na_biezaco(X[t:4000], Y[t:4000])) - np.array(stare["bledy"][nm][t:4000])).max()) for nm, m in M.items())
        o = G.ocena(test, M, {}, [])
    else:
        d = pickle.load(open(KAT / "modele" / f"{s}_4000_s{seed}.pkl", "rb"))
        o, b = G.ocena(test, d["M"], d["PR"], stare["zm"]), None
        assert d["M"]["CREATE"].K == stare["K_koncowe"]
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(dict(scenariusz=sc, seed=seed, ostatnia_nauka=3900, roznica_od_biegu=b, ocena=o)))
    return f"{f.name} różnica {b}"


if __name__ == "__main__":
    P_ = int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 5
    L = [(sc, s) for sc in G.SCEN if sc.split()[0] in ("S3", "S4", "S1") for s in range(480, 492)]
    with Pool(min(P_, 5)) as p:
        for q in p.imap_unordered(jednostka, sorted(L, key=lambda v: v[0].startswith("S1"))):
            print(q, flush=True)
    print("E21_4000_KONIEC")
