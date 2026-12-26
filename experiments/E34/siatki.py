"""Uproszczone siatki ramienia (zlepienie wierzchołków w kratkę): obraz 128 px wygląda tak samo, a rysuje się szybciej."""
import numpy as np
from pathlib import Path


def stl(p):
    b = Path(p).read_bytes(); n = int(np.frombuffer(b, "<u4", 1, 80)[0])
    t = np.frombuffer(b, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)
    return t["v"].reshape(-1, 3).astype(float)


def uprosc(p, krata=0.004):
    v = stl(p); k = np.round(v / krata).astype(int); _, i = np.unique(k, axis=0, return_inverse=True); i = i.ravel()
    w = np.stack([np.bincount(i, v[:, j]) for j in range(3)], 1) / np.bincount(i)[:, None]
    f = i.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    _, u = np.unique(np.sort(f, 1), axis=0, return_index=True)
    return w, f[np.sort(u)]


if __name__ == "__main__":
    A = Path(__file__).resolve().parents[2] / "data/so101_tabletop/robotstudio_so101/assets"
    for p in sorted(A.glob("*.stl")):
        w, f = uprosc(p); print(p.name, len(stl(p)) // 3, "->", len(f))
