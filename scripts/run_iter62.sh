#!/bin/bash
# Iteracja 62: trwałość efektu kolejności — priorytet zliczeń od kroku 0 (P0) wobec włączanego później (PA), 6000 kroków.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --tables counts --novel 0 --timeout_s 3600 --steps 6000 --eval_every 2000"
run() { n=$1; s=$2; lr=$3; shift 3; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" --lr "$lr" $E "$@" | tail -1 | cut -c1-200; }
best() { .venv/bin/python -c "import json; a=json.load(open('logs/$1_lr0.004_s0.json'))['final_val_bpb']; b=json.load(open('logs/$1_lr0.008_s0.json'))['final_val_bpb']; print('0.004' if a<=b else '0.008')"; }
run f62_P0_lr0.004_s0 0 0.004
run f62_PA_lr0.008_s0 0 0.008 --prior_ramp 600,1000
run f62_P0_lr0.008_s0 0 0.008
run f62_PA_lr0.004_s0 0 0.004 --prior_ramp 600,1000
B0=$(best f62_P0); BA=$(best f62_PA); echo "najlepsze lr: P0 $B0, PA $BA"
for s in 1 2; do run f62_P0_lr${B0}_s$s $s $B0; run f62_PA_lr${BA}_s$s $s $BA --prior_ramp 600,1000; done
run f62_PAp_s0 0 $BA --prior_ramp 1800,3000
