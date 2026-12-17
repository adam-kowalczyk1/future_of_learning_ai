"""Diagnostyka (eksploracyjna): czy modele świata z życia z ciekawości (E26, robot 144) wyobrażają sobie uniesienie i czy ich najśmielsze wyobrażenia są lepszymi próbami niż los? Nowe przedmioty, 200 wyobrażonych ruchów na przedmiot.
→ logs/FLOWER/wyobraznia.json"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT), str(Path(__file__).resolve().parent)]
import E26_dane as D  # noqa: E402
import E26_etap1 as E  # noqa: E402
import robot as R  # noqa: E402
from src.learning import ruch_swiata as M  # noqa: E402

torch.set_num_threads(1); Mo = E.modele([torch.load(ROOT / f"logs/E26/etap1/model_ciekawosc_{j}_s144.pt") for j in range(3)]); L = pickle.load(open(ROOT / "logs/E26/etap1/zycie_ciekawosc_s144.pkl", "rb"))["L"]
h = np.array([R.opis(z)[:2].sum() for z in L]); top = [L[i]["A"] for i in np.argsort(-h)[:10]]; r, W, n = np.random.default_rng([900, 300]), [], 200
for o in range(40):
    rob = D.Robot(*D.przedmiot(r)); rob.poloz(r); st = rob.w.d.qpos[rob.w.bq : rob.w.bq + 7].copy(); st0 = np.array([st[0], st[1], 2 * np.arctan2(st[6], st[3])]); rob.poloz(st=st0)
    A = np.concatenate([r.uniform(D.LO, D.HI, (n // 2, D.K, 6)), [R.zmien(r, top[r.integers(10)]) for _ in range(n // 2)]]); Q = [rob.polecenia(a) for a in A]; G = [rob.w_powietrzu(q) for q in Q]; c, R_ = rob.poza(); t = lambda x: torch.tensor(np.broadcast_to(x, (n, *np.shape(x))).copy(), dtype=torch.float32); kt = torch.tensor(np.tile(rob.kt, (n, 1)))
    with torch.no_grad():
        X = torch.stack([M.punkty(*M.rozwin(m, t(c), t(R_), t(rob.P), t(rob.N), kt, torch.tensor(np.array(G), dtype=torch.float32), torch.tensor(rob.jaw, dtype=torch.float32)[None]), t(rob.P), kt) for m in Mo])
    s = 1e3 * X[..., 2].amin(-1); s = s - s[:, :, :1]; H = (s.amax(-1) + s[..., -1]).numpy(); u = (X - X.mean(0)).norm(dim=-1).mean(0).clamp(max=0.05).mean((1, 2)).numpy(); w = {}
    for nm, i in (("los", 0), ("zmieniony wysoki", n // 2), ("najśmielszy model", int(H.max(0).argmax())), ("średnia modeli", int(H.mean(0).argmax())), ("niezgoda", int(u.argmax()))):
        rob.poloz(st=st0); w[nm] = [float(v) for v in R.opis(rob.wykonaj(A[i], G=np.zeros((1,))))[:2]] + [float(H[:, i].max())]
    W.append(dict(przew_max=float(H.max()), udzial_powyzej_10=float((H.max(0) > 10).mean()), **w))
K = ("los", "zmieniony wysoki", "najśmielszy model", "średnia modeli", "niezgoda"); o = dict(przewidywane_najwyzej=np.quantile([q["przew_max"] for q in W], [0, 0.5, 0.9, 1]).round(1).tolist(), udzial_kandydatow_powyzej_10mm=float(np.mean([q["udzial_powyzej_10"] for q in W])), **{k: dict(srednio_najwyzej_mm=round(float(np.mean([q[k][0] for q in W])), 2), ponad_5mm=int(sum(q[k][0] > 5 for q in W)), ponad_15mm=int(sum(q[k][0] > 15 for q in W)), na_koncu_ponad_15=int(sum(q[k][1] > 15 for q in W)), przewidziane=round(float(np.mean([q[k][2] for q in W])), 1)) for k in K})
(ROOT / "logs/FLOWER/wyobraznia.json").write_text(json.dumps(o, indent=1, ensure_ascii=False)); print(json.dumps(o, indent=1, ensure_ascii=False))
