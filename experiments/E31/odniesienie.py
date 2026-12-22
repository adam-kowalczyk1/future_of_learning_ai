"""E31: dawne metody (E29 DIS, E30 komisja) i XFeat na tych samych nagraniach i końcach ruchów co modele. python odniesienie.py KAT WZÓR METODA WYJŚCIE"""
import sys, time
from pathlib import Path
import numpy as np
import porownaj31 as Q

if __name__ == "__main__":
    kat, wz, nm, wy = sys.argv[1:5]; wy = Q.R / wy; wy.mkdir(parents=True, exist_ok=True)
    if nm == "xfeat":
        import modele31 as M; m = M.XF()
    else:
        import e30 as P
    import cv2
    for f in sorted(Path(kat).glob(wz)):
        o = wy / f"{f.stem}_{nm}_k1.npz"
        if o.exists():
            continue
        I, uv, vis, Z = Q.wczytaj(f); n = (len(I) - 1) // 36; g = lambda i: np.array(I[i]) if I[i].ndim == 2 else cv2.cvtColor(np.array(I[i]), cv2.COLOR_RGB2GRAY); u, KP, KW, T = uv[0].astype(float), [], [], []
        if nm == "xfeat":
            m.start(np.array(I[0]), u)
        for j in range(n):
            t = time.time()
            if nm == "xfeat":
                p, w = m.krok(np.array(I[36 * (j + 1)]))
            else:
                G = [g(i) for i in range(36 * j, 36 * j + 37)]
                if nm == "dis":
                    D = P.B.dis(True); w = 1.0
                    for a, b in zip(G[:-1], G[1:]):
                        u = P.V.sledz(D, a, b, u)[0]
                else:
                    u, w = P.glos(G, u)
                p = u
            T.append(time.time() - t); KP.append(p); KW.append(w)
        e = np.linalg.norm(np.array(KP) - uv[36::36][:n], axis=1); np.savez_compressed(o, P0=uv[:1], KP=np.array(KP)[:, None], KW=np.array(KW, float)[:, None], T=np.array(T), uv=uv[36::36][:n], vis=vis[36::36][:n], g=Z["g"], swiat=Z["swiat"]); print(o.stem, e.round(1).tolist(), "ms/ruch", round(1e3 * float(np.median(T))), flush=True)
