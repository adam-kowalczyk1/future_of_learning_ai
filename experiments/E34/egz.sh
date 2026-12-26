#!/bin/zsh
# egz.sh NAZWA — czeka na koniec nauki i robi cały sprawdzian z E34_KRYTERIA.md, raz, na końcowej wadze
k=logs/E34/$1; until grep -q KONIEC $k/log.csv; do pgrep -f "python experiments/E34/uczen.py $1 " >/dev/null || { echo "nauka przerwana bez KONIEC"; exit 1; }; sleep 5; done; sleep 5
cp $k/siec.pt $k/siec_egzamin.pt
for w in S2 SLEPY S1 S3 S4 WOLNO; do .venv/bin/python experiments/E34/egzamin.py $k/siec_egzamin.pt $w 1000 5000; done
echo KONIEC_EGZAMINU
