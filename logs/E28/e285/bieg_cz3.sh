#!/bin/zsh
# E28.5 część 3 (dopisek 6): roboty 212–223, 80 par + 12 celów, ziarno 2851; 4 roboty naraz; limit 60 min; potem decyzje (tylko pola ucznia).
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; n=0; k=0
echo "$(date +%T) CZEKAM NA WOLNE GPU"
while (( n < 3 )); do
  sleep 10; k=$((k+1)); u=$(ioreg -r -d 1 -w 0 -c IOAccelerator | grep -o '"Device Utilization %"=[0-9]*' | head -1 | cut -d= -f2)
  if (( u < 40 )); then n=$((n+1)); else n=0; fi
  if (( k % 60 == 0 )); then echo "$(date +%T) GPU ${u}%"; fi
done
( sleep 3600; echo "$(date +%T) LIMIT"; pkill -f "e285_wybor.py sesja" ) &
p=$!
echo "$(date +%T) START"
seq 212 223 | xargs -P 4 -I{} caffeinate -i .venv/bin/python -W ignore experiments/E28/e285_wybor.py sesja {} 80 12 2851 logs/E28/e285/cz3
echo "$(date +%T) SESJE KONIEC"; c=$(pgrep -P $p); kill $p 2>/dev/null; kill $c 2>/dev/null
for s in {212..223}; do .venv/bin/python -W ignore experiments/E28/e285_wybor.py decyzje $s logs/E28/e285/cz3 logs/E28/w5c; done
echo "$(date +%T) KONIEC"
