#!/bin/bash
# Iteracja 86: czy strata odporności rusztowania PD utrzymuje się przy 2400 krokach? Sama sieć (seedy 66–71; 60–65 są z Iteracji 85) i PD + sieć (60–71).
cd "$(dirname "$0")/.." || exit 1
{ for s in $(seq 60 71); do echo "5 $s r86pd"; done; for s in $(seq 66 71); do echo "1 $s r86nn"; done; } | xargs -P 6 -L 1 sh -c '.venv/bin/python scripts/arm_screen.py --struct $0 --seed $1 --tag $2 --kp 4.0 --kd 0.2 --steps 2400 --checkpoints 150,300,600,1200,2400 --factors 1 --grid 1 --threads 1 | tail -1 | cut -c1-100'
.venv/bin/python scripts/arm_long_analyze.py
