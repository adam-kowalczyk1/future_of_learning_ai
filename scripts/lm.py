"""CLI: trening i ocena bajtowego LM na zamrożonym ewaluatorze. Wynik: logs/<name>.json.
Przykład: .venv/bin/python scripts/lm.py --name fp96_s0 --seed 0
          .venv/bin/python scripts/lm.py --name ng16_s0 --ngram_orders 2,3,4,6 --ng_ptq_bits 4,2
"""
import argparse
import json
import signal
import sys
from dataclasses import asdict
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.corpus import load_corpus
from src.eval.lm_eval import val_bpb
from src.eval.lm_novel import novel_mask, val_bpb_by_novelty
from src.learning.quant import quant_rows, table_mbytes
from src.learning.train_lm import train_lm
from src.models.lm import ByteLM, LMConfig, cost
from src.profile.profiler import Profile

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--d", type=int, default=96)
ap.add_argument("--layers", type=int, default=4)
ap.add_argument("--heads", type=int, default=4)
ap.add_argument("--ctx", type=int, default=128)
ap.add_argument("--bs", type=int, default=64)
ap.add_argument("--steps", type=int, default=2000)
ap.add_argument("--eval_every", type=int, default=250)
ap.add_argument("--timeout_s", type=int, default=900, help="twardy limit czasu ściennego; przekroczenie zabija proces")
ap.add_argument("--lr", type=float, default=2e-3)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--wq", choices=["fp", "ternary"], default="fp")
ap.add_argument("--aq", type=int, default=0)
ap.add_argument("--ngram_orders", default="", help="np. 2,3,4,6")
ap.add_argument("--ngram_rows_log2", type=int, default=16)
ap.add_argument("--ngram_shift", type=int, default=0, help="kontrola negatywna: przesunięcie indeksów n-gramów")
ap.add_argument("--ng_ptq_bits", default="", help="np. 8,4,2,1: ocena z tablicami skwantyzowanymi po treningu")
ap.add_argument("--corpus", default="data/corpus.bin")
ap.add_argument("--eval_also", default="", help="drugi korpus: val bpb przed i po treningu (test zapominania)")
ap.add_argument("--load", default="")
ap.add_argument("--save", default="")
ap.add_argument("--trunk_lr_mult", type=float, default=1.0)
ap.add_argument("--reset_tables", type=int, default=0, help="1 = po wczytaniu wag wyzeruj tablice n-gramów (świeża strona pamięci dla nowej domeny)")
ap.add_argument("--novel", type=int, default=1, help="1 = podaj też val bpb na oknach bez dosłownych powtórzeń z treningu")
ap.add_argument("--opt", choices=["adamw", "muon"], default="adamw")
ap.add_argument("--muon_lr", type=float, default=0.02)
ap.add_argument("--device", default="mps")
a = ap.parse_args()
signal.alarm(a.timeout_s)
torch.manual_seed(a.seed)
orders = tuple(int(k) for k in a.ngram_orders.split(",") if k)

with Profile() as prof:
    C = load_corpus(a.corpus, orders, a.ngram_rows_log2, a.ngram_shift, a.device)
    C2 = load_corpus(a.eval_also, orders, a.ngram_rows_log2, a.ngram_shift, a.device) if a.eval_also else None
    cfg = LMConfig(a.d, a.layers, a.heads, a.ctx, a.wq, a.aq, len(orders), C.rows if orders else 0)
    m = ByteLM(cfg).to(a.device)
    if a.load:
        m.load_state_dict(torch.load(a.load, map_location=a.device))
        if a.reset_tables:
            for e in m.ng:
                torch.nn.init.zeros_(e.weight)
    trunk0 = {n: p.detach().clone() for n, p in m.named_parameters() if not n.startswith("ng.")} if a.trunk_lr_mult == 0 else None
    also = {"start": round(val_bpb(m, C2), 4)} if C2 else {}
    curve = train_lm(m, C, a.steps, a.lr, a.bs, a.eval_every, a.trunk_lr_mult, a.name, lambda s: print(s, flush=True), a.opt, a.muon_lr)
    c, ptq = cost(m), {}
    trunk_unchanged = all(torch.equal(p, trunk0[n]) for n, p in m.named_parameters() if n in trunk0) if trunk0 else None
    if orders and a.ng_ptq_bits:
        W0 = [e.weight.data.clone() for e in m.ng]
        base_mb = (c["bits"] - 16 * len(orders) * (C.rows + 1) * a.d) / 8e6
        for b in (int(x) for x in a.ng_ptq_bits.split(",")):
            for e, w in zip(m.ng, W0):
                e.weight.data.copy_(quant_rows(w, b))
            ptq[b] = {"val_bpb": round(val_bpb(m, C), 4), "mbytes": round(base_mb + table_mbytes(len(orders), C.rows, a.d, b), 3)}
            print(f"{a.name} PTQ tablic {b} bit: val_bpb {ptq[b]['val_bpb']} pamięć {ptq[b]['mbytes']} MB", flush=True)
        for e, w in zip(m.ng, W0):
            e.weight.data.copy_(w)
    if C2:
        also["end"] = round(val_bpb(m, C2), 4)
        print(f"{a.name} drugi korpus ({a.eval_also}): val_bpb przed {also['start']} po {also['end']}", flush=True)
    if a.save:
        torch.save(m.state_dict(), a.save)
    by_novelty = val_bpb_by_novelty(m, C, novel_mask(C)) if a.novel else {}
    if by_novelty:
        print(f"{a.name} okna nowe ({by_novelty['n_novel']}): val_bpb {by_novelty['novel']} | wszystkie {by_novelty['all']}", flush=True)

out = {"name": a.name, "cfg": vars(a), "model": asdict(cfg), **c, "ptq": ptq, "also": also, "by_novelty": by_novelty, "trunk_unchanged": trunk_unchanged, "steps": a.steps, "tokens": a.steps * a.bs * a.ctx,
       "final_val_bpb": curve[-1]["val_bpb"], "curve": curve, "profile": prof.report()}
json.dump(out, open(f"logs/{a.name}.json", "w"))
print("WYNIK", json.dumps({k: out[k] for k in ("name", "mbytes", "steps", "tokens", "final_val_bpb", "profile")}), flush=True)
