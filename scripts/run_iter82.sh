#!/bin/bash
# Iteracja 82: sama sieć wobec „PD + sieć” przy trzech zestawach wzmocnień; 4 świeże seedy; 600 kroków; rozbicie na czynniki poza zakresem.
cd "$(dirname "$0")/.." || exit 1
{ for s in 10 11 12 13; do
    echo "1 $s r82nn 4.0 0.2"; echo "5 $s r82pdt 4.0 0.2"; echo "5 $s r82pds 1.0 0.1"; echo "5 $s r82pdh 7.0 0.4"
  done; } | xargs -P 6 -L 1 sh -c '.venv/bin/python scripts/arm_screen.py --struct $0 --seed $1 --tag $2 --kp $3 --kd $4 --factors 1 --checkpoints 600 --threads 1 | tail -1 | cut -c1-260'
.venv/bin/python scripts/arm_resid_analyze.py
