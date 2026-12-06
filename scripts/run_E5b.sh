#!/bin/bash
# E5b (TYLKO symulacja). Każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E5b/; trening z punktami
# kontrolnymi co 600 kroków (wznowienie po przerwie). Uruchamiać przez launchd.
#   bash scripts/run_E5b.sh lr     — strojenie lr: {3e-4, 1e-3, 3e-3} × ziarna 90, 91 × 600 kroków, M = 10, oba ciała
#   bash scripts/run_E5b.sh pilot  — ziarna 100, 101, M = 10, lr z logs/E5b/wybor.json, 4800 kroków z oceną po 2400 i 4800
#                                    (strojenie długości uczenia), próby po zmianie, zamiana partnera, analiza pilota
#   bash scripts/run_E5b.sh main   — rdzeń: ziarna 0–11, oba ciała, M = 10 i 100, lr i kroki z wybor.json, potem analiza
cd "$(dirname "$0")/.." || exit 1
P=${P:-9}
PY=.venv/bin/python
LEARNERS="OSOBNO RAZEM_pelne RAZEM_odciete WYKONAWCA_SAM JEDEN"
pick() { $PY -c "import json; print(json.load(open('logs/E5b/wybor.json'))['$1']['$2']['$3'])"; }
date -u +"start $1 %H:%M:%S"
case $1 in
  lr)
    for b in C1 C2; do for s in 90 91; do echo "wm C2 10 $s"; done; done | sort -u | xargs -P "$P" -L 1 sh -c "$PY scripts/E5b.py \$0 --body \$1 --M \$2 --seed \$3"
    for b in C1 C2; do for L in $LEARNERS; do for lr in 3e-4 1e-3 3e-3 ${EXTRA_LR:-}; do for s in 90 91; do echo "$b $L $lr $s"; done; done; done; done |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E5b.py train --body \$0 --learner \$1 --M 10 --seed \$3 --lr \$2 --steps 600 --no_eval --tag lr\$2"
    ;;
  pilot|main)
    if [ "$1" = pilot ]; then SEEDS="100 101"; STEPS_ARG="--steps 4800 --evals 2400,4800"; MS="10"; else SEEDS=$(seq 0 11); STEPS_ARG=""; MS="10 100"; fi
    for b in C1 C2; do for M in 10 100; do echo "ref $b $M 0"; done; done | xargs -P "$P" -L 1 sh -c "$PY scripts/E5b.py \$0 --body \$1 --M \$2 --seed \$3"
    for s in $SEEDS; do echo "wm C2 10 $s"; done | xargs -P "$P" -L 1 sh -c "$PY scripts/E5b.py \$0 --body \$1 --M \$2 --seed \$3"
    { for s in $SEEDS; do for b in C1 C2; do for M in $MS; do
        echo "$b KLASYKA $M $s 0 --steps 0"
        for L in $LEARNERS; do
          if [ "$1" = pilot ]; then echo "$b $L $M $s $(pick $b $L lr) $STEPS_ARG"; else echo "$b $L $M $s $(pick $b $L lr) --steps $(pick $b $L steps)"; fi
        done; done; done; done; } |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E5b.py train --body \$0 --learner \$1 --M \$2 --seed \$3 --lr \$4 \$5 \$6 \$7 \$8"
    date -u +"trening %H:%M:%S"
    { for s in $SEEDS; do for b in C1 C2; do for M in $MS; do
        echo "$b KLASYKA $M $s 0"
        for L in $LEARNERS; do echo "$b $L $M $s $(pick $b $L lr)"; done; done; done; done; } |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E5b.py adapt --body \$0 --learner \$1 --M \$2 --seed \$3 --lr \$4"
    for s in $SEEDS; do for b in C1 C2; do for M in $MS; do for L in OSOBNO RAZEM_pelne RAZEM_odciete; do echo "$b $L $M $s"; done; done; done; done |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E5b.py swap --body \$0 --learner \$1 --M \$2 --seed \$3"
    date -u +"próby i zamiana %H:%M:%S"
    $PY scripts/E5b_analyze.py "$1"
    ;;
  *) echo "etap: lr | pilot | main"; exit 2 ;;
esac
date -u +"koniec $1 %H:%M:%S"
