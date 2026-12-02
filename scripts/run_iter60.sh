#!/bin/bash
# Iteracja 60: czytnik pamięci na wejściu od początku (DT) wobec włączanego później (DL, DL2); arena strumieniowa, na przemian.
cd "$(dirname "$0")/.." || exit 1
T="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --sorted_k 8 --sorted_c 4 --sorted_mode stream --train_from 0.5 --ngram_orders 2,3,4,6 --lr 0.032 --novel 0"
run() { n=$1; s=$2; shift 2; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $T "$@" | tail -1 | cut -c1-200; }
run d60_DT_s0 0; run d60_DL_s0 0 --reader_ramp 0.25,0.45; run d60_DL2_s0 0 --reader_ramp 0.1,0.2
run d60_DT_s1 1; run d60_DL_s1 1 --reader_ramp 0.25,0.45
run d60_DT_s2 2; run d60_DL_s2 2 --reader_ramp 0.25,0.45
