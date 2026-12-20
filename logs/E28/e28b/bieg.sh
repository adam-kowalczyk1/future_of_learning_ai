#!/bin/zsh
# E28-B bieg główny: roboty 200–211, N = 300 i 1000, bez W5 (dopisek 3); 3 roboty naraz; limit 2 h.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1
( sleep 7200; echo "$(date +%T) LIMIT"; pkill -f "e28b.py 2[01][0-9]-" ) &
echo "$(date +%T) START"
seq 200 211 | xargs -P 3 -I{} .venv/bin/python -W ignore experiments/E28/e28b.py {}-{} --bez-W5
echo "$(date +%T) KONIEC"; kill %1 2>/dev/null
