#!/bin/bash
# Iteracja 73: tablice kluczowane klasami dystrybucyjnymi słów na bazie przepisu R; równy czas łączny; BabyLM 10 mln słów + BLiMP.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/babylm10m/train.bin --blimp data/blimp --novel 0 --timeout_s 3600 --time_budget_s 103.9 --eval_every 100000000 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --ngram_orders 2,3,4,6"
run() { n=$1; s=$2; shift 2; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $E "$@" | tail -1 | cut -c1-260; }
acc() { .venv/bin/python -c "import json,sys; print(json.load(open(f'logs/w73_{sys.argv[1]}_s0.json'))['blimp']['blimp_macro'])" "$1"; }
C="--word_tables c1,c2,c3 --charge_prep 1"; WC="--word_tables w1,c1,c2,c3 --charge_prep 1"
run w73_Rref_s0 0 --lr 0.064
run w73_RC_s0 0 --lr 0.064 $C
run w73_RW_s0 0 --lr 0.064 --word_tables w1 --charge_prep 1
run w73_RWC_s0 0 --lr 0.064 $WC
run w73_RCr_s0 0 --lr 0.064 $C --word_kind random
if .venv/bin/python -c "import sys; sys.exit(0 if $(acc RWC) > $(acc RC) else 1)"; then A=RWC; AF="$WC"; else A=RC; AF="$C"; fi
echo "wybrane ramię: $A"
for s in 1 2; do
  run w73_Rref_s$s $s --lr 0.064
  run w73_${A}_s$s $s --lr 0.064 $AF
  run w73_${A}r_s$s $s --lr 0.064 $AF --word_kind random
done
run w73_${A}_lr0.032_s0 0 --lr 0.032 $AF
run w73_${A}_lr0.128_s0 0 --lr 0.128 $AF
