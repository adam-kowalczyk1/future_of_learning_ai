"""Opisowo (bez werdyktu; wariant wrażliwości z prerejestracji E28, część H): G3 = łańcuch M4 z kolejnością z reguły nawiasu Liego na wielomianie 3. stopnia.
Porównanie z M5 (przegląd 120 kolejności) na tym samym egzaminie. → logs/NEURON/h12/G3_{plat}_s{s}.json
  python g3.py e27|so101 ZIARNA"""
import json, sys, time
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]; sys.argv = sys.argv[:1] + sys.argv[1:]; sys.path.insert(0, str(Path(__file__).resolve().parent))
import h12  # noqa: E402  (ładuje ciało i egzamin dla platformy z argv[1])
z0, z1 = map(int, sys.argv[2].split("-"))
for s in range(z0, z1 + 1):
    import pickle
    T = pickle.load(open(h12.EGZ / f"egzamin_s{s}.pkl", "rb")); c = h12.Cialo(s); D = h12.dziecinstwo(c, 1000, s); ok = ~D["O"]; E, Y = D["E"][ok], D["Y"][ok]
    J, H = h12.kwadrat(E, Y, 3); kl, _ = h12.kolejnosc_lie(J, H); t0 = time.time(); G = h12.M.M4(kl + [i for i in range(6) if i not in kl], seed=s).fit(E, Y); tg = time.time() - t0 + 0.0
    q = json.load(open(h12.E271 / f"s{s}_n1000.json"))["modele"]["M5"]
    o = dict(seed=s, kolejnosc=kl, G3={t: h12.blad(G.pred(T[t]["E"])[0], T[t]["Y"]) for t in ("T0", "T3")}, czas_G3_s=tg, M5=dict(T0=q["T0"]["srednia"], T3=q["T3"]["srednia"], czas_s=q["czas_s"]))
    (h12.OUT / f"G3_{h12.PLAT}_s{s}.json").write_text(json.dumps(o)); print(s, o, flush=True)
