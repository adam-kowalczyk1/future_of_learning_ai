#!/bin/bash
# Iteracja 16: czy zysk tablic n-gramów utrzymuje się przy 2,5x dłuższym treningu na enwik8 (3 seedy).
cd "$(dirname "$0")/.." || exit 1
r() { .venv/bin/python scripts/lm.py "$@" --corpus data/dl_enwik8/enwik8 --steps 5000 --eval_every 500 --timeout_s 1200; }
for s in 0 1 2; do
  r --name e8L_fp96_s$s --seed $s
  r --name e8L_ng16_s$s --seed $s --ngram_orders 2,3,4,6 --ng_ptq_bits 4
done
