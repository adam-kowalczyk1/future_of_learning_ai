#!/bin/bash
# Iteracja 81: 16 struktur regulatora × 2 seedy, pełny trening 600 kroków z punktami kontrolnymi 60 / 120 / 600; 6 procesów naraz (CPU).
cd "$(dirname "$0")/.." || exit 1
for seed in 0 1; do for s in $(seq 0 15); do echo "$s $seed"; done; done | xargs -P 6 -L 1 sh -c '.venv/bin/python scripts/arm_screen.py --struct $0 --seed $1 --threads 1 | tail -1 | cut -c1-200'
.venv/bin/python scripts/arm_screen_analyze.py
