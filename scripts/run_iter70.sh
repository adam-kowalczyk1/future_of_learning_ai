#!/bin/bash
# Iteracja 70: głosy posortowanej pamięci dodane do LOGITÓW od kroku 0 (O0) wobec włączanych później (OL); arena strumieniowa, 700 kroków.
cd "$(dirname "$0")/.." || exit 1
T="--corpus data/dl_enwik8/enwik8 --steps 700 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --sorted_k 8 --sorted_out 1 --sorted_mode stream --train_from 0.5 --ngram_orders 2,3,4,6 --lr 0.032 --novel 0"
run() { n=$1; s=$2; shift 2; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $T "$@" | tail -1 | cut -c1-200; }
for s in 0 1 2; do run n70_O0_s$s $s; run n70_OL_s$s $s --reader_ramp 0.25,0.45; done
