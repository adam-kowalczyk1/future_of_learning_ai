#!/bin/zsh
# cały test E33: 24 życia (G0, G1), potem 6 żyć z pomiarem BootsTAPIR; 4 procesy
L=logs/E33; P=(.venv/bin/python -W ignore experiments/E33/e33.py)
{ for k in egzP egzP2; do for s in {236..247}; do echo "prawda $L/zycia/${k}_s$s.json logs/E31/$k/s${s}_C.json"; done; done; for s in {236..241}; do echo "tapir $L/tapir/s$s.json logs/E31/egzW/s${s}_C@tapir512.json"; done } |
  xargs -P 4 -L 1 zsh -c '[ -e $2 ] || E33_OKO=$1 caffeinate -i .venv/bin/python -W ignore experiments/E33/e33.py $2 $3 2>&1 | grep -v WARN >> logs/E33/bieg.log' x
echo "KONIEC $(date)" >> $L/bieg.log
