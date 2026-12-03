#!/bin/bash
# Iteracja 76, dokończenie po przerwaniu sesji (2026-12-03 ok. 07:01; ukończony był tylko t76_KL_s0): brakujące biegi BJ_s0, KL_s1, BJ_s1.
# Biegi pod zegarem: przed każdym czekamy, aż 1-minutowe obciążenie maszyny spadnie poniżej 3,5 (najwyżej 20 min), i zapisujemy je w logu.
cd "$(dirname "$0")/.." || exit 1
C="--novel 0 --timeout_s 3600 --eval_every 100000000 --opt muon --muon_lr 0.04 --bs 256"
quiet() { for i in $(seq 60); do l=$(sysctl -n vm.loadavg | awk '{print $2}'); if awk "BEGIN{exit !($l < 3.5)}"; then break; fi; /bin/sleep 20; done; echo "obciążenie przed biegiem $1: $(sysctl -n vm.loadavg)"; }
run() { n=$1; s=$2; shift 2; quiet "$n"; .venv/bin/python scripts/lm.py --name "$n" --seed "$s" $C "$@" | tail -1 | cut -c1-260; }
run t76_BJ_s0 0 --corpus data/babylm10m/train.bin --blimp data/blimp --time_budget_s 600 --layers 1 --lr 0.064 --ngram_orders 2,3,4,6
run t76_KL_s1 1 --corpus data/babylm10m/cls254.bin --cls_blimp data/blimp --time_budget_s 590.9 --layers 4 --lr 0.016
run t76_BJ_s1 1 --corpus data/babylm10m/train.bin --blimp data/blimp --time_budget_s 600 --layers 1 --lr 0.064 --ngram_orders 2,3,4,6
