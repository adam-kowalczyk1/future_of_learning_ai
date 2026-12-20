#!/bin/zsh
# Wznowienie wstrzymanego biegu W5c (18:01, GPU zajęte przez inne programy): gdy wykorzystanie GPU < 40% przez 3 kolejne minuty,
# SIGCONT dla robotów 216–219 i ich procesów symulatora, nowy limit 80 min czasu biegu (reszta budżetu 7 h). Czeka najwyżej 4 h.
cd /Users/admin/future_of_learning_ai; n=0; k=0
while (( n < 3 )); do
  sleep 60; k=$((k+1)); u=$(ioreg -r -d 1 -w 0 -c IOAccelerator | grep -o '"Device Utilization %"=[0-9]*' | head -1 | cut -d= -f2)
  if (( u < 40 )); then n=$((n+1)); else n=0; fi
  echo "$(date +%T) GPU ${u}% (${n}/3)"
  if (( k >= 240 )); then echo "$(date +%T) GPU nadal zajęte po 4 h, bez wznowienia"; exit 1; fi
done
kill -CONT 67323 67324 67325 67326 67340 67341 67342 67343 67344 67345 67346 67347
( sleep 4800; echo "$(date +%T) LIMIT" >> logs/E28/w5c/bieg2.log; pkill -f "w5c.py robot 2[12][0-9]-" ) &
echo $! > logs/E28/w5c/straznik.pid
echo "$(date +%T) WZNOWIONO, limit 80 min"
