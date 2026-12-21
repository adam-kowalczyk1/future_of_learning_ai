#!/bin/zsh
# E29 diagnoza po fakcie (dopisek 1): po fazie W; A, C, E z karą ρ = 300 na 212–235; 4 procesy, limit 45 min.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1
until grep -qE "^[0-9:]+ KONIEC$" logs/E29/bieg_etap1.log; do sleep 10; done
( sleep 2700; echo "$(date +%T) LIMIT 45 min"; pkill -f "e29_diag.py 2" ) &
p=$!
echo "$(date +%T) START D"
{ for v in C E A; do for s in {212..235}; do echo "$s $v logs/E29/diag 9 300"; done; done } | xargs -P 4 -L 1 caffeinate -i .venv/bin/python -W ignore experiments/E29/e29_diag.py
echo "$(date +%T) KONIEC D"; c=$(pgrep -P $p); kill $p 2>/dev/null; kill $c 2>/dev/null
