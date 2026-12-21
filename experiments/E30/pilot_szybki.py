"""E30 pilot: szybkie porównanie pojedynczych metod na ruchach (start z prawdziwego punktu, punkt widoczny na początku i końcu).
  python pilot_szybki.py KLATKI/s "nazwa=wyrażenie(g,u);..." """
import sys

import numpy as np

import sledzenie as S

if __name__ == "__main__":
    k = 90 // int(sys.argv[1]); D = S.Path(__file__).resolve().parents[2] / "logs/E30/surowe"; met = {a.split("=", 1)[0]: eval("lambda g, u: " + a.split("=", 1)[1], vars(S)) for a in sys.argv[2].split(";")}; W = []
    for f in sorted(D.glob("*.npz")):
        Z = np.load(f); I = np.load(f.with_suffix(".npy"), mmap_mode="r"); uv, vis = Z["uv"], Z["vis"]
        for a in range(0, len(uv) - 1, 108):
            if vis[a] and vis[a + 108]:
                G = [np.array(I[i]) for i in range(a, a + 52, k)] + [np.array(I[a + 108])]; W.append([np.linalg.norm(uv[a + 108] - uv[a])] + [np.linalg.norm(S.tor(m, G, uv[a]) - uv[a + 108]) for m in met.values()])
    W = np.array(W); dl = W[:, 0]
    for j, n in enumerate(met):
        e = W[:, j + 1]; print(f"{n:10s} n={len(e)} med {np.median(e):.2f} p75 {np.percentile(e, 75):.1f} p90 {np.percentile(e, 90):.0f} ≤5 {np.mean(e <= 5):.2f} ≤10 {np.mean(e <= 10):.2f} | długość <30: {np.mean(e[dl < 30] <= 5):.2f}  30–80: {np.mean(e[(dl >= 30) & (dl < 80)] <= 5):.2f}  >80: {np.mean(e[dl >= 80] <= 5):.2f}", flush=True)
