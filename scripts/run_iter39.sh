#!/bin/bash
# Iteracja 39: ramiona z granicy FLOPs (1 warstwa d = 32; 0 warstw) przy 5000 kroków, lr strojone (enwik8).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --ng_ptq_bits 4 --steps 5000 --eval_every 500 --timeout_s 1800 --layers"
.venv/bin/python scripts/lr_bracket.py --tag s39_L1d32_5000 --start 0.064 -- $E 1 --d 32 --opt muon --muon_lr 0.04
.venv/bin/python scripts/lr_bracket.py --tag s39_L0d96_5000 --start 0.032 -- $E 0
