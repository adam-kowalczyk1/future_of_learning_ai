#!/bin/bash
# Iteracja 40: pełna epoka enwik8 (11 600 kroków = 95 M tokenów): baseline, 4 warstwy + tablice + Muon, 1 warstwa + tablice + Muon.
cd "$(dirname "$0")/.." || exit 1
# Start dopiero po pliku-fladze: najpierw na nieobciążonej maszynie robię pomiar szybkości wnioskowania (Iteracja 43).
until [ -f logs/GO_iter40 ]; do sleep 10; done
E="--corpus data/dl_enwik8/enwik8 --steps 11600 --eval_every 1160 --timeout_s 3600"
C="--opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6 --ng_ptq_bits 4"
.venv/bin/python scripts/lr_bracket.py --tag ep40_base --start 0.004 -- $E
.venv/bin/python scripts/lr_bracket.py --tag ep40_combo --start 0.032 -- $E $C
.venv/bin/python scripts/lr_bracket.py --tag ep40_L1combo --start 0.016 -- $E $C --layers 1
