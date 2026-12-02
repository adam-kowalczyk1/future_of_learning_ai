#!/bin/bash
# Iteracja 56: przeniesienie w arenie strumieniowej (enwik8 → kod bez kroku gradientu) i trening od zera na kodzie.
cd "$(dirname "$0")/.." || exit 1
T="--time_budget_s 103.9 --eval_every 100000000 --timeout_s 1800 --opt muon --muon_lr 0.04 --layers 1 --bs 256 --sorted_k 8 --sorted_c 4 --sorted_mode stream --train_from 0.5"
for s in 0 1 2; do .venv/bin/python scripts/lm.py --name s56_XD_s$s --seed $s --lr 0.064 --corpus data/dl_enwik8/enwik8 $T --eval_also data/code.bin | tail -1 | cut -c1-200; done
.venv/bin/python scripts/lm.py --name s56_XDT_s0 --seed 0 --lr 0.032 --corpus data/dl_enwik8/enwik8 $T --ngram_orders 2,3,4,6 --eval_also data/code.bin | tail -1 | cut -c1-200
.venv/bin/python scripts/lr_bracket.py --tag s56_CD --start 0.032 -- --corpus data/code.bin $T
