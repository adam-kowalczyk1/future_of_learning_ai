#!/bin/bash
# Iteracja 6: haszowane osadzenia n-gramów; awaria jednego biegu nie zatrzymuje pozostałych.
cd "$(dirname "$0")/.." || exit 1
b() { python3 experiments/lm_bench.py "$@"; }
b --name fp96_chk_s0 --d 96 --seed 0
b --name ng16_s0 --d 96 --seed 0 --ngram_orders 2,3,4,6 --ngram_rows_log2 16
b --name ng16_s1 --d 96 --seed 1 --ngram_orders 2,3,4,6 --ngram_rows_log2 16
b --name ng12_s0 --d 96 --seed 0 --ngram_orders 2,3,4,6 --ngram_rows_log2 12
b --name ng16_shift_s0 --d 96 --seed 0 --ngram_orders 2,3,4,6 --ngram_rows_log2 16 --ngram_shift 1000003
