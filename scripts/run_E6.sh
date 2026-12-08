#!/bin/bash
# E6 (TYLKO symulacja). Każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E6/; trening z punktami
# kontrolnymi co 600 kroków. Uruchamiać przez launchd. DWIE (etap szybki) startuje po PLAN tego samego ziarna.
#   bash scripts/run_E6.sh lr     — próg (ref), strojenie lr: PLAN, PLAN_PKT, JEDEN, SZYBKA, potem DWIE na PLAN z wybranym lr
#   bash scripts/run_E6.sh pilot  — ziarna 100, 101: 4800 kroków z oceną po 2400 i 4800, próby po zmianie, analiza
#   bash scripts/run_E6.sh main   — ziarna 0–11, lr i kroki z logs/E6/wybor.json, potem analiza
cd "$(dirname "$0")/.." || exit 1
P=${P:-9}
PY=.venv/bin/python
FAM1="PLAN PLAN_PKT JEDEN SZYBKA"
pick() { $PY -c "import json; print(json.load(open('logs/E6/wybor.json'))['$1']['$2']['$3'])"; }
date -u +"start $1 %H:%M:%S"
for b in C1 C2; do echo "$b"; done | xargs -P 2 -L 1 sh -c "$PY scripts/E6.py ref --body \$0"
case $1 in
  lr)
    for b in C1 C2; do for L in $FAM1; do for lr in 3e-4 1e-3 3e-3 ${EXTRA_LR:-}; do for s in 90 91; do echo "$b $L $lr $s"; done; done; done; done |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E6.py train --body \$0 --learner \$1 --seed \$3 --lr \$2 --steps 600 --no_eval --tag lr\$2"
    $PY scripts/E6_wybor.py lr
    for b in C1 C2; do pl=$(pick $b PLAN lr); for lr in 3e-4 1e-3 3e-3 ${EXTRA_LR:-}; do for s in 90 91; do
      $PY -c "import sys; sys.exit(0 if __import__('pathlib').Path('logs/E6/lr${pl}_${b}_PLAN_s${s}.pt').exists() else 1)" ||
        $PY scripts/E6.py train --body $b --learner PLAN --seed $s --lr $pl --steps 600 --no_eval --tag lr$pl >&2  # wydruk nie może trafić do xargs
      echo "$b DWIE $lr $s $pl"; done; done; done |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E6.py train --body \$0 --learner \$1 --seed \$3 --lr \$2 --steps 600 --no_eval --tag lr\$2 --plan_tag lr\$4"
    $PY scripts/E6_wybor.py lr
    ;;
  pilot|main)
    if [ "$1" = pilot ]; then SEEDS="100 101"; else SEEDS=$(seq 0 11); fi
    steps() { if [ "$1" = pilot ]; then echo "--steps 4800 --evals 2400,4800"; else echo "--steps $(pick $2 $3 steps)"; fi; }
    { for s in $SEEDS; do for b in C1 C2; do
        for L in KLAS KLAS_PLAN; do echo "$b $L $s 0 --steps 0"; done
        for L in $FAM1; do echo "$b $L $s $(pick $b $L lr) $(steps $1 $b $L)"; done; done; done; } |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E6.py train --body \$0 --learner \$1 --seed \$2 --lr \$3 \$4 \$5 \$6 \$7"
    date -u +"etap 1 %H:%M:%S"
    { for s in $SEEDS; do for b in C1 C2; do echo "$b DWIE $s $(pick $b DWIE lr) $(steps $1 $b DWIE)"; done; done; } |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E6.py train --body \$0 --learner \$1 --seed \$2 --lr \$3 \$4 \$5 \$6 \$7"
    date -u +"trening %H:%M:%S"
    { for s in $SEEDS; do for b in C1 C2; do for L in KLAS DWIE $FAM1; do
        echo "$b $L $s $( [ $L = KLAS ] && echo 0 || pick $b $L lr)"; done; done; done; } |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E6.py adapt --body \$0 --learner \$1 --seed \$2 --lr \$3"
    date -u +"próby %H:%M:%S"
    $PY scripts/E6_analyze.py "$1"
    ;;
  *) echo "etap: lr | pilot | main"; exit 2 ;;
esac
date -u +"koniec $1 %H:%M:%S"
