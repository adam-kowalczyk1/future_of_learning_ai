#!/bin/bash
# Iteracja 29: zysk Muon + tablice w funkcji budżetu treningu (5000 i 400 kroków), lr strojone osobno po obu stronach (enwik8).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8"
C="--opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6"
.venv/bin/python scripts/lr_bracket.py --tag t29_base5000 --start 0.008 -- $E --steps 5000 --eval_every 500 --timeout_s 1800
.venv/bin/python scripts/lr_bracket.py --tag t29_combo5000 --start 0.032 -- $E $C --steps 5000 --eval_every 500 --timeout_s 1800
.venv/bin/python scripts/lr_bracket.py --tag t29_base400 --start 0.016 -- $E --steps 400 --eval_every 100
.venv/bin/python scripts/lr_bracket.py --tag t29_combo400 --start 0.032 -- $E $C --steps 400 --eval_every 100
