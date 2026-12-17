"""FLOWER, opis mechanizmu z zapisów (eksploracyjne): co się dzieje przed pierwszym śladem, czy uczeń powtarza to samo, czy po porażkach zmienia sposób."""
import json
from pathlib import Path

import numpy as np

KAT = Path(__file__).resolve().parents[2] / "logs/FLOWER/glowny"; o = {}
for m in ("A", "A2", "B", "B2", "C", "E", "F", "F0", "N", "G", "Z", "H", "P"):
    r = []
    for s in range(24):
        q = json.loads((KAT / f"S_{m}_{s}.json").read_text()); z = np.load(KAT / f"S_{m}_{s}.npz"); X = z["X"].reshape(400, -1); e = np.array(q["e"]); sl = np.array(q["slad"]); ru = np.array(q["ruszona"]); naj = np.minimum.accumulate(e); D = np.sqrt(((X[:, None] - X[None]) ** 2).mean(-1)); D[np.triu_indices(400)] = 9; bl = D.min(1)
        pop = np.r_[False, e[1:] < naj[:-1] - 0.005]; jal = (bl < 0.05) & ~pop; t = int(np.argmax(sl)) if sl.any() else 400
        w = dict(q["widzi"]) if q["widzi"] else {}; wi = [v for k, v in w.items() if k < t]; wi2 = [v for k, v in w.items() if k >= t]
        r.append(dict(pierwszy_slad=t + 1, slad_po_pierwszym=float(sl[t + 1 :].mean()) if t < 399 else None, popraw=int(pop.sum()), jalowe_powtorki=float(jal[20:].mean()), odleglosc=float(bl[20:].mean()), widzi_przed=float(np.mean(wi)) if wi else None, widzi_po=float(np.mean(wi2)) if wi2 else None, start_blad=float(e[:20].min()), start_sukces=int((e[:20] < 0.1).any()), ruszona=float(ru[20:].mean())))
    o[m] = {k: round(float(np.median([x[k] for x in r if x[k] is not None] or [np.nan])), 3) for k in r[0]}; o[m]["swiatow_z_sukcesem_w_pierwszych_20"] = int(sum(x["start_sukces"] for x in r)); print(m, o[m])
(KAT.parent / "mechanizm.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
