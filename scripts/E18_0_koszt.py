"""E18-0, EKSPLORACYJNIE (dopisek 2): koszt każdego zmysłu na jednym rdzeniu: czas przetworzenia jednej obserwacji (jedno pchnięcie), pamięć, parametry. → logs/E18/koszt.json"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E18_0_pelny as P  # noqa: E402

torch.set_num_threads(1)


def ms(f, n=200):
    f()
    t = []
    for _ in range(n):
        a = time.perf_counter(); f(); t.append(time.perf_counter() - a)
    return float(np.median(t) * 1e3)


w = P.D.Nagrywany(P.E9.PROSTOKAT, seed=1, zmiany=P.T.E16.spec("stol", 12.0, "x"), lata=False)
w.reset(np.array([0, -0.2, 0.3]))
r, dt, rng = w.pchnij(0.4, 0.004, 0.05, przed=np.array([0, -0.2, 0.3])), w.m.opt.timestep, np.random.default_rng(0)
fala = P.D.graj(r["zapis"], dt, P.D.Faktura(), "silny", rng, P.H0)
L, dL = P.S.odczyt(r["zapis"], dt, rng)
st, po = np.array([0, -0.2, 0.3]), r["po"]
zm = dict(ruch=dict(ms=ms(lambda: (P.E9.cechy(st, 0.4, 0.004, 0.05, 2), P.E9.skutek(st, po, 0.4, 2))), surowe_bajty=6 * 4 * 2, cechy=11),
          obciazenie=dict(ms=ms(lambda: P.D.fazy(L, dL, r["granice"], dt)), surowe_bajty=int(L.size * 2), cechy=30),
          dzwiek=dict(ms=ms(lambda: P.D.cechy_dzwieku(fala, r["granice"], dt)), surowe_bajty=int(len(fala) * 2), cechy=144))
za, zs = ("dzwiek", 144), ("serwo", 30)
ar = {}
for nm, z in (("A ruch", ()), ("B ruch + dźwięk", (za,)), ("E ruch + obciążenie", (zs,)), ("F wszystkie", (zs, za))):
    M = P.Zmysly(0, z)
    H, Q, m, x = torch.randn(5, 1, 20, 11), [torch.randn(5, 1, 20, d) for _, d in z], torch.ones(5, 1, 20), torch.randn(5, 512, 8)
    with torch.no_grad():
        c = M.kontekst(H, Q, m)
        n = sum(p.numel() for p in M.parameters())
        ar[nm] = dict(kontekst_ms=ms(lambda: M.kontekst(H, Q, m)), przewidywanie_512_ms=ms(lambda: M.Z(torch.cat([x, c.expand(-1, 512, -1)], -1))), parametry=n, wagi_kB=4 * n / 1024, historia_20_kB=20 * 4 * (11 + sum(d for _, d in z)) / 1024,
                      obserwacja_ms=zm["ruch"]["ms"] + sum(zm[{"dzwiek": "dzwiek", "serwo": "obciazenie"}[a]]["ms"] for a, _ in z))
o = dict(czas_pchniecia_s=len(r["zapis"]) * dt, zmysly=zm, ramiona=ar)
Path("logs/E18/koszt.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
print(json.dumps(o, indent=1, ensure_ascii=False))
