#!/bin/bash
# Iteracja 46: czas do gotowego regulatora (symulacja, CPU): polityka po 300 / 1000 / 3000 krokach + ścieżka identyfikacja + PD.
cd "$(dirname "$0")/.." || exit 1
for servo in 0 1; do
  .venv/bin/python scripts/arm_sysid.py --servo $servo --ks 5 --seed0 60 --seeds 3 --out logs/iter46_pd_servo$servo.json
  for n in 300 1000 3000; do
    .venv/bin/python scripts/arm_sysid.py --policy 1 --policy_steps $n --ks 5 --servo $servo --seed0 60 --seeds 3 --out logs/iter46_pol${n}_servo$servo.json
  done
done
