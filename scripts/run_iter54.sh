#!/bin/bash
# Iteracja 54: czytnik posortowanych kontekstów; uruchamiać na nieobciążonej maszynie, sekwencyjnie.
cd "$(dirname "$0")/.." || exit 1
T="--time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256"
A="--corpus data/dl_enwik8/enwik8"
.venv/bin/python scripts/classic_baseline.py data/dl_enwik8/enwik8 data/code.bin
.venv/bin/python scripts/lr_bracket.py --tag s54_R --start 0.016 -- $A $T --sorted_k 8 --eval_also data/code.bin
.venv/bin/python scripts/lm.py --name s54_T_s0 --seed 0 --lr 0.064 $A $T --ngram_orders 2,3,4,6 --eval_also data/code.bin | tail -1 | cut -c1-200
.venv/bin/python scripts/lr_bracket.py --tag s54_S --start 0.016 -- --corpus data/code.bin $T --ngram_orders 2,3,4,6
