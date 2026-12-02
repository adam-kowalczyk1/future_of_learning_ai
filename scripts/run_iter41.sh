#!/bin/bash
# Iteracja 41: 1 warstwa + tablice + Muon trenowane 400 kroków (krótki budżet × płytki model), lr strojone (enwik8).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6 --ng_ptq_bits 4 --layers 1 --steps 400 --eval_every 100"
.venv/bin/python scripts/lr_bracket.py --tag p41_L1d96_400 --start 0.064 -- $E
.venv/bin/python scripts/lr_bracket.py --tag p41_L1d64_400 --start 0.064 -- $E --d 64
.venv/bin/python scripts/lr_bracket.py --tag p41_L1d32_400 --start 0.064 -- $E --d 32
