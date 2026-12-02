#!/bin/bash
# Iteracja 55: arena strumieniowa (magazyn rosnący w trakcie czytania) wobec PPMd; maszyna nieobciążona, sekwencyjnie.
cd "$(dirname "$0")/.." || exit 1
T="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --sorted_k 8 --sorted_c 4 --sorted_mode stream --train_from 0.5"
.venv/bin/python scripts/lr_bracket.py --tag s55_DT --start 0.032 -- $T --ngram_orders 2,3,4,6
.venv/bin/python scripts/lm.py --name s55_D_s0 --seed 0 --lr 0.064 $T | tail -1 | cut -c1-200
