#!/bin/bash
# Iteracja 90: pułapka podpowiedzi przy 18 000 kroków (d = 96), CPU. Wznawialne na poziomie biegu.
cd "$(dirname "$0")/.." || exit 1
echo $$ > logs/iter90.pid
E="--corpus data/dl_enwik8/enwik8 --device cpu --novel 0 --steps 18000 --eval_every 3000 --timeout_s 9000"
P="--ngram_orders 2,3,4,6 --tables counts"
run() { n=$1; shift; [ -f logs/$n.json ] && return; echo "start $n $(date)"; .venv/bin/python scripts/lm.py --name "$n" $E "$@" > logs/$n.log 2>&1; tail -1 logs/$n.log | cut -c1-220; }
run r90_P0_s0 --seed 0 --lr 0.004 $P
run r90_PA_s0 --seed 0 --lr 0.008 $P --prior_ramp 600,1000
run r90_P0_s1 --seed 1 --lr 0.004 $P
run r90_PA_s1 --seed 1 --lr 0.008 $P --prior_ramp 600,1000
# 2026-12-04: B przesunięte na koniec (zmiana wyłącznie kolejności wykonania): kontener był dwukrotnie zamrażany w trakcie B,
# a do werdyktu potrzebne są P0 i PA seeda 1; B jest tylko raportowane, bez kryterium.
run r90_B_s0  --seed 0 --lr 0.016
echo "koniec $(date)"
rm -f logs/iter90.pid
