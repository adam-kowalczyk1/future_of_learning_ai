#!/bin/bash
# Iteracja 87: człon PD włączany między 40% a 60% z 2400 kroków (seedy 60–71); odniesienia A i B z Iteracji 85–86.
cd "$(dirname "$0")/.." || exit 1
for s in $(seq 60 71); do echo "$s"; done | xargs -P 6 -L 1 sh -c '.venv/bin/python scripts/arm_screen.py --struct 5 --seed $0 --tag r87pdr --kp 4.0 --kd 0.2 --pd_ramp 0.4,0.6 --steps 2400 --checkpoints 2400 --factors 1 --grid 1 --threads 1 | tail -1 | cut -c1-100'
.venv/bin/python scripts/arm_late_analyze.py
