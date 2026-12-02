#!/bin/bash
# Iteracja 52: równy czas z zatrzymaniem po czasie (103,9 s); uruchamiać na nieobciążonej maszynie, sekwencyjnie.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800"
R="--opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6 --layers 1 --ng_ptq_bits 4"
.venv/bin/python scripts/lr_bracket.py --tag z52_base_bs64 --start 0.008 -- $E
.venv/bin/python scripts/lr_bracket.py --tag z52_base_bs128 --start 0.008 -- $E --bs 128
.venv/bin/python scripts/lr_bracket.py --tag z52_rec_bs256 --start 0.032 -- $E $R --bs 256
.venv/bin/python scripts/lr_bracket.py --tag z52_rec_bs128 --start 0.032 -- $E $R --bs 128
