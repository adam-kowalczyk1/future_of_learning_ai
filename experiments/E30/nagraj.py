"""E30 (śledzenie punktu): nagrania ruchów z prawdziwym położeniem punktu w każdej klatce (prawda tylko do oceny i diagnozy).
Ruchy jak w życiu E29: serwo B z idealnym pomiarem punktu, ≤ 8 ruchów na cel, ten sam generator celów, świat z dzieciństwa i zmiany.
Świat działa w 90 klatkach/s; śledzenie 30 klatek/s dostaje co trzecią klatkę tych samych ruchów.
  python nagraj.py ROBOT CELE KATALOG ZIARNO_OKRESU"""
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "experiments/E29"))
import e29 as E  # noqa: E402

B, V, FPS, KL = E.B, E.V, 90, 108


class Sw90(E.Sw):
    """E29.Sw w 90 klatkach/s; komendy trwają tyle samo (1,2 s)."""

    def __init__(s, robot, ziarno):
        sw0 = B.Swiat; B.Swiat = lambda **k: sw0(**k, fps=FPS)
        try:
            super().__init__(robot, ziarno)
        finally:
            B.Swiat = sw0

    def reset(s, c0):
        s.w.poza(s.dom); return s.krok(c0, KL)


def nagraj(s, n_cel, kat, oi0):
    O = R / kat; O.mkdir(parents=True, exist_ok=True); sw = Sw90(s, 3000 + oi0); ok, _ = E.swiaty(s); swiaty = [ok[0][1]] + [w for _, w in ok[1:5]]
    try:
        ucz = E.UB(dict(M=dict(W5c=None), mapa=np.zeros((7, 6))), sw.k, s)
        for gi in range(n_cel):
            f = O / f"s{s}_c{oi0}_{gi}.npz"
            sw.ustaw(swiaty[gi % 5]); c0, g, nowe = E.cel(sw, oi0, gi); o = sw.reset(c0); u, _ = sw.punkt(); c = c0.copy(); I, uv, vis, enk, kom = [B.szary(o["rgb"][0])], [u.copy()], [True], [o["enkodery"]], [c.copy()]
            for _ in range(E.MAXR):
                if np.linalg.norm(u - g) <= E.STOP_PX or len(I) > 5 * KL:
                    break
                cn, pred = ucz.ruch(u, None, c, g); cn = np.clip(c + np.clip(cn - c, -E.AMAX, E.AMAX), -E.DOM, E.DOM); cn = cn if V.dozwolona(cn, sw.k, E.DOM) else c.copy(); u0 = u.copy()
                for _ in range(KL):
                    o = sw.krok(cn, 1); p, v = sw.punkt(); I.append(B.szary(o["rgb"][0])); uv.append(p); vis.append(v); enk.append(o["enkodery"]); kom.append(cn.copy())
                u = uv[-1].copy(); ucz.obserwuj(u0, None, c, cn, u, None, g, pred); c = cn
            np.savez_compressed(f, I=np.array(I, np.uint8), uv=np.array(uv), vis=np.array(vis), enk=np.array(enk), kom=np.array(kom), g=g, nowe=nowe, swiat=gi % 5); print(s, gi, "ruchy", (len(I) - 1) // KL, "widoczny", round(float(np.mean(vis)), 2), flush=True)
    finally:
        sw.w.zamknij()


if __name__ == "__main__":
    nagraj(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
