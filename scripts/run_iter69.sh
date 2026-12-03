#!/bin/bash
# Iteracja 69: przepis przy równym czasie (103,9 s) — bez tablic / tablice uczone / priorytet zliczeń późno / jedno i drugie.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --novel 0"
.venv/bin/python scripts/lr_bracket.py --tag m69_R1 --start 0.032 -- $E --ngram_orders 2,3,4,6
.venv/bin/python scripts/lr_bracket.py --tag m69_R3 --start 0.032 -- $E --ngram_orders 2,3,4,6 --tables both --prior_ramp 0.3,0.5
.venv/bin/python scripts/lr_bracket.py --tag m69_R2 --start 0.032 -- $E --ngram_orders 2,3,4,6 --tables counts --prior_ramp 0.3,0.5
.venv/bin/python scripts/lr_bracket.py --tag m69_R0 --start 0.032 -- $E
.venv/bin/python scripts/lm.py --name m69_R1_check --seed 0 --lr 0.064 $E --ngram_orders 2,3,4,6 | tail -1 | cut -c1-200
