#!/bin/bash
# Iteracja 65: trwałość pułapki przy d = 240 — 6000 kroków, P0 (lr 0,002) wobec PA (okno 600–1000, lr 0,004), na przemian.
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8 --ngram_orders 2,3,4,6 --tables counts --novel 0 --timeout_s 3600 --d 240 --steps 6000 --eval_every 2000"
run() { n=$1; s=$2; lr=$3; shift 3; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" --lr "$lr" $E "$@" | tail -1 | cut -c1-200; }
for s in 0 1 2; do run i65_P0_s$s $s 0.002; run i65_PA_s$s $s 0.004 --prior_ramp 600,1000; done
run i65_PAp_s0 0 0.004 --prior_ramp 1800,3000
