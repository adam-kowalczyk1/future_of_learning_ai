#!/bin/bash
# Iteracja 57 (przebieg powtórny): drugi magazyn posortowany po klasach bajtów; odniesienie DT na przemian z ramionami.
cd "$(dirname "$0")/.." || exit 1
T="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --sorted_k 8 --sorted_c 4 --sorted_mode stream --train_from 0.5 --ngram_orders 2,3,4,6 --lr 0.032"
run() { .venv/bin/python scripts/lm.py --name "$1" --seed "$2" $T ${3:+--sorted2 $3} | tail -1 | cut -c1-200; }
run s57_DT_s0 0; run s57_DTK_s0 0 kmeans; run s57_DTH_s0 0 hand; run s57_DTR_s0 0 random
run s57_DT_s1 1; run s57_DTK_s1 1 kmeans
run s57_DT_s2 2; run s57_DTK_s2 2 kmeans
