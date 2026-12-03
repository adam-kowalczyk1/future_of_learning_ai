#!/bin/bash
# Iteracja 71, dalszy ciąg z prerejestracji: najlepsze ramię każdej rodziny przy lr × 0,5 i × 2 (seed 0).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --novel 0 --timeout_s 1800"
run() { n=$1; s=$2; shift 2; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $E "$@" | tail -1 | cut -c1-200; }
run s71_T_S4_lr0.016_s0 0 --lr 0.016 --ngram_orders 2,3,4,6 --bag 4,0.3,io
run s71_T_S4_lr0.064_s0 0 --lr 0.064 --ngram_orders 2,3,4,6 --bag 4,0.3,io
run s71_N_O4_lr0.008_s0 0 --lr 0.008 --bag 4,0.3,o
run s71_N_O4_lr0.032_s0 0 --lr 0.032 --bag 4,0.3,o
