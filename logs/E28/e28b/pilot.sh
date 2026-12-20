#!/bin/zsh
# E28-B pilotaż na robotach 198–199 (N = 300, 1000), dwa procesy; limit 90 min.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; P=.venv/bin/python
( sleep 5400; echo "$(date +%T) LIMIT"; pkill -f "e28b.py 19[89]-" ) &
echo "$(date +%T) START"
$P -W ignore experiments/E28/e28b.py 198-198 & $P -W ignore experiments/E28/e28b.py 199-199 & wait %2 %3
echo "$(date +%T) KONIEC"; kill %1 2>/dev/null
