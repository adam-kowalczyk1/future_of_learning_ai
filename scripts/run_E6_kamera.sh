#!/bin/bash
# Dokładka E6 pod kamerę (TYLKO symulacja): ocena sieci z biegu głównego na siatkach z scripts/E6_kamera.py, bez uczenia.
# Każda ocena osobnym procesem, pomijana, gdy jest plik wyniku. Uruchamiać przez launchd.
cd "$(dirname "$0")/.." || exit 1
date -u +"start kamera %H:%M:%S"
for s in $(seq 0 11); do for b in C1 C2; do for L in KLAS DWIE SZYBKA PLAN JEDEN PLAN_PKT KLAS_PLAN; do
  for fl in "2 2" "2 4" "2 6" "2 8" "3 2" "3 6" "3 10" "3 13"; do echo "$b $L $s $fl"; done; done; done; done |
  xargs -P "${P:-9}" -L 1 sh -c '.venv/bin/python scripts/E6_kamera.py --body $0 --learner $1 --seed $2 --fr $3 --lat $4'
date -u +"koniec kamera %H:%M:%S"
