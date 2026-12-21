"""E30 pilot: metoda „sztywno” na pojedynczych ruchach. python pilot_sztywno.py WZÓR KLATKI/s"""
import sys
import numpy as np
import sledzenie as S
if __name__ == "__main__":
    k = 90 // int(sys.argv[2]); D = S.Path(__file__).resolve().parents[2] / "logs/E30/surowe"; W = []
    V = dict(sig22={}, sig12=dict(sig=12.0), lam2=dict(lam=0.2), lam002=dict(lam=0.002))
    for f in sorted(D.glob(sys.argv[1])):
        Z = np.load(f); I = np.load(f.with_suffix(".npy"), mmap_mode="r"); uv, vis = Z["uv"], Z["vis"]
        for a in range(0, len(uv) - 1, 108):
            if vis[a] and vis[a + 108]:
                G = [np.array(I[i]) for i in range(a, a + 52, k)] + [np.array(I[a + 108])]; t = uv[a + 108]; W.append([np.linalg.norm(S.tor(S.KOMISJA["okno"], G, uv[a]) - t)] + [np.linalg.norm(S.sztywno(G, uv[a], **kw)[0] - t) for kw in V.values()])
    W = np.array(W)
    for j, n in enumerate(["okno", *V]):
        e = W[:, j]; print(f"{sys.argv[1]} {n:7s} n={len(e)} med {np.median(e):.2f} p75 {np.percentile(e, 75):.1f} p90 {np.percentile(e, 90):.0f} ≤5 {np.mean(e <= 5):.2f} ≤10 {np.mean(e <= 10):.2f}", flush=True)
