#!/bin/bash
# Iteracja 35: 1 warstwa + tablice + Muon przy 5000 kroków (głębokość × budżet), lr AdamW strojone (enwik8).
cd "$(dirname "$0")/.." || exit 1
.venv/bin/python scripts/lr_bracket.py --tag d35_L1combo5000 --start 0.032 -- --corpus data/dl_enwik8/enwik8 --opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6 --ng_ptq_bits 4 --layers 1 --steps 5000 --eval_every 500 --timeout_s 1800
