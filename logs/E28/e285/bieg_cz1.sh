#!/bin/zsh
# E28.5: modele (część 1 eksploracyjna + modele do części 3–5) na zapisanych danych; tylko CPU, 4 procesy, limit 60 min.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1
echo "$(date +%T) START"
( sleep 3600; echo "$(date +%T) LIMIT"; pkill -f "e285.py modele" ) &
p=$!
{ echo "198 logs/E28/w5c/pilot logs/E28/e28b/pilot"; echo "199 logs/E28/w5c/pilot logs/E28/e28b/pilot"; for s in {212..223}; do echo "$s logs/E28/w5c logs/E28/w5c"; done } | \
  xargs -P 4 -L 1 .venv/bin/python -W ignore experiments/E28/e285.py modele
echo "$(date +%T) KONIEC"; c=$(pgrep -P $p); kill $p 2>/dev/null; kill $c 2>/dev/null
