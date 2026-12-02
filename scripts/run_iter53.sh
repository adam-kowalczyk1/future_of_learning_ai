#!/bin/bash
# Iteracja 53: równy czas 588 s z zatrzymaniem po czasie; uruchamiać na nieobciążonej maszynie, sekwencyjnie.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --time_budget_s 588 --eval_every 100000000 --timeout_s 3600"
R="--opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6 --ng_ptq_bits 4 --bs 256"
for s in 0 1 2; do .venv/bin/python scripts/lm.py --name y53_base_s$s --seed $s --lr 0.008 $E | tail -1 | cut -c1-200; done
.venv/bin/python scripts/lr_bracket.py --tag y53_L1 --start 0.032 -- $E $R --layers 1
.venv/bin/python scripts/lr_bracket.py --tag y53_L4 --start 0.032 -- $E $R
