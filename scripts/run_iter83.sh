#!/bin/bash
# Iteracja 83: sama sieć wobec PD dostrojone (4,0; 0,2) + sieć; 12 świeżych seedów (20–31) na ramię; 600 kroków; 6 procesów naraz.
cd "$(dirname "$0")/.." || exit 1
{ for s in $(seq 20 31); do echo "1 $s r83nn"; echo "5 $s r83pd"; done; } | xargs -P 6 -L 1 sh -c '.venv/bin/python scripts/arm_screen.py --struct $0 --seed $1 --tag $2 --kp 4.0 --kd 0.2 --factors 1 --checkpoints 600 --threads 1 | tail -1 | cut -c1-120'
.venv/bin/python scripts/arm_resid_power.py
