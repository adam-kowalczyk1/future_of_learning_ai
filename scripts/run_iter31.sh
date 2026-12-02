#!/bin/bash
# Iteracja 31: tablice ZLICZEŃ n-gramów (późna fuzja) zamiast tablic uczonych; AdamW; lr strojone osobno w każdym ramieniu (enwik8, 2000 kroków).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --count_topk 8,4"
.venv/bin/python scripts/lr_bracket.py --tag k31_L4counts --start 0.008 -- $E --tables counts
.venv/bin/python scripts/lr_bracket.py --tag k31_L0counts --start 0.008 -- $E --tables counts --layers 0
.venv/bin/python scripts/lr_bracket.py --tag k31_L4both --start 0.016 -- $E --tables both --ng_ptq_bits 4
