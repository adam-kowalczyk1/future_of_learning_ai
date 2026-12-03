#!/bin/bash
# Iteracja 72: kalibracja areny BabyLM 10 mln słów + BLiMP — klasyka, zwykły model bajtowy (B), tablice (T), przepis pod zegarem (R).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/babylm10m/train.bin --blimp data/blimp --novel 0 --timeout_s 3600"
run() { n=$1; s=$2; shift 2; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $E "$@" | tail -1 | cut -c1-260; }
best() { .venv/bin/python -c "import json,sys; r={l: json.load(open(f'logs/b72_{sys.argv[1]}_lr{l}_s0.json'))['final_val_bpb'] for l in sys.argv[2:]}; print(min(r, key=r.get))" "$@"; }
.venv/bin/python scripts/blimp_ngram.py
TB="--ngram_orders 2,3,4,6"
RC="--time_budget_s 103.9 --eval_every 100000000 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --ngram_orders 2,3,4,6 --lr 0.064"
run b72_B_lr0.016_s0 0 --lr 0.016
run b72_T_lr0.032_s0 0 --lr 0.032 $TB
run b72_R_s0 0 $RC
run b72_B_lr0.008_s0 0 --lr 0.008
run b72_B_lr0.032_s0 0 --lr 0.032
run b72_T_lr0.016_s0 0 --lr 0.016 $TB
run b72_T_lr0.064_s0 0 --lr 0.064 $TB
LB=$(best B 0.008 0.016 0.032); LT=$(best T 0.016 0.032 0.064)
echo "najlepsze lr wg val bpb: B $LB, T $LT"
for s in 1 2; do run b72_B_lr${LB}_s$s $s --lr $LB; run b72_T_lr${LT}_s$s $s --lr $LT $TB; done
run b72_B6000_s0 0 --lr $LB --steps 6000 --eval_every 1000
run b72_T6000_s0 0 --lr $LT --steps 6000 --eval_every 1000 $TB
run b72_R_s1 1 $RC
run b72_R_s2 2 $RC
.venv/bin/python scripts/classic_baseline.py data/babylm10m/train.bin 2>&1 | tail -3 | cut -c1-300
