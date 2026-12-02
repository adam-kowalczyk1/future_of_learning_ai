"""Uczciwy klasyczny punkt odniesienia (cel v4): bity na bajt ostatnich 5% korpusu przy znanych pierwszych 95%.

bpb = 8 · (|C(całość)| − |C(pierwsze 95%)|) / (liczba bajtów walidacji). Kompresor koduje adaptacyjnie, więc w trakcie
walidacji uczy się też z niej samej i widzi nieograniczony kontekst — to PRZEWAGA kompresora względem naszej metryki
(model zamrożony, okna 128 bajtów). Liczby są więc dolnym oszacowaniem trudności pobicia klasyki, nie tą samą metryką.
Użycie: .venv/bin/python scripts/classic_baseline.py data/dl_enwik8/enwik8 [inne korpusy]
"""
import json
import lzma
import sys
import time

import numpy as np
import pyppmd

out = {}
for path in sys.argv[1:]:
    d = np.fromfile(path, dtype=np.uint8).tobytes()
    sp = int(len(d) * 0.95)
    res = {}
    codecs = {
        "ppmd_o6_1g": lambda b: pyppmd.compress(b, max_order=6, mem_size=1 << 30),
        "ppmd_o16_2g": lambda b: pyppmd.compress(b, max_order=16, mem_size=2 << 30),
        "xz_9e_128m": lambda b: lzma.compress(b, format=lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME, "dict_size": 1 << 27}]),
    }
    for name, f in codecs.items():
        t0 = time.process_time()
        a, b = len(f(d)), len(f(d[:sp]))
        res[name] = {"bpb_val_given_train": round(8 * (a - b) / (len(d) - sp), 4), "bpb_whole": round(8 * a / len(d), 4), "cpu_s_both": round(time.process_time() - t0, 1)}
        print(path, name, res[name], flush=True)
    out[path] = res
json.dump(out, open("logs/classic_baseline.json", "w"), indent=1)
