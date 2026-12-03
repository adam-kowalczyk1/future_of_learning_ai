#!/bin/bash
# Iteracja 76: skalowanie z czasem (600 s łącznie) — sieć na ciągu klas słów (KL) wobec przepisu bajtowego (BJ); seedy 0 i 1 na przemian.
cd "$(dirname "$0")/.." || exit 1
C="--novel 0 --timeout_s 3600 --eval_every 100000000 --opt muon --muon_lr 0.04 --bs 256"
run() { n=$1; s=$2; shift 2; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $C "$@" | tail -1 | cut -c1-260; }
for s in 0 1; do
  run t76_KL_s$s $s --corpus data/babylm10m/cls254.bin --cls_blimp data/blimp --time_budget_s 590.9 --layers 4 --lr 0.016
  run t76_BJ_s$s $s --corpus data/babylm10m/train.bin --blimp data/blimp --time_budget_s 600 --layers 1 --lr 0.064 --ngram_orders 2,3,4,6
done
