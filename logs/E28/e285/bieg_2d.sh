#!/bin/zsh
# E28.5 część 2d (dopisek 8): czeka na koniec pakietu A (z geometrią i analizą), potem 224–235, 4 naraz, limit 40 min; potem analiza.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1
echo "$(date +%T) CZEKAM NA KONIEC PAKIETU A"
until grep -qE "^[0-9:]+ KONIEC$" logs/E28/e285/bieg_pakietA.log; do sleep 20; done
( sleep 2400; echo "$(date +%T) LIMIT"; pkill -f "e285_perspektywa.py robot 2" ) &
p=$!
echo "$(date +%T) START"
seq 224 235 | xargs -P 4 -I{} caffeinate -i .venv/bin/python -W ignore experiments/E28/e285_perspektywa.py robot {} logs/E28/e285/pakietA/modele_s{}.pkl logs/E28/e285/perspektywa
echo "$(date +%T) ROBOTY KONIEC"; c=$(pgrep -P $p); kill $p 2>/dev/null; kill $c 2>/dev/null
.venv/bin/python -W ignore experiments/E28/e285_analiza.py perspektywa
echo "$(date +%T) KONIEC"
