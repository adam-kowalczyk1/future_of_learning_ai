#!/bin/bash
# Iteracja 37: optymalizator wierszowy dla tablic n-gramów (tylko użyte wiersze); mnożnik lr tablic strojony (enwik8, 2000 kroków).
cd "$(dirname "$0")/.." || exit 1
.venv/bin/python scripts/lr_bracket.py --tag e37_rows --param table_lr_mult --start 1 -- --corpus data/dl_enwik8/enwik8 --opt muon --muon_lr 0.04 --lr 0.064 --ngram_orders 2,3,4,6 --ng_ptq_bits 4 --table_opt rows
