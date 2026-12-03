#!/bin/bash
# Iteracja 84: A = sama sieć, B = PD (4,0; 0,2) + sieć od początku, C = PD włączane między 40% a 60% kroków; 12 świeżych seedów (40–51); 6 procesów naraz.
cd "$(dirname "$0")/.." || exit 1
{ for s in $(seq 40 51); do echo "1 $s r84nn x"; echo "5 $s r84pd x"; echo "5 $s r84pdr 0.4,0.6"; done; } | xargs -P 6 -L 1 sh -c 'R=""; [ "$3" != "x" ] && R="--pd_ramp $3"; .venv/bin/python scripts/arm_screen.py --struct $0 --seed $1 --tag $2 --kp 4.0 --kd 0.2 --factors 1 --grid 1 --checkpoints 600 --threads 1 $R | tail -1 | cut -c1-110'
.venv/bin/python scripts/arm_order_analyze.py
