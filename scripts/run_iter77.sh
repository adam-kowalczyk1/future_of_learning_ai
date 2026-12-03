#!/bin/bash
# Iteracja 77: dyskryminator podmienionych słów z generatorem zliczeniowym na klasach; 104 s i 600 s łącznie; biegi pod zegarem.
cd "$(dirname "$0")/.." || exit 1
quiet() { for i in $(seq 45); do l=$(sysctl -n vm.loadavg | awk '{print $2}'); if awk "BEGIN{exit !($l < 3.5)}"; then break; fi; /bin/sleep 20; done; echo "obciążenie przed biegiem $1: $(sysctl -n vm.loadavg)"; }
run() { n=$1; shift; quiet "$n"; .venv/bin/python scripts/rtd.py --name "$n" "$@" | tail -1 | cut -c1-260; }
run r77_p15_lr0.016_s0 --seed 0 --p 0.15 --lr 0.016
run r77_p30_lr0.016_s0 --seed 0 --p 0.30 --lr 0.016
run r77_p15_lr0.032_s0 --seed 0 --p 0.15 --lr 0.032
run r77_uni_s0 --seed 0 --p 0.15 --lr 0.016 --gen unigram
BEST=$(.venv/bin/python -c "
import json
r = {n: json.load(open(f'logs/r77_{n}_s0.json'))['blimp']['macro_dev'] for n in ('p15_lr0.016', 'p30_lr0.016', 'p15_lr0.032')}
print(max(r, key=r.get))")
echo "wybrana konfiguracja: $BEST"
P=0.${BEST:1:2}; LR=${BEST#*_lr}
for s in 1 2; do run r77_${BEST}_s$s --seed $s --p $P --lr $LR; done
run r77_uni_s1 --seed 1 --p 0.15 --lr 0.016 --gen unigram
for s in 0 1; do run r77_${BEST}_600_s$s --seed $s --p $P --lr $LR --total_s 600; done
