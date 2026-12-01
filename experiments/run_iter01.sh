#!/bin/bash
# Iteracja 1: sześć biegów sekwencyjnie; awaria jednego nie zatrzymuje pozostałych.
cd "$(dirname "$0")/.." || exit 1
b() { python3 experiments/lm_bench.py "$@"; }
b --name fp96_s0 --d 96 --seed 0
b --name fp96_s1 --d 96 --seed 1
b --name tern240_s0 --d 240 --wq ternary --aq 8 --seed 0
b --name tern240_s1 --d 240 --wq ternary --aq 8 --seed 1
b --name fp240_s0 --d 240 --seed 0
b --name fp96_flops_s0 --d 96 --seed 0 --steps 10870 --eval_every 1000
