"""Strojenie klasycznego punktu odniesienia (zasada: każda strona strojona): PPMd dla kilku rzędów i obu wariantów.
bpb = 8·(|C(całość)| − |C(pierwsze 95%)|)/(bajty walidacji). Użycie: .venv/bin/python scripts/classic_sweep.py data/dl_enwik8/enwik8"""
import json
import sys
import time

import numpy as np
import pyppmd

d = np.fromfile(sys.argv[1], dtype=np.uint8).tobytes()
sp, out = int(len(d) * 0.95), {}
for variant, order, mem in [("I", 8, 2 << 30), ("I", 12, 2 << 30), ("I", 24, 2 << 30), ("I", 32, 2 << 30), ("I", 16, 3 << 30), ("H", 16, 2 << 30), ("H", 32, 2 << 30)]:
    name = f"ppmd{variant}_o{order}_{mem >> 30}g"
    try:
        t0 = time.process_time()
        a, b = (len(pyppmd.compress(x, max_order=order, mem_size=mem, variant=variant)) for x in (d, d[:sp]))
        out[name] = {"bpb_val_given_train": round(8 * (a - b) / (len(d) - sp), 4), "bpb_whole": round(8 * a / len(d), 4), "cpu_s_both": round(time.process_time() - t0, 1)}
    except (pyppmd.PpmdError, ValueError, MemoryError, OverflowError) as e:  # np. limit pamięci wariantu
        out[name] = {"error": str(e)[:80]}
    print(name, out[name], flush=True)
json.dump(out, open("logs/classic_sweep.json", "w"), indent=1)
