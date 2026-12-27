#!/bin/zsh
# Podgląd sieci łapiącej rysik na prawdziwym SO-101, SILNIKI WYŁĄCZONE. Uruchamia człowiek w Terminalu macOS.
cd ${0:A:h:h:h} || exit 1; PORT=/dev/cu.usbmodem5B910299921
# "kamera": bez płytki i zasilacza; kąty są wtedy umowne (poza gotowości), więc liczy się tylko to, czy sieć widzi rysik
[[ $1 = kamera ]] && { shift; exec caffeinate -i .venv/bin/python -W ignore experiments/E34/na_ramie.py "$@" }
[[ -e $PORT ]] || { echo "Nie widzę płytki serw. Podłącz jej kabel USB i spróbuj jeszcze raz."; exit 1 }
exec caffeinate -i .venv/bin/python -W ignore experiments/E34/na_ramie.py --port $PORT "$@"
