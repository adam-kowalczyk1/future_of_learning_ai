"""E31: nagrania RGB prawdziwych ruchów ucznia C (idealny pomiar), pierwsze 3 ruchy każdego celu, 36 klatek na ruch, prawda tylko do oceny. python nagraj31.py ROBOT ILE_CELÓW OKRES..."""
import sys

import numpy as np

import e31 as Q
import jednostki as J

E, V, R = Q.E, Q.V, Q.R
RAMPA = int(__import__("os").environ.get("E31_RAMPA", 0))  # 1 = komenda narasta płynnie
if __name__ == "__main__":
    s, n, O = int(sys.argv[1]), int(sys.argv[2]), R / "logs/E31/surowe"; O.mkdir(parents=True, exist_ok=True); sw = E.Sw(s, 3102); ok, _ = Q.swiaty31(s, sw); ucz = J.C(Q.model(s), None, s); ucz.k = sw.k
    for oi in map(int, sys.argv[3:]):
        sw.ustaw(ok[oi][1])
        for gi in range(n):
            c0, g, nowe = E.cel(sw, oi + 300, gi); o = sw.reset(c0); u, _ = sw.punkt(); e, c = o["enkodery"].astype(float), c0.copy(); ucz.nowy_cel(u, g); I, uv, vis = [o["rgb"][0].copy()], [u.copy()], [True]
            for _ in range(3):
                if np.linalg.norm(u - g) <= E.STOP_PX:
                    break
                cn, pred = ucz.ruch(u, e, c, g); cn = np.clip(c + np.clip(cn - c, -E.AMAX, E.AMAX), -E.DOM, E.DOM); cn = cn if V.dozwolona(cn, sw.k, E.DOM) else c.copy()
                for i in range(E.KRW):
                    o = sw.krok(Q.rampa(c, cn, 3 * (i // 3 + 1)) if RAMPA else cn, 1); p, v = sw.punkt(); I.append(o["rgb"][0].copy()); uv.append(p); vis.append(v)
                e2 = o["enkodery"].astype(float); ucz.obserwuj(u, e, c, cn, uv[-1], e2, g, pred); u, e, c = uv[-1].copy(), e2, cn
            f = O / f"s{s}_c{oi + 100 * RAMPA}_{gi}"; np.save(f.with_suffix(".npy"), np.array(I, np.uint8)); np.savez(f.with_suffix(".npz"), uv=np.array(uv), vis=np.array(vis), g=g, swiat=oi, fps=30)
        print(s, ok[oi][0], "nagrane", flush=True)
    sw.w.zamknij()
