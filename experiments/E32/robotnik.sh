#!/bin/zsh
# robotnik.sh NAZWA PLIK_ZADAŃ — kolejne zadania z pliku (linia: ROBOT KATALOG WARIANT ZIARNO  albo  ROBOT dzieci); egzamin rusza, gdy jest model robota; blokada katalogiem; stop: plik logs/E32/STOP albo logs/E32/STOP_NAZWA
L=logs/E32; mkdir -p $L/blokady
while true; do
  zrobione=1
  for z in ${(f)"$(cat $2)"}; do
    a=(${=z}); [ -e $L/STOP -o -e $L/STOP_$1 ] && { echo "$(date +%H:%M:%S) $1 stop" >> $L/egzamin.log; exit 0 }
    if [ $a[2] = dzieci ]; then
      [ -e logs/E31/dzieci/modele_s$a[1].pkl ] && continue; mkdir $L/blokady/dzieci_$a[1] 2>/dev/null || continue
      caffeinate -i .venv/bin/python -W ignore experiments/E31/dziecinstwo.py $a[1] 2>&1 | grep -v "WARN\|^$" >> $L/egzamin.log; zrobione=0; break
    fi
    [ -e $a[2]/s$a[1]_$a[3].json ] && continue
    [ -e logs/E31/dzieci/modele_s$a[1].pkl ] || { zrobione=0; continue }
    mkdir $L/blokady/$(basename $a[2])_$a[1]_$a[3] 2>/dev/null || continue
    E31_ZIARNO=$a[4] caffeinate -i .venv/bin/python -W ignore experiments/E32/e32.py $a[1] $a[2] $a[3] 2>&1 | grep -v "WARN\|^$" >> $L/egzamin.log; zrobione=0; break
  done
  [ $zrobione = 1 ] && { echo "$(date +%H:%M:%S) $1 KONIEC kolejki" >> $L/egzamin.log; exit 0 }
  sleep 1
done
