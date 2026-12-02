#!/bin/bash
# Iteracja 59: priorytet ze zliczeń włączany od początku (P0) wobec włączanego później (PA, PL); 2000 kroków, na przemian.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --tables counts --novel 0 --timeout_s 1800"
run() { n=$1; s=$2; lr=$3; shift 3; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" --lr "$lr" $E "$@" | tail -1 | cut -c1-200; }
run c59_P0_s0 0 0.004
run c59_PA_lr0.004_s0 0 0.004 --prior_ramp 600,1000
run c59_PA_lr0.008_s0 0 0.008 --prior_ramp 600,1000
run c59_PL_s0 0 0.008 --prior_ramp 1700,2000
BEST=$(.venv/bin/python -c "import json; a=json.load(open('logs/c59_PA_lr0.004_s0.json'))['final_val_bpb']; b=json.load(open('logs/c59_PA_lr0.008_s0.json'))['final_val_bpb']; print('0.004' if a<=b else '0.008')")
echo "PA najlepsze lr: $BEST"
for s in 1 2; do run c59_P0_s$s $s 0.004; run c59_PA_lr${BEST}_s$s $s $BEST --prior_ramp 600,1000; done
