#!/bin/bash
# E2 (TYLKO symulacja). Etapy wznawialne: każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E2/.
#   bash scripts/run_E2.sh lr                 — strojenie lr: 6 uczniów × {3e-4, 1e-3, 3e-3} × ziarna 90, 91 × 600 kroków
#   bash scripts/run_E2.sh pilot              — ziarna 100, 101: trening, adaptacja, klasyka; C2
#   LEARNERS="NN PD_za PD_przed PARA_przed PARA_za JEDEN" bash scripts/run_E2.sh main — ziarna 0–11 (po prerejestracji)
# Równolegle P procesów po 1 wątku (M1 Max: 8 rdzeni wydajnych). lr uczniów z logs/E2/lr_choice.json.
cd "$(dirname "$0")/.." || exit 1
P=${P:-8}
PY=${PY:-.venv/bin/python}
LEARNERS=${LEARNERS:-"NN PD_za PD_przed PARA_przed PARA_za JEDEN MALY_przed"}
lr_of() { .venv/bin/python -c "import json; print(json.load(open('logs/E2/lr_choice.json'))['$1'])"; }
export PY
stage=$1
case $stage in
  lr)
    for L in $LEARNERS; do for lr in 3e-4 1e-3 3e-3 ${EXTRA_LR:-}; do for s in 90 91; do echo "$L $s $lr"; done; done; done |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E2.py train --learner $0 --seed $1 --lr $2 --steps 600 --no_grid --tag lr$2'
    ;;
  pilot)
    SEEDS="100 101"
    [ -f logs/E2/ref.json ] || $PY scripts/E2.py ref
    for L in $LEARNERS; do lr=$(lr_of $L); for s in $SEEDS; do echo "$L $s $lr"; done; done |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E2.py train --learner $0 --seed $1 --lr $2'
    { for L in $LEARNERS; do lr=$(lr_of $L); for s in $SEEDS; do for c in U4a U4b; do echo "adapt $L $s $lr $c"; done; done; done
      for s in $SEEDS; do echo "classic KLASYKA $s 0 -"; done; } |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E2.py $0 --learner $1 --seed $2 --lr $3 --change $4'
    [ -f logs/E2/so100.json ] || $PY scripts/E2_so100.py
    ;;
  main)  # rdzeń (prerejestracja Iteracji 91): 6 uczniów uczonych × 12 ziaren, klasyka strojona raz, C2 na 12 zestawach
    SEEDS=$(seq 0 11)
    { echo "classic_tune KLASYKA_za_predyktor 0 0"; echo "classic_tune KLASYKA_przed 0 0"
      for s in $SEEDS; do for L in $LEARNERS; do echo "train $L $s $(lr_of $L)"; done; done; } |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E2.py $0 --learner $1 --seed $2 --lr $3'
    { for s in $SEEDS; do for L in $LEARNERS; do ft=0; [ "$L" = PD_za ] && ft=1e-3
        for c in U4a U4b; do echo "adapt $L $s $(lr_of $L) $c --ft_lr $ft"; done; done; echo "classic KLASYKA $s 0 - --shared"; done; } |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E2.py $0 --learner $1 --seed $2 --lr $3 --change $4 $5 $6'
    [ -f logs/E2/so100_main.json ] || $PY scripts/E2_so100.py main
    $PY scripts/E2_analyze.py main
    ;;
  *) echo "etap: lr | pilot | main"; exit 2 ;;
esac
