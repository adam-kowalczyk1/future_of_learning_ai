#!/bin/bash
# Iteracja 63: priorytet zliczeń od kroku 0, ale z wagami mieszania startującymi od zera (P0z); 2000 kroków.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --tables counts --novel 0 --timeout_s 1800 --eval_every 250 --mix_zero 1"
run() { n=$1; s=$2; lr=$3; shift 3; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" --lr "$lr" $E "$@" | tail -1 | cut -c1-200; }
run g63_P0z_lr0.004_s0 0 0.004; run g63_P0z_lr0.008_s0 0 0.008
B=$(.venv/bin/python -c "import json; a=json.load(open('logs/g63_P0z_lr0.004_s0.json'))['final_val_bpb']; b=json.load(open('logs/g63_P0z_lr0.008_s0.json'))['final_val_bpb']; print('0.004' if a<=b else '0.008')")
echo "P0z najlepsze lr: $B"
for s in 1 2; do run g63_P0z_lr${B}_s$s $s $B; done
