#!/bin/zsh
# robotnik.sh NAZWA [PLIK_ZADAŃ] — bierze kolejne zadania z pliku (domyślnie logs/E31/kolejka_*.txt) (linia: ROBOT KATALOG WARIANT ZIARNO DO OD); zadanie rusza, gdy jest model robota; blokada katalogiem; stop: plik logs/E31/STOP_NAZWA
setopt extendedglob; L=logs/E31; mkdir -p $L/blokady
while true; do
  zrobione=1
  for z in ${(f)"$(cat ${~${2:-$L/kolejka_*.txt}})"}; do
    a=(${=z}); [ -e $L/STOP_$1 ] && { echo "$(date +%H:%M:%S) $1 stop" >> $L/egzamin.log; exit 0 }
    [ -e $a[2]/s$a[1]_$a[3].json ] && continue
    [ -e $L/dzieci/modele_s$a[1].pkl ] || { zrobione=0; continue }
    mkdir $L/blokady/$(basename $a[2])_$a[1]_$a[3] 2>/dev/null || continue
    E31_ZIARNO=$a[4] caffeinate -i .venv/bin/python -W ignore experiments/E31/e31.py $a[1] $a[2] $a[3] $a[5] $a[6] 2>&1 | grep -v "WARN\|^$" >> $L/egzamin.log; zrobione=0; break
  done
  [ $zrobione = 1 ] && { echo "$(date +%H:%M:%S) $1 KONIEC kolejki" >> $L/egzamin.log; exit 0 }
  sleep 1
done
