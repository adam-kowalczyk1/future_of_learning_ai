#!/bin/bash
# Iteracja 44: bieg na czas (maszyna nieobciążona): baseline 2000 kroków vs ramiona 400-krokowe z Iteracji 41.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --novel 0"
C="--opt muon --muon_lr 0.04 --lr 0.128 --ngram_orders 2,3,4,6 --steps 400 --eval_every 100"
.venv/bin/python scripts/lm.py --name sr44_base_s0 --seed 0 --lr 0.016 $E | tail -1
for s in 0 1 2; do
  .venv/bin/python scripts/lm.py --name sr44_L1d96_s$s --seed $s $E $C --layers 1 | tail -1
  .venv/bin/python scripts/lm.py --name sr44_L1d64_s$s --seed $s $E $C --layers 1 --d 64 | tail -1
  .venv/bin/python scripts/lm.py --name sr44_L1d32_s$s --seed $s $E $C --layers 1 --d 32 | tail -1
  .venv/bin/python scripts/lm.py --name sr44_L4_s$s --seed $s $E $C | tail -1
done
