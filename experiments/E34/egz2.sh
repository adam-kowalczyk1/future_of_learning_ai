#!/bin/zsh
# egz2.sh NAZWA ZIARNO — czeka na koniec nauki i robi sprawdzian z E34_KRYTERIA_2.md (tylko D415), raz, na końcowej wadze
export D415=1; k=logs/E34/$1; until grep -q KONIEC $k/log.csv; do pgrep -f "python experiments/E34/uczen.py $1 " >/dev/null || { echo "nauka przerwana bez KONIEC"; exit 1; }; sleep 5; done; sleep 5
cp $k/siec.pt $k/siec_egzamin.pt
for w in S2 SLEPY S3 WOLNO; do .venv/bin/python experiments/E34/egzamin.py $k/siec_egzamin.pt $w 1000 $2; done
echo KONIEC_EGZAMINU
