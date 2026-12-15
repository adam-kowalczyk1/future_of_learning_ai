"""E18-0, rozpoznanie techniczne (bez uczniów): ile ukryta masa i tarcie zmieniają skutek tych samych pchnięć klocka o identycznym wyglądzie. → logs/E18/rozpoznanie.json"""
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4 as T  # noqa: E402

E9, N = T.E9, 80
out = {}
for deg in (0, 8, 12):
    sk = {}
    for nm, m, mu in (("bazowy", 0.10, 0.40), ("masa x0.4", 0.04, 0.40), ("masa x3", 0.30, 0.40), ("tarcie 0.25", 0.10, 0.25), ("tarcie 0.7", 0.10, 0.70)):
        w, k = T.swiat("KW", deg, 7)
        b = w.m.geom_bodyid[w.gk]
        w.m.body_inertia[b] *= m / w.m.body_mass[b]
        w.m.body_mass[b] = m
        w.k = dataclasses.replace(w.k, fric=mu)
        w.sigma = np.zeros(3)
        rng, Y = np.random.default_rng(3), []
        for i in range(N):
            st = w.losowy_stan()
            rng_ = np.random.default_rng([3, i])
            st = np.array([rng_.uniform(-0.08, 0.08), rng_.uniform(-0.22, -0.17), rng_.uniform(-3, 3)])
            w.reset(st)
            c = E9.kandydaci(w, st, rng_)
            r = w.pchnij(c[0][0], c[1][0], c[2][0], przed=st)
            Y.append(r["po"] - st)
        sk[nm] = np.array(Y)
    out[str(deg)] = {}
    for nm in list(sk)[1:]:
        d = np.linalg.norm(sk[nm][:, :2] - sk["bazowy"][:, :2], axis=1) * 1e3
        a = np.abs(np.degrees(T.E9.roznica_kata(sk[nm][:, 2], sk["bazowy"][:, 2], 4)))
        out[str(deg)][nm] = dict(mm_mediana=float(np.median(d)), mm_srednia=float(d.mean()), stopnie_mediana=float(np.median(a)), odsetek_ponad_5mm_lub_5st=float(((d > 5) | (a > 5)).mean()))
        print(deg, nm, {x: round(v, 2) for x, v in out[str(deg)][nm].items()})
Path("logs/E18/rozpoznanie.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
