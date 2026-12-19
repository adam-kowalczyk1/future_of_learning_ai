#!/bin/zsh
# E28 most: E27.1 na SO-101, roboty 100–111 (prerejestracja 7b7cdf95). -P 3, bo 2 procesy zajmuje weryfikacja H0 (limit 5).
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; P=.venv/bin/python
( sleep 7200; echo "$(date +%T) LIMIT_2H"; for m in $(pgrep -f "e27_1_so101.py bieg 100-111"); do pkill -P $m; kill $m; done ) &
echo "$(date +%T) START"
$P -W ignore experiments/E28/so101/e27_1_so101.py egzamin 100-111 && echo "$(date +%T) EGZAMINY"
$P -W ignore experiments/E28/so101/e27_1_so101.py bieg 100-111 300,3000 -P 3 --modele M0,M1,M2,M3 && echo "$(date +%T) KONIEC_M0-M3"
$P -W ignore experiments/E28/so101/e27_1_so101.py bieg 100-111 100,1000 -P 3 --modele M0,M1,M2,M3,M4,M5 && echo "$(date +%T) KONIEC_M4-M5"
echo "$(date +%T) KONIEC_MOSTU"; kill %1 2>/dev/null
