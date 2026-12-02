#!/bin/bash
# Iteracja 53, kontrola: czy lr punktu odniesienia (0,008) leży wewnątrz siatki także przy budżecie 588 s.
cd "$(dirname "$0")/.."
E="--corpus data/dl_enwik8/enwik8 --time_budget_s 588 --eval_every 100000000 --timeout_s 3600"
.venv/bin/python scripts/lr_bracket.py --tag y53_B --start 0.016 --known 0.008:1.8516 --seeds 1 -- $E
.venv/bin/python scripts/lm.py --name y53_B_lr0.004_s0 --seed 0 --lr 0.004 $E | tail -1 | cut -c1-200
