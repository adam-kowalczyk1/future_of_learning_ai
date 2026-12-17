"""FLOWER, etap 2: nowy cel i nowa dynamika. Życie 1 (400 prób) jest wzięte z głównego biegu (--slady). Potem uczeń F dostaje 100 prób na NOWY rysunek: od zera albo z pamięcią wcześniejszego życia.
 python przeniesienie.py ZIARNA [-P 5]   → logs/FLOWER/przeniesienie/*.json"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

KAT = Path(__file__).resolve().parents[2] / "logs/FLOWER"


def jedno(a):
    import uczniowie as U
    from kartka import W_, Kartka, cel
    nm, seed = a; f = KAT / "przeniesienie" / f"{nm}_{seed}.json"
    if f.exists():
        return None
    zm = 0.3 if nm.startswith("dyn") else 0.0; w = Kartka(seed, "S", zm); g, _ = cel(w, np.random.default_rng([seed, 3])); st = None; zr = nm.split("_")[1]
    if zr != "zero":
        q = np.load(KAT / f"glowny/S_{'F' if zr == 'tasowana' else zr}_{seed}.npz"); X = q["X"].astype(float); Z = dict(p=q["p"].astype(float), i=q["i"].astype(float), c=q["c"].astype(float), u=np.tile(w.listek, (len(X), 31, 1)), U=np.einsum("tk,nkj->ntj", W_, X))
        if zr == "tasowana":
            j = np.random.default_rng([seed, 15]).permutation(len(X)); Z = dict({k: v[j] for k, v in Z.items()}, U=Z["U"])
        st = (X, Z)
    o = U.zycie(w, g, "F", seed + 5000, 100, start=st); f.write_text(json.dumps(dict(nm=nm, seed=seed, e=np.round(o["e"], 4).tolist(), slad=(o["Z"]["i"].sum(1) > 0).astype(int).tolist()))); return f"{f.stem} {o['e'].min():.3f}"


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("ziarna"); p.add_argument("-P", type=int, default=5); a = p.parse_args(); z0, z1 = map(int, a.ziarna.split("-")); (KAT / "przeniesienie").mkdir(parents=True, exist_ok=True); t0 = time.time()
    L = [(n, s) for s in range(z0, z1 + 1) for n in ("cel_zero", "cel_F", "cel_A", "cel_B2", "cel_tasowana", "dyn_zero", "dyn_F", "dyn_tasowana")]
    with Pool(a.P) as pool:
        for i, r in enumerate(pool.imap_unordered(jedno, L), 1):
            if r:
                print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {r}, {time.time() - t0:.0f} s", flush=True)
    print("GOTOWE przeniesienie", flush=True)
