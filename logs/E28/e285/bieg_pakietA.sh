#!/bin/zsh
# E28.5 pakiet A (dopisek 7): czeka na koniec sesji części 3, potem roboty 224–235, 4 naraz, limit 120 min; potem geometria 224–235 i analiza.
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1
echo "$(date +%T) CZEKAM NA KONIEC SESJI CZĘŚCI 3"
until grep -q "SESJE KONIEC" logs/E28/e285/bieg_cz3.log; do sleep 20; done
( sleep 7200; echo "$(date +%T) LIMIT"; pkill -f "e285_pakiet.py robot" ) &
p=$!
echo "$(date +%T) START"
seq 224 235 | xargs -P 4 -I{} caffeinate -i .venv/bin/python -W ignore experiments/E28/e285_pakiet.py robot {}
echo "$(date +%T) ROBOTY KONIEC"; c=$(pgrep -P $p); kill $p 2>/dev/null; kill $c 2>/dev/null
seq 224 235 | xargs -P 4 -I{} .venv/bin/python -W ignore experiments/E28/e285_geometria.py {} logs/E28/e285/pakietA/modele_s{}.pkl logs/E28/e285/pakietA/dane_s{}.npz
.venv/bin/python -W ignore experiments/E28/e285_analiza.py pakietA
echo "$(date +%T) KONIEC"
