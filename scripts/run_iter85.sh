#!/bin/bash
# Iteracja 85: krzywa wymiany wzdłuż długości treningu (sama sieć, 2400 kroków, punkty 150/300/600/1200/2400) i wagi kary za zmianę momentu (600 kroków).
cd "$(dirname "$0")/.." || exit 1
{ for s in $(seq 60 65); do echo "$s r85long 2400 150,300,600,1200,2400 0.01"; done
  for s in $(seq 60 65); do echo "$s r85lo 600 600 0.001"; echo "$s r85hi 600 600 0.1"; done; } | xargs -P 6 -L 1 sh -c '.venv/bin/python scripts/arm_screen.py --struct 1 --seed $0 --tag $1 --steps $2 --checkpoints $3 --rate_pen $4 --factors 1 --grid 1 --threads 1 | tail -1 | cut -c1-100'
.venv/bin/python scripts/arm_tradeoff_analyze.py
