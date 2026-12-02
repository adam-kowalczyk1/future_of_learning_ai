"""Pomiar szybkości wnioskowania zegarem (uruchamiać na NIEOBCIĄŻONEJ maszynie).
Dwa tryby: (1) przepustowość wsadowa — okna 64 × 128 jak w ewaluacji; (2) generacja token po tokenie przy wsadzie 1
z pełnym przeliczeniem kontekstu 128 (bez pamięci podręcznej kluczy — tak działa obecny kod modelu).
Wagi losowe: szybkość nie zależy od wartości wag. Jakość (val bpb po 2000 krokach) dołączana z wcześniejszych iteracji.
Przykład: .venv/bin/python scripts/bench_infer.py --out logs/infer_speed.json
"""
import argparse
import json
import statistics as st
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.models.lm import ByteLM, LMConfig, cost

ROWS = 65536
# nazwa, d, warstwy, tablice, val bpb po 2000 krokach (średnia z 3 seedów), źródło
VARIANTS = [("baseline 4 warstwy d=96", 96, 4, 0, 2.1225, "Iteracja 21"), ("4 warstwy d=96 + tablice + Muon", 96, 4, 4, 1.8186, "Iteracja 24"),
            ("1 warstwa d=96 + tablice + Muon", 96, 1, 4, 1.8580, "Iteracja 28"), ("1 warstwa d=64 + tablice + Muon", 64, 1, 4, 1.8834, "Iteracja 30"),
            ("1 warstwa d=32 + tablice + Muon", 32, 1, 4, 1.9498, "Iteracja 30"), ("0 warstw d=96 + tablice", 96, 0, 4, 2.0804, "Iteracja 30"),
            ("baseline 4 warstwy d=240", 240, 4, 0, 1.9018, "Iteracja 26")]
ap = argparse.ArgumentParser()
ap.add_argument("--devices", default="mps,cpu")
ap.add_argument("--reps", type=int, default=30)
ap.add_argument("--blocks", type=int, default=5)
ap.add_argument("--stream_tokens", type=int, default=64)
ap.add_argument("--out", required=True)
a = ap.parse_args()


def sync(dev):
    if dev == "mps":
        torch.mps.synchronize()


@torch.no_grad()
def bench(model, dev, nt, B, T, reps, blocks):
    """Mediana czasu jednego przebiegu w przód (s) z `blocks` bloków po `reps` powtórzeń, po rozgrzewce."""
    x = torch.randint(0, 256, (B, T), device=dev)
    ng = [torch.randint(0, ROWS + 1, (B, T), device=dev) for _ in range(nt)]
    for _ in range(5):
        model(x, ng)
    sync(dev)
    ts = []
    for _ in range(blocks):
        t0 = time.perf_counter()
        for _ in range(reps):
            model(x, ng)
        sync(dev)
        ts.append((time.perf_counter() - t0) / reps)
    return st.median(ts)


out = {"watki_cpu": torch.get_num_threads(), "reps": a.reps, "blocks": a.blocks, "wyniki": {}}
for dev in a.devices.split(","):
    out["wyniki"][dev] = []
    for name, d, L, nt, bpb, src in VARIANTS:
        torch.manual_seed(0)
        m = ByteLM(LMConfig(d, L, 4, 128, "fp", 0, nt, ROWS if nt else 0)).to(dev).eval()
        tb = bench(m, dev, nt, 64, 128, a.reps, a.blocks)
        ts = bench(m, dev, nt, 1, 128, a.stream_tokens, a.blocks)  # jeden token generacji = jeden przebieg po oknie 1 × 128
        c = cost(m)
        r = {"wariant": name, "val_bpb_2000": bpb, "zrodlo_bpb": src, "tokeny_na_s_wsad64": round(64 * 128 / tb), "ms_na_token_strumien": round(ts * 1e3, 3),
             "flops_fwd_tok": c["flops_fwd_tok"], "model_mb_fp16": c["mbytes"]}
        out["wyniki"][dev].append(r)
        print("SZYBKOSC", dev, json.dumps(r, ensure_ascii=False), flush=True)
        del m
json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)
