#!/bin/bash
# Iteracja 64: pułapka gotowej podpowiedzi przy d = 240 — priorytet zliczeń od kroku 0 (P0) wobec włączanego w krokach 600–1000 (PA).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --tables counts --novel 0 --timeout_s 2400 --d 240 --eval_every 500"
run() { n=$1; s=$2; lr=$3; shift 3; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" --lr "$lr" $E "$@" | tail -1 | cut -c1-200; }
best() { .venv/bin/python -c "import json,sys; a,b=sys.argv[1],sys.argv[2]; va=json.load(open('logs/$1_lr'+a+'_s0.json'))['final_val_bpb']; vb=json.load(open('logs/$1_lr'+b+'_s0.json'))['final_val_bpb']; print(a if va<=vb else b)" "$2" "$3"; }
run h64_P0_lr0.004_s0 0 0.004
run h64_PA_lr0.004_s0 0 0.004 --prior_ramp 600,1000
run h64_P0_lr0.002_s0 0 0.002
run h64_PA_lr0.008_s0 0 0.008 --prior_ramp 600,1000
B0=$(best h64_P0 0.004 0.002); BA=$(best h64_PA 0.004 0.008); echo "najlepsze lr: P0 $B0, PA $BA"
for s in 1 2; do run h64_P0_lr${B0}_s$s $s $B0; run h64_PA_lr${BA}_s$s $s $BA --prior_ramp 600,1000; done
