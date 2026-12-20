#!/bin/zsh
# W5c dokończenie po restarcie komputera (19:22): czeka na wolne GPU (< 40% przez 3 kolejne minuty, co minutę, najwyżej 12 h),
# potem roboty 216–223 (216–219 wznawiane z punktów kontrolnych), 4 naraz, limit 80 min czasu biegu (reszta budżetu 7 h).
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; n=0; k=0
echo "$(date +%T) CZEKAM NA WOLNE GPU"
while (( n < 3 )); do
  sleep 60; k=$((k+1)); u=$(ioreg -r -d 1 -w 0 -c IOAccelerator | grep -o '"Device Utilization %"=[0-9]*' | head -1 | cut -d= -f2)
  if (( u < 40 )); then n=$((n+1)); else n=0; fi
  if (( k % 30 == 0 || n > 0 )); then echo "$(date +%T) GPU ${u}% (${n}/3)"; fi
  if (( k >= 720 )); then echo "$(date +%T) GPU nadal zajęte po 12 h, bez startu"; exit 1; fi
done
( sleep 4800; echo "$(date +%T) LIMIT"; pkill -f "w5c.py robot 2[12][0-9]-" ) &
echo $! > logs/E28/w5c/straznik.pid
echo "$(date +%T) START"
seq 216 223 | xargs -P 4 -I{} caffeinate -i .venv/bin/python -W ignore experiments/E28/w5c.py robot {}-{}
echo "$(date +%T) KONIEC"; kill $(cat logs/E28/w5c/straznik.pid) 2>/dev/null
