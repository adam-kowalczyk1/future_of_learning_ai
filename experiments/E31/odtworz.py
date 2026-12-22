"""E31 pilotaż: odtworzenie zapisanych żyć (bez symulatora): błąd przewidywania jednego ruchu do przodu, zanim uczeń zobaczy skutek. python odtworz.py WARIANTY [k=v ...]"""
import glob
import json
import os
import sys

import numpy as np

os.chdir("/Users/admin/future_of_learning_ai"); sys.path.insert(0, "experiments/E31")


NZ = ["dom", "Z1", "Z2", "Z3", "Z4", "R0", "R1", "X1", "X2", "U1"]


def jeden(a):
    f, w, hp = a; import e31 as Q; import importlib; J = importlib.import_module(os.environ.get("JEDN", "jednostki"))
    Q.E.torch.set_num_threads(1); J.HP.update(hp); L = json.load(open(f)); s = L["robot"]; ok, _ = Q.E.swiaty(s); sk0 = Q.skad(ok); U = J.WAR[w](Q.model(s), None, s); W = []
    for oi, o in enumerate(L["okresy"]):
        e, sk = [], 0
        if oi and hasattr(U, "zmiana"): U.zmiana(*sk0.get(o["nazwa"], (None, None)), L["okresy"][oi - 1]["nazwa"])
        for x in o["cele"]:
            U.nowy_cel(None, None)
            for k in x["kroki"]:
                k = {q: np.array(v) if isinstance(v, list) else v for q, v in k.items()}
                if np.abs(k["cn"] - k["c"]).max() < 1e-6:
                    continue
                p = U.przewiduj(k["u"], k["e"], k["c"], k["cn"]) if hasattr(U, "przewiduj") else k["u"] + (U.Rm + (U.jak(k["u"], k["e"], k["c"])[0] if w == "B" else 0)) @ (k["cn"] - k["c"]); e.append((np.linalg.norm(p - k["u2"]), np.linalg.norm(k["u2"] - k["u"]))); U.obserwuj(k["u"], k["e"], k["c"], k["cn"], k["u2"], k["e2"], None, p); sk += int(getattr(U, "skok", 0) > 0)
        W.append((np.array(e), sk))
    return s, w, W


if __name__ == "__main__":
    war = sys.argv[1].split(","); hp = {q: float(v) for q, v in (x.split("=") for x in sys.argv[2:])}; P = sorted(glob.glob("logs/E31/pilot/dane2/s*_B.json"))[int(hp.pop("od", 0)):int(hp.pop("do", 99))]
    r = [jeden((f, w, hp)) for w in war for f in P]
    print(len(P), "robotów", hp, "\n        " + " ".join(f"{n:>14s}" for n in NZ) + "   (ruchy 1–3 / 4–10 / 11–40; błąd / długość ruchu)")
    for w in war:
        X = [W for s, ww, W in r if ww == w]; b = lambda i, a, z: sum(np.minimum(W[i][0][a:z, 0], 100).sum() for W in X) / sum(W[i][0][a:z, 1].sum() for W in X)
        print(f"{w:6s}" + " ".join(f"{b(i, 0, 3):4.2f}/{b(i, 3, 10):4.2f}/{b(i, 10, 40):4.2f}" for i in range(10)), "| śr. Z1–U1", round(float(np.mean([b(i, 0, 40) for i in range(1, 10)])), 3), "skoki", np.sum([[W[i][1] for i in range(10)] for W in X], 0).tolist(), flush=True)
