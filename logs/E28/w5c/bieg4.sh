#!/bin/zsh
# W5c dokończenie robotów 220–223 z punktów kontrolnych (ck_s220–223, 133–136/200), ten sam kod (b8c3226e).
# Budżet dodatkowy 1,5 h (zgoda użytkownika 21.12 rano): czeka na GPU < 40% przez 3 kolejne minuty (najwyżej 12 h),
# potem 4 roboty naraz, limit 90 min czasu biegu.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; n=0; k=0
echo "$(date +%T) CZEKAM NA WOLNE GPU"
while (( n < 3 )); do
  sleep 60; k=$((k+1)); u=$(ioreg -r -d 1 -w 0 -c IOAccelerator | grep -o '"Device Utilization %"=[0-9]*' | head -1 | cut -d= -f2)
  if (( u < 40 )); then n=$((n+1)); else n=0; fi
  if (( k % 30 == 0 || n > 0 )); then echo "$(date +%T) GPU ${u}% (${n}/3)"; fi
  if (( k >= 720 )); then echo "$(date +%T) GPU nadal zajęte po 12 h, bez startu"; exit 1; fi
done
( sleep 5400; echo "$(date +%T) LIMIT 90 min"; pkill -f "w5c.py robot 22[0-3]-" ) &
p=$!; echo $p > logs/E28/w5c/straznik4.pid
echo "$(date +%T) START"
seq 220 223 | xargs -P 4 -I{} caffeinate -i .venv/bin/python -W ignore experiments/E28/w5c.py robot {}-{}
echo "$(date +%T) KONIEC"; c=$(pgrep -P $p); kill $p 2>/dev/null; kill $c 2>/dev/null
