#!/bin/bash
# Iteracja 13: replikacja tablic n-gramów na enwik8 (3 seedy), kontrola przesuniętych indeksów, odniesienie fp240.
cd "$(dirname "$0")/.." || exit 1
r() { .venv/bin/python scripts/lm.py "$@" --corpus data/dl_enwik8/enwik8; }
NG="--ngram_orders 2,3,4,6 --ngram_rows_log2 16"
for s in 0 1 2; do
  r --name e8_fp96_s$s --seed $s
  r --name e8_ng16_s$s --seed $s $NG --ng_ptq_bits 4
done
r --name e8_ng16_shift_s0 --seed 0 $NG --ngram_shift 1000003
r --name e8_fp240_s0 --seed 0 --d 240 --timeout_s 1500
