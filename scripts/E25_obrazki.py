"""E25: klatki ruchów znalezionych w ogólnej przestrzeni (część druga): start, trzy chwile w trakcie, koniec. → logs/E25/ruch_<czynność>.jpg"""
import json
import sys
from pathlib import Path

import cv2
import mujoco
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E25_ruch as U  # noqa: E402

KAT = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/E25/ruch"); WY = Path(sys.argv[2] if len(sys.argv) > 2 else "logs/E25")
for z, co in U.ZAD.items():
    L = [json.loads(f.read_text()) for f in sorted(KAT.glob(f"{z.replace(' ', '_')}_[0-9]*.json"))]
    if not L:
        continue
    q = next((x for x in L if x["sukces"]), L[0])  # pierwszy udany układ; gdy żaden, pierwszy nieudany (opisane w raporcie)
    w, _ = U.S.swiat(co, 1.0, 5); m, d = w.m, w.d
    for n, c in (("klocek", (0.16, 0.42, 0.78, 1)), ("klocek2", (0.9, 0.55, 0.15, 1)), ("stol", (0.80, 0.78, 0.73, 1)), *((s, (0.16, 0.42, 0.78, 1)) for s in ("s1", "s2", "s3", "s4")), *((s, (0.55, 0.5, 0.45, 0.45)) for s in ("scianka1", "scianka2", "tyl", "dach"))):
        g = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
        if g >= 0:
            m.geom_rgba[g] = c; m.geom_matid[g] = -1
    m.vis.headlight.ambient[:], m.vis.headlight.diffuse[:] = 0.45, 0.5
    k, o, r = mujoco.MjvCamera(), mujoco.MjvOption(), mujoco.Renderer(m, 240, 300); o.geomgroup[3] = 0
    k.lookat[:], k.distance, k.azimuth, k.elevation = [q["st"][0], q["st"][1], 0.05], 0.42, 60, -22; s, K = np.array(q["slad"]), []
    for i in np.linspace(0, len(s) - 1, 5).astype(int):
        d.qpos[:] = s[i]; mujoco.mj_forward(m, d); r.update_scene(d, camera=k, scene_option=o); K.append(r.render().copy())
    cv2.imwrite(str(WY / f"ruch_{z.replace(' ', '_')}.jpg"), cv2.cvtColor(np.concatenate(K, 1), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 82]); r.close(); print(z, q["seed"], round(q["blad_mm"], 1), q["sukces"])
