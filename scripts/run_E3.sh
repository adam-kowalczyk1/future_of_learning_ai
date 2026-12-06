#!/bin/bash
# E3 (TYLKO symulacja). Każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E3/. Uruchamiać przez launchd.
#   bash scripts/run_E3.sh prep    — wyrocznie (5 warunków), strojenie klasyki, strojenie lr 6 zapisów (ziarna 90, 91, 600 kroków)
#   bash scripts/run_E3.sh pilot   — ziarna 100, 101: trening + adaptacja we wszystkich warunkach
#   bash scripts/run_E3.sh main    — ziarna 0–11 (po prerejestracji), potem analiza
cd "$(dirname "$0")/.." || exit 1
P=${P:-8}
PY=${PY:-.venv/bin/python}
export PY
LEARNERS=${LEARNERS:-"R_abs R_rel R_skrot R_pop R_pop_pom R_dwu"}
lr_of() { .venv/bin/python -c "import json; print(json.load(open('logs/E3/lr_choice.json'))['$1'])"; }
case $1 in
  prep)
    { for c in A0 G1 G2 D1 C; do echo "ref R_rel 0 3e-3 $c"; done; echo "klasyka R_rel 0 0 A0"
      for L in $LEARNERS; do for lr in 1e-3 3e-3 1e-2 ${EXTRA_LR:-}; do for s in 90 91; do echo "train $L $s $lr A0 --steps 600 --no_eval --tag lr$lr"; done; done; done; } |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E3.py $0 --learner $1 --seed $2 --lr $3 --cond $4 $5 $6 $7 $8 $9'
    ;;
  pilot|main)
    if [ "$1" = pilot ]; then SEEDS="100 101"; else SEEDS=$(seq 0 11); fi
    for s in $SEEDS; do for L in $LEARNERS; do echo "$L $s $(lr_of $L)"; done; done |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E3.py train --learner $0 --seed $1 --lr $2'
    { for s in $SEEDS; do for c in A0 G1 G2 D1 C; do for L in $LEARNERS; do echo "$L $s $(lr_of $L) $c"; done; echo "KLASYKA $s 0 $c"; done; done; } |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E3.py adapt --learner $0 --seed $1 --lr ${ADAPT_LR:-1e-3} --cond $3'
    if [ "$1" = main ]; then $PY scripts/E3_analyze.py main; fi
    ;;
  adapt_extra)  # dodatkowy wykonawca prób biegu głównego: ziarna od końca (pomija gotowe pliki), bez analizy
    { for s in $(seq 11 -1 0); do for c in C D1 G2 G1 A0; do for L in $LEARNERS; do echo "$L $s $(lr_of $L) $c"; done; echo "KLASYKA $s 0 $c"; done; done; } |
      xargs -P "$P" -L 1 sh -c '$PY scripts/E3.py adapt --learner $0 --seed $1 --lr ${ADAPT_LR:-1e-3} --cond $3'
    ;;
  *) echo "etap: prep | pilot | main | adapt_extra"; exit 2 ;;
esac
