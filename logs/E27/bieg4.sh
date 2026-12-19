#!/bin/zsh
# E27.5/6 + testy przyczynowe; twardy limit 2 h dołożony przez użytkownika 19.12 16:2x
cd /Users/admin/future_of_learning_ai/experiments/E27; export OMP_NUM_THREADS=1; P=../../.venv/bin/python
stop() { for m in $(pgrep -f "e27_5.py 0-11|przyczyny.py 0-11"); do pkill -P $m; kill $m; done; }
( sleep 7200; echo "$(date +%T) LIMIT_2H"; stop ) &
echo "$(date +%T) START"
$P -W ignore e27_5.py 0-11 1000,100 -P 5 && echo "$(date +%T) KONIEC_E27_5" && $P -W ignore przyczyny.py 0-11 -P 5 && echo "$(date +%T) KONIEC_PRZYCZYNY"
echo "$(date +%T) KONIEC_BIEGU4"; kill %1 2>/dev/null
