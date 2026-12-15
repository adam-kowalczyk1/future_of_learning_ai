"""E17-4: jak odkryta zmienna zmienia się z pchnięcia na pchnięcie przy niezapowiedzianych zmianach świata. Zapisane sesje i modele, bez nowych pchnięć. → logs/E17/ewolucja_e174.json"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4 as T  # noqa: E402
import E17_4_odkryty as O  # noqa: E402

CIAG = (0, 14, 7, 0)  # pochylenia kolejnych 20 pchnięć; 7° nie było w dzieciństwie
W = []
for seed in T.SEEDY["PR"]:
    M = T.Kon(seed, 1e-3, "ORACLE")
    M.wczytaj(torch.load(T.OUT / "odkryty" / f"A_PR_s{seed}.pt"))
    sr = json.loads((T.OUT / "odkryty" / f"A_PR_s{seed}.json").read_text())["srednie_c"]
    D = {d: T.ocenowe("PR", seed, d) for d in set(CIAG)}
    q = [(D[d], np.roll(np.arange(T.N_SESJI), 7 * i)) for i, d in enumerate(CIAG)]  # drugi pobyt na 0° to inne sesje
    L = O.wiar(M, np.concatenate([d["SX"][p] for d, p in q], 1), np.concatenate([d["SY"][p] for d, p in q], 1))
    p, c = np.full((T.N_SESJI, len(O.SI)), 1 / len(O.SI)), [np.zeros(T.N_SESJI)]
    for t in range(L.shape[1]):
        p = O.krok_p(p) * np.exp(L[:, t] - L[:, t].max(-1, keepdims=True))
        p /= p.sum(-1, keepdims=True)
        c.append(p @ O.SI)
    W.append(np.sign(sr["14"] - sr["0"]) * np.array(c).T)
W = np.array(W)  # [ziarno, ciąg, chwila]
m = W.mean(1)
b = m[np.random.default_rng(0).integers(len(m), size=(4000, len(m)))].mean(1)
sr14, sr0 = m[:, 30:41].mean(), m[:, 10:21].mean()
prog = (sr0 + sr14) / 2
czas = [int(np.argmax(m[i, 20:41] > prog)) for i in range(len(m))]
o = dict(ciag=CIAG, srednia=m.mean(0).tolist(), dol=np.percentile(b, 2.5, 0).tolist(), gora=np.percentile(b, 97.5, 0).tolist(), przyklady=W[0, :4].round(3).tolist(), polowa_drogi_po_pchnieciach=dict(mediana=float(np.median(czas)), maks=int(max(czas))))
Path("logs/E17/ewolucja_e174.json").write_text(json.dumps(o))
print(len(W), o["polowa_drogi_po_pchnieciach"], np.round(m.mean(0)[[0, 5, 20, 21, 22, 23, 25, 40, 45, 60, 65, 80]], 2))
