"""E30 pilot: każdy ruch osobno od PRAWDZIWEGO punktu startu (gdzie punkt widoczny na początku ruchu); zapis wyników i błędów powrotu komisji.
  python pilot_ruchy.py WZÓR KLATKI/s WYJŚCIE"""
import json
import sys

import numpy as np

import sledzenie as S

if __name__ == "__main__":
    fps = int(sys.argv[2]); k = 90 // fps; W = []
    for f in sorted((S.Path(__file__).resolve().parents[2] / "logs/E30/surowe").glob(sys.argv[1])):
        Z = np.load(f); I, uv, vis = np.load(f.with_suffix(".npy"), mmap_mode="r"), Z["uv"], Z["vis"]
        for m in range((len(uv) - 1) // 108):
            a = m * 108
            if not vis[a]:
                continue
            U, fb = S.ruch([np.array(I[i]) for i in range(a, a + 109, k)], uv[a]); W.append(dict(plik=f.name, ruch=m, e=np.linalg.norm(U - uv[a + 108], axis=1).round(2).tolist(), fb=fb.round(2).tolist(), U=U.round(2).tolist(), uv=uv[a + 108].tolist(), u0=uv[a].tolist(), vis=bool(vis[a + 108]), vis_ruch=float(vis[a:a + 109].mean()), dl=float(np.linalg.norm(uv[a + 108] - uv[a]))))
        json.dump(W, open(sys.argv[3], "w"))
    print("koniec", len(W), flush=True)
