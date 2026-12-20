#!/bin/zsh
# W5c bieg główny: roboty 212–223 (dopisek 5), 4 roboty naraz, limit 2 h.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1
( sleep 7200; echo "$(date +%T) LIMIT"; pkill -f "w5c.py robot 2[12][0-9]-" ) &
echo "$(date +%T) START"
seq 212 223 | xargs -P 4 -I{} .venv/bin/python -W ignore experiments/E28/w5c.py robot {}-{}
echo "$(date +%T) KONIEC"; kill %1 2>/dev/null
