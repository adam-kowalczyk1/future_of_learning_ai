"""Wznawialny bieg FLOWER: jedno życie = jeden plik.  python bieg_2.py KATALOG TRYBY METODY ZIARNA N [-P 5] [--pamiec tasowana] [--ukryj]"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402


def jedno(a):
    import uczniowie3 as U
    f, tryb, met, seed, N, kw, A = a
    if f.exists():
        return None
    q, o = U.bieg(tryb, met, seed, N, **kw); q["kw"] = {k: str(v) for k, v in kw.items()}; tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(q, ensure_ascii=False)); tmp.rename(f)
    if A:
        np.savez_compressed(f.with_suffix(".npz"), X=o["X"].astype(np.float32), p=o["Z"]["p"].astype(np.float32), i=o["Z"]["i"].astype(np.int8), c=o["Z"]["c"].astype(np.float32))
    return f"{f.stem} najlepszy {min(q['e']):.3f} {q['czas']:.0f} s"


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("kat"); p.add_argument("tryby"); p.add_argument("metody"); p.add_argument("ziarna"); p.add_argument("N", type=int); p.add_argument("-P", type=int, default=5); p.add_argument("--pamiec"); p.add_argument("--ukryj", action="store_true"); p.add_argument("--slady", action="store_true"); a = p.parse_args()
    k = Path(a.kat); k.mkdir(parents=True, exist_ok=True); z0, z1 = map(int, a.ziarna.split("-")); kw = {}; dop = ""
    if a.pamiec:
        kw["pamiec"] = a.pamiec; dop += "_" + a.pamiec.replace(":", "")
    if a.ukryj:
        kw["ukryj"] = True; dop += "_ukryj"
    L = [(k / f"{t}_{m}{dop}_{s}.json", t, m, s, a.N, kw, a.slady) for s in range(z0, z1 + 1) for t in a.tryby for m in a.metody.split(",")]; t0 = time.time()
    with Pool(a.P) as pool:
        for i, r in enumerate(pool.imap_unordered(jedno, L), 1):
            if r:
                print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {r}, {time.time() - t0:.0f} s", flush=True)
    print("GOTOWE", a.kat, a.tryby, a.metody, a.ziarna, dop, flush=True)
