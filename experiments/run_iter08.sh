#!/bin/bash
# Iteracja 8: tablice n-gramów kwantyzowane po treningu (8/4/3/2/1 bit) dla 2^14, 2^16, 2^18 wierszy.
cd "$(dirname "$0")/.." || exit 1
b() { python3 experiments/lm_bench.py "$@" --d 96 --seed 0 --ngram_orders 2,3,4,6 --ng_ptq_bits 8,4,3,2,1; }
b --name ng16q_s0 --ngram_rows_log2 16
b --name ng14q_s0 --ngram_rows_log2 14
b --name ng18q_s0 --ngram_rows_log2 18
