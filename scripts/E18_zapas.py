"""E18-0, projekt: ile błędu przewidywania można w ogóle usunąć, znając ukrytą właściwość („zapas”)? Bez uczniów: te same pchnięcia, różne właściwości, ten sam wygląd.
zapas = średnia po pchnięciach wariancja skutku między obiektami, w jednostkach błędu E17 (obcięta strata); szum = wariancja między powtórzeniami tego samego pchnięcia tego samego obiektu z szumem obserwacji. → logs/E18/zapas.json"""
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4 as T  # noqa: E402

E9, SK, N = T.E9, T.SK, 60


def skutki(body, deg, masa, tarcie, srodek=0.0, powt=0):
    w, k = T.swiat(body, deg, 900 + powt)
    b = w.m.geom_bodyid[w.gk]
    w.m.body_inertia[b] *= masa / w.m.body_mass[b]; w.m.body_mass[b] = masa
    w.k = dataclasses.replace(w.k, fric=tarcie)
    if srodek:
        w._zastosuj(dict(przyczyna="srodek", mm=[srodek, 0.0]))
    Y = []
    for i in range(N):
        g = np.random.default_rng([5, i])
        st = np.array([g.uniform(-0.08, 0.08), g.uniform(-0.22, -0.17), g.uniform(-3, 3)])
        w.sigma = np.zeros(3)
        w.reset(st)
        c = E9.kandydaci(w, st, g)
        w.sigma = np.array([0.0015, 0.0015, np.radians(1.0)])
        obs = w.obs()
        r = w.pchnij(c[0][0], c[1][0], c[2][0], przed=obs if powt else st)
        Y.append(E9.skutek(st, r["po"], c[0][0], k.sym) / SK)
    return np.array(Y)


def wariancja(L):
    """Średni kwadrat odchylenia od średniej zestawu, bez dominacji pojedynczych pchnięć (obcięcie 50 jak w błędzie E17)."""
    A = np.stack(L)
    return float(np.minimum(((A - A.mean(0)) ** 2).sum(-1), 50).mean())


out = {}
for body in ("PR", "KW"):
    szum = wariancja([skutki(body, 12, 0.1, 0.4, powt=p) for p in (1, 2, 3)]) * 1.5
    out[body] = dict(szum=szum)
    for nm, zest in (("tarcie 0,25–0,70 przy 12° (pilot)", [(12, 0.1, t, 0) for t in (0.25, 0.32, 0.42, 0.54, 0.70)]), ("tarcie 0,23 / 0,60 przy 12°", [(12, 0.1, t, 0) for t in (0.23, 0.60)]), ("tarcie 0,26 / 0,60 przy 14°", [(14, 0.1, t, 0) for t in (0.26, 0.60)]),
                     ("masa 0,04–0,30 na płasko", [(0, m, 0.4, 0) for m in (0.04, 0.11, 0.30)]), ("środek masy ±10 mm na płasko", [(0, 0.1, 0.4, x) for x in (-10.0, 10.0)]), ("pochylenie 0° / 14° (jak E17-4)", [(d, 0.1, 0.3, 0) for d in (0, 14)])):
        v = wariancja([skutki(body, d, m, t, x) for d, m, t, x in zest])
        out[body][nm] = v
        print(f"{body} {nm:36s} zapas {v:.3f}  (szum powtórzeń {szum:.3f})", flush=True)
Path("logs/E18/zapas.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
