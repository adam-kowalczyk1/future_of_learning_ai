#!/bin/bash
# Iteracja 45: dokładność przy równym czasie treningu (103,9 s czystego czasu): liczba kroków dobrana z czystych czasów kroku.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6 --ng_ptq_bits 4 --timeout_s 1800"
.venv/bin/python scripts/lr_bracket.py --tag q45_L1d96 --start 0.032 -- $E --layers 1 --steps 3300 --eval_every 550
.venv/bin/python scripts/lr_bracket.py --tag q45_L4 --start 0.032 -- $E --steps 1330 --eval_every 266
.venv/bin/python scripts/lr_bracket.py --tag q45_L1d64 --start 0.064 -- $E --layers 1 --d 64 --steps 4150 --eval_every 830
.venv/bin/python scripts/lr_bracket.py --tag q45_L1d32 --start 0.064 -- $E --layers 1 --d 32 --steps 5050 --eval_every 1010
