#!/bin/bash
# Iteracja 28: mniejszy pień + tablice + Muon przy równych tokenach; lr AdamW strojone osobno w każdym ramieniu (enwik8, 2000 kroków).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6 --ng_ptq_bits 4"
.venv/bin/python scripts/lr_bracket.py --tag f28_d96L1 --start 0.032 -- $E --layers 1
.venv/bin/python scripts/lr_bracket.py --tag f28_d48L4 --start 0.032 -- $E --d 48
.venv/bin/python scripts/lr_bracket.py --tag f28_d96L2 --start 0.032 -- $E --layers 2
