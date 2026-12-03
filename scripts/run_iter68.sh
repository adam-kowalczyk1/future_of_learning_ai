#!/bin/bash
# Iteracja 68: sonda liniowa na zamrożonym pniu — sama sieć (N), priorytet od kroku 0 (P0), priorytet włączany później (PA).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --novel 0 --timeout_s 2400 --eval_every 2000"
K="--ngram_orders 2,3,4,6 --tables counts"
for s in 0 1 2; do
  .venv/bin/python scripts/lm.py --name l68_N_s$s  --seed $s --lr 0.008 $E --save data/ckpt68/N_s$s.pt | tail -1 | cut -c1-160
  .venv/bin/python scripts/lm.py --name l68_P0_s$s --seed $s --lr 0.004 $E $K --save data/ckpt68/P0_s$s.pt | tail -1 | cut -c1-160
  .venv/bin/python scripts/lm.py --name l68_PA_s$s --seed $s --lr 0.008 $E $K --prior_ramp 600,1000 --save data/ckpt68/PA_s$s.pt | tail -1 | cut -c1-160
  .venv/bin/python scripts/lm.py --name l68_probe_N_s$s  --seed $s --lr 0.01 $E --load data/ckpt68/N_s$s.pt --probe_steps 500 | tail -1
  .venv/bin/python scripts/lm.py --name l68_probe_P0_s$s --seed $s --lr 0.01 $E $K --load data/ckpt68/P0_s$s.pt --probe_steps 500 | tail -1
  .venv/bin/python scripts/lm.py --name l68_probe_PA_s$s --seed $s --lr 0.01 $E $K --load data/ckpt68/PA_s$s.pt --probe_steps 500 | tail -1
done
