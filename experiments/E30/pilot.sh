#!/bin/zsh
# pilot.sh: lista zadań "KATALOG HP WARIANT" ze stdin × roboty 198–199 × 3 zestawy celów; 4 procesy naraz
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1
while read k hp w; do for z in 40 50 60; do for s in 198 199; do mkdir -p logs/E30/$k/z$z; print -r -- "$k|$hp|$w|$z|$s"; done; done; done | xargs -P 4 -I{} zsh -c 'IFS="|" read k hp w z s <<< $1; E30_HP=$hp E30_ZIARNO=$z .venv/bin/python -W ignore experiments/E30/e30.py $s $w logs/E30/$k/z$z 2 >> logs/E30/$k/z$z/s${s}_$w.log 2>&1' _ {}
echo KONIEC >> logs/E30/pilot_koniec.log
