#!/bin/bash
# Iteracja 58: wagi jednobitowe bez wag ukrytych (Bop) i z poprawką krzywizną; metryka okien, 103,9 s.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --novel 0"
.venv/bin/python scripts/lm.py --name b58_fp_s0 --seed 0 --lr 0.008 $E | tail -1 | cut -c1-200
.venv/bin/python scripts/lr_bracket.py --tag b58_ste --start 0.004 -- $E --wq binste
.venv/bin/python scripts/lr_bracket.py --tag b58_bop --param flip_frac --start 0.003 -- $E --lr 0.008 --wq bin --opt bop
.venv/bin/python scripts/lr_bracket.py --tag b58_bopc --param flip_frac --start 0.006 -- $E --lr 0.008 --wq bin --opt bopc
