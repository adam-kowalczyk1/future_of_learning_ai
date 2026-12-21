#!/bin/zsh
# E29 etap 1 (prerejestracja 194f8267): warunek I (idealny pomiar punktu) 212–235 × 8 wariantów × 9 okresów, potem warunek W (własne śledzenie)
# 224–235 × A, B, C, E × 3 okresy. 4 procesy naraz, limit 200 min, punkt kontrolny po każdym okresie życia.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; n=0
echo "$(date +%T) CZEKAM NA WOLNE GPU"
while (( n < 3 )); do sleep 10; u=$(ioreg -r -d 1 -w 0 -c IOAccelerator | grep -o '"Device Utilization %"=[0-9]*' | head -1 | cut -d= -f2); if (( u < 40 )); then n=$((n+1)); else n=0; fi; done
( sleep 12000; echo "$(date +%T) LIMIT 200 min"; pkill -f "e29.py zycie" ) &
p=$!
echo "$(date +%T) START I"
{ for v in D Eaug E Ebliz E0 C B A; do for s in {212..235}; do echo "$s $v logs/E29/etap1 9"; done; done } | xargs -P 4 -L 1 caffeinate -i .venv/bin/python -W ignore experiments/E29/e29.py zycie
echo "$(date +%T) KONIEC I"
.venv/bin/python -W ignore experiments/E29/e29_analiza.py > logs/E29/etap1/analiza_I.txt 2>&1
echo "$(date +%T) START W"
{ for s in {224..235}; do for v in A_w B_w C_w E_w; do echo "$s $v logs/E29/etap1 3"; done; done } | xargs -P 4 -L 1 caffeinate -i .venv/bin/python -W ignore experiments/E29/e29.py zycie
echo "$(date +%T) KONIEC W"; c=$(pgrep -P $p); kill $p 2>/dev/null; kill $c 2>/dev/null
.venv/bin/python -W ignore experiments/E29/e29_analiza.py > logs/E29/etap1/analiza.txt 2>&1; .venv/bin/python -W ignore experiments/E29/sprawdzenie_e29.py > logs/E29/etap1/sprawdzenie.txt 2>&1
echo "$(date +%T) KONIEC"
