"""E17-3, kontrola po pilocie (tylko istniejące logi E17-2): ile pchnięć z nauki to zjazdy klocka > 0,2 m i czy idzie za nimi szkoda po 50 pchnięciach. Post hoc, opisowo. → logs/E17/zjazdy_e172.json"""
import glob
import json
from pathlib import Path

import numpy as np

rang = lambda x: np.array([(np.sum(np.array(x) < v) + (np.sum(np.array(x) == v) - 1) / 2) for v in x])
out = {}
for w in ["e171_stol14", "e171_stol7", "e171_naped07", "e171_tarcie3", "e171_rozmiar07", "klocek"]:
    n, zj, wcz, d50, d300, mx = 0, [], [], [], [], 0.0
    for f in sorted(glob.glob(f"logs/E17/e172/*__bram4__{w}.json")):
        r, z = json.loads(Path(f).read_text()), json.loads(Path(f.replace("bram4__", "zam__")).read_text())
        m = [(i, float(np.hypot(y[0], y[1]))) for i, b in enumerate(r["bloki"]) for y in b["skutek"]]
        n += len(m); mx = max(mx, max(v for _, v in m))
        zj.append(sum(v > 0.2 for _, v in m)); wcz.append(sum(v > 0.2 and i < 9 for i, v in m))
        d50.append(r["krzywa"]["50"]["sukces"] - z["krzywa"]["50"]["sukces"]); d300.append(r["krzywa"]["300"]["sukces"] - z["krzywa"]["300"]["sukces"])
    c, d = np.array(wcz) > 0, np.array(d50)
    sr = lambda m: [int(m.sum()), float(d[m].mean())] if m.any() else [0, None]
    out[w] = dict(jednostki=len(zj), pchniecia=n, zjazdy=int(sum(zj)), odsetek=sum(zj) / n, maks_m=mx, d50_bez_zjazdu=sr(~c), d50_ze_zjazdem=sr(c),
                  rho_zjazdy_d300=float(np.corrcoef(rang(zj), rang(d300))[0, 1]) if sum(zj) else None)
    print(w, out[w])
Path("logs/E17/zjazdy_e172.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
