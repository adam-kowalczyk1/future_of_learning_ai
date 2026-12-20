#!/bin/zsh
# W5c dokończenie: roboty 216–223 (dopisek 5b, 5c), 4 naraz, punkty kontrolne co 15 min, limit 110 min (reszta budżetu 7 h).
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1
( sleep 6600; echo "$(date +%T) LIMIT"; pkill -f "w5c.py robot 2[12][0-9]-" ) &
echo $! > logs/E28/w5c/straznik.pid
echo "$(date +%T) START"
seq 216 223 | xargs -P 4 -I{} .venv/bin/python -W ignore experiments/E28/w5c.py robot {}-{}
echo "$(date +%T) KONIEC"; kill $(cat logs/E28/w5c/straznik.pid) 2>/dev/null
