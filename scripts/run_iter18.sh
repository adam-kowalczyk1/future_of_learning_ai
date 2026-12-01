#!/bin/bash
# Iteracja 18: czy tablice n-gramów pomagają także większemu modelowi (d = 240) na enwik8; 3 seedy.
cd "$(dirname "$0")/.." || exit 1
r() { .venv/bin/python scripts/lm.py "$@" --corpus data/dl_enwik8/enwik8 --d 240 --timeout_s 1200; }
for s in 0 1 2; do
  [ -f logs/e8_fp240_s$s.json ] || r --name e8_fp240_s$s --seed $s
  r --name e8_fp240_ng16_s$s --seed $s --ngram_orders 2,3,4,6 --ng_ptq_bits 4
done
