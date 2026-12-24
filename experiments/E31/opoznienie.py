"""E31: czyste opóźnienie śledzenia jednego punktu (jak w pętli) na wolnym komputerze. Sieci: 6 klatek na ruch, liczone klatka po klatce i całym ruchem naraz; dis: 36 klatek. Pierwszy ruch (rozgrzewka) pominięty.
  python opoznienie.py MODEL..."""
import os, sys, time
from pathlib import Path
import numpy as np
import e31 as Q
import modele31 as M

fs = sorted((Q.R / "logs/E31/surowe").glob("s213_c10*.npy"))[:6]
fs = fs[:int(os.environ.get("E31_N", 6))]
for nm in sys.argv[1:]:
    if nm == "dis":
        D = Q.B.dis(True); T = []
        for f in fs:
            I = [Q.B.szary(np.array(x)) for x in np.load(f, mmap_mode="r")]
            for j in range((len(I) - 1) // 36):
                t = time.time(); [D.calc(I[i], I[i + 1], None) for i in range(j * 36, (j + 1) * 36)]; T.append(time.time() - t)
        print("dis", "ms/ruch (36 klatek)", round(1e3 * np.median(T[1:])), "obciążenie", os.getloadavg()[0].__round__(1), flush=True); continue
    m = M.MODELE[nm](); T1, TR = [], []
    for f in fs:
        I, uv = np.load(f, mmap_mode="r"), np.load(f.with_suffix(".npz"))["uv"]
        for razem in ((0, 1) if nm.startswith("tapir") else (0,)):
            m.start(np.array(I[0]), uv[:1])
            for j in range((len(I) - 1) // 36):
                q = [np.array(I[i]) for i in range(j * 36 + 6, (j + 1) * 36 + 1, 6)]
                if razem:
                    t = time.time(); m.krok(q); TR.append(time.time() - t)
                else:
                    for x in q:
                        t = time.time(); m.krok(x); T1.append(time.time() - t)
    p = lambda T, k: round(1e3 * float(np.percentile(T[k:], 50))) if len(T) > k else None
    print(nm, "ms/klatkę med", p(T1, 6), "p95", round(1e3 * float(np.percentile(T1[6:], 95))), "| ms/ruch naraz med", p(TR, 1), "| n klatek", len(T1), "obciążenie", round(os.getloadavg()[0], 1), flush=True)
