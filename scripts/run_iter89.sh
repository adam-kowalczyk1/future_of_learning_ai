#!/bin/bash
# Iteracja 89: powtórka wyniku 59 (B / P0 / PA, d = 96, 2000 kroków, enwik8) na maszynie bez GPU. Wznawialne: pomija biegi z plikiem wyniku.
cd "$(dirname "$0")/.." || exit 1
echo $$ > logs/iter89.pid
E="--corpus data/dl_enwik8/enwik8 --device cpu --novel 0 --timeout_s 3600"
P="--ngram_orders 2,3,4,6 --tables counts"
run() { n=$1; shift; [ -f logs/$n.json ] && return; .venv/bin/python scripts/lm.py --name "$n" $E "$@" > logs/$n.log 2>&1; tail -1 logs/$n.log | cut -c1-220; }
for s in 0 1 2; do
  run r89_B_s$s  --seed $s --lr 0.016
  run r89_P0_s$s --seed $s --lr 0.004 $P
  run r89_PA_s$s --seed $s --lr 0.008 $P --prior_ramp 600,1000
done
echo "koniec $(date)"
rm -f logs/iter89.pid
