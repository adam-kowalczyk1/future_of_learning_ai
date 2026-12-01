#!/bin/bash
# Iteracja 26: zysk tablic n-gramów przy modelu 6x większym (d = 240), z lr strojonym osobno dla obu stron (enwik8, 2000 kroków).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --d 240 --timeout_s 1200"
.venv/bin/python scripts/lr_bracket.py --tag a26_fp240 --start 4e-3 --known 2e-3:1.9924 -- $E
.venv/bin/python scripts/lr_bracket.py --tag a26_fp240_ng16 --start 4e-3 --known 2e-3:1.902 -- $E --ngram_orders 2,3,4,6
