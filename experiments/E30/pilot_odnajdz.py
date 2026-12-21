"""E30 pilot: błąd narastający przez cały cel (do 5 ruchów) i ponowne odnajdywanie punktu z zapamiętanych widoków. python pilot_odnajdz.py WZÓR WYJŚCIE"""
import json
import sys

import numpy as np

import sledzenie as S

if __name__ == "__main__":
    D = S.Path(__file__).resolve().parents[2] / "logs/E30/surowe"; W = []
    for f in sorted(D.glob(sys.argv[1])):
        Z = np.load(f); I = np.load(f.with_suffix(".npy"), mmap_mode="r"); uv, vis = Z["uv"], Z["vis"]; u = uv[0].copy(); g0 = np.array(I[0])
        for m in range((len(uv) - 1) // 108):
            a = m * 108; G = [np.array(I[i]) for i in range(a, a + 52, 3)] + [np.array(I[a + 108])]; u = S.tor(S.KOMISJA["okno"], G, u); t = uv[a + 108]; r = dict(plik=f.name, ruch=m + 1, vis=bool(vis[a + 108]), e=float(np.linalg.norm(u - t)))
            for nm, kw in dict(r16=dict(), r10=dict(r=10), r24=dict(r=24)).items():
                x, v, p = S.odnajdz(g0, uv[0], G[-1], u, **kw); r[nm] = [float(np.linalg.norm(x - t)), v, p]
            W.append(r)
        json.dump(W, open(sys.argv[2], "w"))
    print("koniec", flush=True)
