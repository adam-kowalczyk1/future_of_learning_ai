#!/bin/bash
# E5 (TYLKO symulacja). Każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E5/. Uruchamiać przez launchd.
#   bash scripts/run_E5.sh prep    — strojenie lr 4 uczniów (ziarna 90, 91, 600 kroków)
#   bash scripts/run_E5.sh pilot   — ziarna 100, 101: trening (2400) + siatka + adaptacja U4a
#   bash scripts/run_E5.sh main    — ziarna 0–11 (po prerejestracji), potem analiza
cd "$(dirname "$0")/.." || exit 1
P=${P:-8}
PY=${PY:-.venv/bin/python}
export PY
LEARNERS=${LEARNERS:-"PARA_przed_M10 FLAGA_przed_M10 PARA_za_M10 JEDEN_M10"}
lr_of() { .venv/bin/python -c "import json; print(json.load(open('logs/E5/lr_choice.json'))['$1'])"; }
case $1 in
  prep)
    for L in $LEARNERS; do for lr in 3e-4 1e-3 3e-3 ${EXTRA_LR:-}; do for s in 90 91; do echo "$L $s $lr"; done; done; done |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E5.py train --learner $0 --seed $1 --lr $2 --steps 600 --no_grid --tag lr$2'
    ;;
  pilot|main)
    if [ "$1" = pilot ]; then SEEDS="100 101"; else SEEDS=$(seq 0 11); fi
    for s in $SEEDS; do for L in $LEARNERS; do echo "$L $s $(lr_of $L)"; done; done |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E5.py train --learner $0 --seed $1 --lr $2'
    for s in $SEEDS; do for L in $LEARNERS; do echo "$L $s $(lr_of $L)"; done; done |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E5.py adapt --learner $0 --seed $1 --lr $2 --change U4a'
    if [ "$1" = main ]; then $PY scripts/E5_analyze.py main; fi
    ;;
  *) echo "etap: prep | pilot | main"; exit 2 ;;
esac
