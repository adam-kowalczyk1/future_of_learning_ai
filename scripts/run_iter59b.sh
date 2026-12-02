#!/bin/bash
# Iteracja 59, audyt mechanizmu: domknięcie lr dla PA, kontrola bez kolejności (losowe wyłączanie), kontrola odwrotnej kolejności.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --tables counts --novel 0 --timeout_s 1800"
run() { n=$1; s=$2; lr=$3; shift 3; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" --lr "$lr" $E "$@" | tail -1 | cut -c1-200; }
run c59_PA_lr0.016_s0 0 0.016 --prior_ramp 600,1000
run c59_PD_s0 0 0.008 --prior_drop 0.5
run c59_PR_s0 0 0.008 --prior_onoff 700,1600,2000
run c59_P0_lr0.008_s0 0 0.008
run c59_PD_s1 1 0.008 --prior_drop 0.5
run c59_PR_s1 1 0.008 --prior_onoff 700,1600,2000
