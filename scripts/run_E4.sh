#!/bin/bash
# E4 (TYLKO symulacja). Każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E4/. Uruchamiać przez launchd.
#   bash scripts/run_E4.sh prep    — wyrocznie (zdrowe + 5 usterek), strojenie lr 7 wariantów (ziarna 90, 91, 600 kroków)
#   bash scripts/run_E4.sh pilot   — ziarna 100, 101: trening + miary wewnętrzne + koszt po usterkach
#   bash scripts/run_E4.sh main    — ziarna 0–11 (po prerejestracji), potem analiza
cd "$(dirname "$0")/.." || exit 1
P=${P:-8}
PY=${PY:-.venv/bin/python}
export PY
LEARNERS=${LEARNERS:-"H_stale H_wzm H_opozn H_szeroko BEZ_wzm POM_wzm OBCA_wzm"}
lr_of() { .venv/bin/python -c "import json; print(json.load(open('logs/E4/lr_choice.json'))['$1'])"; }
case $1 in
  prep)
    { echo "ref H_stale 0 3e-3"
      for L in $LEARNERS; do for lr in 1e-3 3e-3 1e-2 ${EXTRA_LR:-}; do for s in 90 91; do echo "train $L $s $lr --steps 600 --no_eval --tag lr$lr"; done; done; done; } |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E4.py $0 --learner $1 --seed $2 --lr $3 $4 $5 $6 $7 $8'
    ;;
  pilot|main)
    if [ "$1" = pilot ]; then SEEDS="100 101"; else SEEDS=$(seq 0 11); fi
    for s in $SEEDS; do for L in $LEARNERS; do echo "$L $s $(lr_of $L)"; done; done |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E4.py train --learner $0 --seed $1 --lr $2'
    if [ "$1" = main ]; then $PY scripts/E4_analyze.py main; fi
    ;;
  extra)  # dodatkowy wykonawca biegu głównego: ziarna od końca (pomija gotowe pliki), bez analizy
    for s in $(seq 11 -1 0); do for L in $LEARNERS; do echo "$L $s $(lr_of $L)"; done; done |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E4.py train --learner $0 --seed $1 --lr $2'
    ;;
  *) echo "etap: prep | pilot | main | extra"; exit 2 ;;
esac
