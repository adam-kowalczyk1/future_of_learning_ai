#!/bin/bash
# Iteracja 75: sieć ucząca się na ciągu KLAS słów (jeden bajt = klasa tokenu); równy czas łączny (94,8 s treningu + 9,1 s przygotowania).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/babylm10m/cls254.bin --cls_blimp data/blimp --novel 0 --timeout_s 3600 --time_budget_s 94.8 --eval_every 100000000 --opt muon --muon_lr 0.04 --bs 256"
run() { n=$1; s=$2; shift 2; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $E "$@" | tail -1 | cut -c1-260; }
T="--ngram_orders 2,3,4,6"
run k75_L1T_lr0.064_s0 0 --layers 1 --lr 0.064 $T
run k75_L4T_lr0.032_s0 0 --layers 4 --lr 0.032 $T
run k75_L4N_lr0.016_s0 0 --layers 4 --lr 0.016
run k75_L1T_lr0.032_s0 0 --layers 1 --lr 0.032 $T
run k75_L4T_lr0.064_s0 0 --layers 4 --lr 0.064 $T
run k75_L4N_lr0.032_s0 0 --layers 4 --lr 0.032
BEST=$(.venv/bin/python -c "
import json, glob
r = {f: json.load(open(f))['cls_blimp']['macro_dev'] for f in glob.glob('logs/k75_*_s0.json')}
print(max(r, key=r.get).split('k75_')[1].split('_s0')[0])")
echo "wybrany wariant: $BEST"
case $BEST in L1T*) A="--layers 1 $T";; L4T*) A="--layers 4 $T";; *) A="--layers 4";; esac
LR=${BEST#*_lr}
for s in 1 2; do run k75_${BEST}_s$s $s $A --lr $LR; done
