#!/bin/bash
# Iteracja 66: czy pułapka zależy od postaci priorytetu — V1: tylko rząd 2; V2: cztery rzędy z dolnym ograniczeniem log-prawdopodobieństwa.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --tables counts --novel 0 --timeout_s 2400 --eval_every 500"
run() { n=$1; s=$2; lr=$3; shift 3; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" --lr "$lr" $E "$@" | tail -1 | cut -c1-200; }
for s in 0 1 2; do
  run j66_V1_P0_s$s $s 0.004 --ngram_orders 2
  run j66_V1_PA_s$s $s 0.008 --ngram_orders 2 --prior_ramp 600,1000
  run j66_V2_P0_s$s $s 0.004 --ngram_orders 2,3,4,6 --prior_floor 6
  run j66_V2_PA_s$s $s 0.008 --ngram_orders 2,3,4,6 --prior_floor 6 --prior_ramp 600,1000
done
