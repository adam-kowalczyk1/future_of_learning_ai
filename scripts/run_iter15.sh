#!/bin/bash
# Iteracja 15: uczenie ciągłe przez stronicowanie tablic — pień zamrożony, świeża tablica dla domeny B.
cd "$(dirname "$0")/.." || exit 1
r() { .venv/bin/python scripts/lm.py "$@" --corpus data/code.bin --eval_also data/corpus.bin --steps 1000 --ngram_orders 2,3,4,6; }
for s in 0 1 2; do
  [ -f logs/ckpt_ng_s$s.pt ] || .venv/bin/python scripts/lm.py --name clA_ng_s$s --seed $s --ngram_orders 2,3,4,6 --save logs/ckpt_ng_s$s.pt
  r --name p15_paged_s$s --seed $s --load logs/ckpt_ng_s$s.pt --reset_tables 1 --trunk_lr_mult 0
  r --name p15_frozen_shared_s$s --seed $s --load logs/ckpt_ng_s$s.pt --trunk_lr_mult 0
done
# odniesienie: ten sam model uczony od zera tylko na B przez 1000 kroków
for s in 0 1 2; do .venv/bin/python scripts/lm.py --name p15_scratchB_s$s --seed $s --corpus data/code.bin --steps 1000 --ngram_orders 2,3,4,6; done
