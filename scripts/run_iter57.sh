#!/bin/bash
# Iteracja 57: drugi magazyn posortowany po klasach bajtów (wyliczone / ręczne / losowe); arena strumieniowa.
cd "$(dirname "$0")/.." || exit 1
T="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --sorted_k 8 --sorted_c 4 --sorted_mode stream --train_from 0.5 --ngram_orders 2,3,4,6 --lr 0.032"
for s in 0 1 2; do .venv/bin/python scripts/lm.py --name s57_DTK_s$s --seed $s $T --sorted2 kmeans | tail -1 | cut -c1-200; done
.venv/bin/python scripts/lm.py --name s57_DTH_s0 --seed 0 $T --sorted2 hand | tail -1 | cut -c1-200
.venv/bin/python scripts/lm.py --name s57_DTR_s0 --seed 0 $T --sorted2 random | tail -1 | cut -c1-200
