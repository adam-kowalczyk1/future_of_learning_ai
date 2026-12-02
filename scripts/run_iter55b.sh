#!/bin/bash
# Iteracja 55, audyt: domknięcie lr od dołu, powtórka 3 seedów z oceną zależną tylko od przeszłości (512 kandydatów), kontrola negatywna.
cd "$(dirname "$0")/.." || exit 1
T="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --sorted_k 8 --sorted_c 4 --sorted_mode stream --train_from 0.5 --ngram_orders 2,3,4,6"
.venv/bin/python scripts/lm.py --name s55b_DT_lr0.016_s0 --seed 0 --lr 0.016 $T | tail -1 | cut -c1-200
for s in 0 1 2; do .venv/bin/python scripts/lm.py --name s55b_DT_lr0.032_s$s --seed $s --lr 0.032 $T | tail -1 | cut -c1-200; done
.venv/bin/python scripts/lm.py --name s55b_DTshift_s0 --seed 0 --lr 0.032 $T --sorted_shift 1000 | tail -1 | cut -c1-200
