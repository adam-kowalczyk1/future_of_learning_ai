#!/bin/bash
# Iteracja 30: granica FLOPs na token przy jakości baseline'u: 0 warstw oraz 1 warstwa o małej szerokości, tablice n-gramów (enwik8, 2000 kroków).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --ng_ptq_bits 4 --layers"
M="--opt muon --muon_lr 0.04"
.venv/bin/python scripts/lr_bracket.py --tag g30_L0d96 --start 0.032 -- $E 0
.venv/bin/python scripts/lr_bracket.py --tag g30_L1d32 --start 0.032 -- $E 1 --d 32 $M
.venv/bin/python scripts/lr_bracket.py --tag g30_L1d48 --start 0.032 -- $E 1 --d 48 $M
.venv/bin/python scripts/lr_bracket.py --tag g30_L1d64 --start 0.032 -- $E 1 --d 64 $M
