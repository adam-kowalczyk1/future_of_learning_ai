"""E31 etap 1: wszystkie metody na IDENTYCZNYCH nagraniach, klatka po klatce, bez przyszłych klatek. Prawda (uv) tylko do oceny.
Każdy model śledzi 41 punktów: badany + 40 sąsiadów (12 na okręgach 6 i 14 px, reszta narożniki w promieniu 60 px). Zapis surowych torów; ocena osobno (ocena.py).
  python porownaj31.py KATALOG_NAGRAŃ WZÓR MODEL KROK_KLATEK KATALOG_WYJŚCIA"""
import sys
import time
from pathlib import Path

import cv2
import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "experiments/E31"), str(R / "experiments/E30")]


def sasiedzi(g, u, n=41):
    a = np.linspace(0, 2 * np.pi, 7)[:-1]; P = [u] + [np.asarray(u) + r * np.array([np.cos(x + f), np.sin(x + f)]) for r, f in ((6, 0), (14, 0.5)) for x in a]
    m = np.zeros(g.shape, np.uint8); cv2.circle(m, (int(round(u[0])), int(round(u[1]))), 60, 255, -1); q = cv2.goodFeaturesToTrack(g, n, 0.003, 5, mask=m)
    P = np.vstack([P, q.reshape(-1, 2)] if q is not None else [P]); P = np.vstack([P, np.random.default_rng(0).normal(size=(n, 2)) * 20 + u])[:n]; return np.clip(P, 1, [g.shape[1] - 2, g.shape[0] - 2])


def wczytaj(f):
    Z = np.load(f); I = np.load(f.with_suffix(".npy"), mmap_mode="r") if f.with_suffix(".npy").exists() else Z["I"]; k90 = 3 if len(I) % 36 == 1 and "fps" not in Z.files else 1; return I[::k90], Z["uv"][::k90], Z["vis"][::k90], Z


if __name__ == "__main__":
    kat, wz, nm, k, wy = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), R / sys.argv[5]; wy.mkdir(parents=True, exist_ok=True); m = None
    for f in sorted(Path(kat).glob(wz)):
        o = wy / f"{f.stem}_{nm}_k{k}.npz"
        if o.exists():
            continue
        if m is None:
            import modele31 as M
            m = M.MODELE[nm]()
        I, uv, vis, Z = wczytaj(f); g0 = np.array(I[0]); P0 = sasiedzi(g0 if g0.ndim == 2 else cv2.cvtColor(g0, cv2.COLOR_RGB2GRAY), uv[0]); p, w = m.start(g0, P0); n, T = (len(I) - 1) // 36, []; TP, TW, KP, KW = [p], [w], [], []
        for j in range(n):
            ii = list(range(j * 36 + k, (j + 1) * 36 + 1, k))  # TAPIR: wszystkie klatki jednego ruchu naraz (sprawdzone: różnica < 0,3 px; przyczynowo); pozostałe klatka po klatce
            for blok in ([ii] if nm.startswith("tapir") else [[i] for i in ii]):
                t = time.time(); q = [np.array(I[i]) for i in blok]; pp, ww = m.krok(q) if len(q) > 1 else [x[None] for x in m.krok(q[0])]; T += [(time.time() - t) / len(q)] * len(q); TP += list(pp); TW += list(ww); p, w = pp[-1], ww[-1]
            if hasattr(m, "koniec_ruchu"):
                t = time.time(); p, w = m.koniec_ruchu(); T[-1] += time.time() - t
            KP.append(p); KW.append(w)
        e = np.linalg.norm(np.array(KP)[:, 0] - uv[36::36][:n], axis=1); np.savez_compressed(o, P0=P0, KP=np.array(KP), KW=np.array(KW), TP=np.array(TP), TW=np.array(TW), T=np.array(T), uv=uv[36::36][:n], vis=vis[36::36][:n], g=Z["g"], swiat=Z["swiat"])
        print(o.stem, "błędy", e.round(1).tolist(), "ms", round(1e3 * float(np.median(T))), flush=True)
