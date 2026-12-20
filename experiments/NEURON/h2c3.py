"""H2c3 (E28_PREREGISTRATION.md, dopisek 2): reguła kolejności z nawiasu Liego, wielomian 3. stopnia, świeże roboty 300–311 na obu platformach.
Warunki: czysto (N=1000); szum pomiaru XYZ σ ∈ {0,5; 1; 2; 5} mm; nieznane skale, znaki i przesunięcia kanałów; liczba doświadczeń N ∈ {50,…,1000}; razem (skale + 1 mm + N=300); pomieszane Y.
Tylko XYZ czubka (uprzywilejowany pomiar, jak E27.1). Bez modeli M; same dane dzieciństwa.
  python h2c3.py e27|so101 300-311"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h12  # noqa: E402  (h12 czyta platformę z sys.argv[1])

OUT = h12.R / "logs/NEURON/h2c3"
NS = (50, 100, 200, 300, 500, 1000)
SZUM = (0.5, 1.0, 2.0, 5.0)


def traf(E, Y, kol):
    J, H = h12.kwadrat(E, Y, 3); kl, sl = h12.kolejnosc_lie(J, H)
    return dict(kolejnosc=[int(x) for x in kl], slabe=sl, trafiona=[x for x in kl if x != kol[5]] == kol[:5])


def jeden(s):
    c = h12.Cialo(s); kol = [int(np.flatnonzero(c.perm == j)[0]) for j in range(6)]; D = h12.dziecinstwo(c, 1000, s); ok = ~D["O"]; E, Y = D["E"][ok], D["Y"][ok]
    r = np.random.default_rng([s, 2803]); o = dict(platforma=h12.PLAT, seed=s, kolejnosc_prawdziwa=kol, n_ok=int(ok.sum()))
    o["czysto"] = traf(E, Y, kol)
    o["szum"] = {str(sz): traf(E, Y + r.normal(0, sz * 1e-3, Y.shape), kol) for sz in SZUM}
    sk = np.exp(r.uniform(np.log(0.25), np.log(4), 6)) * r.choice([-1, 1], 6); pr = r.uniform(-0.5, 0.5, 6); Es = E * sk + pr
    o["skale"] = dict(traf(Es, Y, kol), skale=sk.round(3).tolist(), przesuniecia=pr.round(3).tolist())
    o["N"] = {str(n): traf(E[:n], Y[:n], kol) for n in NS}  # pierwsze n interakcji (to samo dzieciństwo)
    o["razem"] = traf(Es[:300], Y[:300] + r.normal(0, 1e-3, (300, 3)), kol)
    o["pomieszane"] = traf(E, r.permutation(Y), kol)
    h12.OUT = OUT; OUT.mkdir(parents=True, exist_ok=True); (OUT / f"{h12.PLAT}_s{s}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1)); return o


if __name__ == "__main__":
    z0, z1 = map(int, sys.argv[2].split("-"))
    for s in range(z0, z1 + 1):
        o = jeden(s); print(s, "czysto", o["czysto"]["trafiona"], "1mm", o["szum"]["1.0"]["trafiona"], "skale", o["skale"]["trafiona"], "N", {n: v["trafiona"] for n, v in o["N"].items()}, "pomieszane", o["pomieszane"]["trafiona"], flush=True)
