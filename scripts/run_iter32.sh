#!/bin/bash
# Iteracja 32: tablice przy d = 240, lr pnia stałe 0,004 (optimum baseline'u), lr tablic strojone osobno (enwik8, 2000 kroków).
cd "$(dirname "$0")/.." || exit 1
.venv/bin/python scripts/lr_bracket.py --tag h32_fp240_ng16 --fixed_trunk_lr 0.004 --start 0.008 --known 0.004:1.8832 -- --corpus data/dl_enwik8/enwik8 --d 240 --ngram_orders 2,3,4,6 --timeout_s 1500
