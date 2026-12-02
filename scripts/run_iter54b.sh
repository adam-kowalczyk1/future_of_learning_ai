#!/bin/bash
# Iteracja 54, uzupełnienie: kontrola negatywna (audyt, punkt 2) i bieg eksploracyjny czytnik + tablice (bez werdyktu).
cd "$(dirname "$0")/.." || exit 1
T="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --seed 0 --lr 0.064"
.venv/bin/python scripts/lm.py --name s54_Rshift_s0 $T --sorted_k 8 --sorted_shift 1000 | tail -1 | cut -c1-200
.venv/bin/python scripts/lm.py --name s54_RT_s0 $T --sorted_k 8 --ngram_orders 2,3,4,6 | tail -1 | cut -c1-200
