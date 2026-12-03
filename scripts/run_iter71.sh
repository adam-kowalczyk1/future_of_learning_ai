#!/bin/bash
# Iteracja 71: tymczasowa faza worków bajtów (superpozycja) wobec zwykłego treningu; 2000 kroków, równa liczba kroków, seed 0.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --novel 0 --timeout_s 1800"
run() { n=$1; s=$2; shift 2; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $E "$@" | tail -1 | cut -c1-200; }
run s71_N_ref_s0 0 --lr 0.016
run s71_N_S4_s0 0 --lr 0.016 --bag 4,0.3,io
run s71_T_ref_s0 0 --lr 0.032 --ngram_orders 2,3,4,6
run s71_T_S4_s0 0 --lr 0.032 --ngram_orders 2,3,4,6 --bag 4,0.3,io
run s71_N_O4_s0 0 --lr 0.016 --bag 4,0.3,o
run s71_T_S8_s0 0 --lr 0.032 --ngram_orders 2,3,4,6 --bag 8,0.3,io
