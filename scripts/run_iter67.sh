#!/bin/bash
# Iteracja 67: priorytet zliczeń ze STAŁĄ wagą (bez uczenia wag mieszania) od kroku 0 (P0) wobec włączanego w krokach 600–1000 (PA).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --tables counts --novel 0 --timeout_s 2400 --eval_every 500"
run() { n=$1; s=$2; lr=$3; shift 3; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" --lr "$lr" $E "$@" | tail -1 | cut -c1-200; }
for s in 0 1 2; do run k67_a1_P0_s$s $s 0.004 --mix_fixed 1.0; run k67_a1_PA_s$s $s 0.008 --mix_fixed 1.0 --prior_ramp 600,1000; done
run k67_a05_P0_s0 0 0.004 --mix_fixed 0.5; run k67_a05_PA_s0 0 0.008 --mix_fixed 0.5 --prior_ramp 600,1000
