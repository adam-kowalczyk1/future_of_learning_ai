#!/bin/bash
# E6b (TYLKO symulacja). Każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E6b/; punkty kontrolne co 600 kroków.
# Uruchamiać przez launchd. Planista: zamrożony PLAN z E6 tego samego ziarna.
#   bash scripts/run_E6b.sh lr     — strojenie lr (ziarna 90, 91; 600 kroków), wybór
#   bash scripts/run_E6b.sh pilot  — ziarna 100, 101: 4800 kroków z oceną po 2400 i 4800, wybór długości, próby po zmianie, analiza
#   bash scripts/run_E6b.sh main   — ziarna 0–11, lr i kroki z logs/E6b/wybor.json, próby po zmianie (ADAPT=0 wyłącza), analiza
# VARS="DWIE_LOS DWIE_ZN" ogranicza warianty (rdzeń); BODIES=C1 ogranicza ciała (bieg częściowy); ANALIZA=0 pomija analizę na końcu.
cd "$(dirname "$0")/.." || exit 1
P=${P:-9}
PY=.venv/bin/python
VARS=${VARS:-"DWIE_LOS DWIE_ZN DWIE_60"}
BODIES=${BODIES:-"C1 C2"}
pick() { $PY -c "import json; print(json.load(open('logs/$1/wybor.json'))['$2']['$3']['$4'])"; }
date -u +"start $1 %H:%M:%S"
case $1 in
  lr)
    for b in C1 C2; do for V in $VARS; do for lr in 1e-3 3e-3 1e-2 ${EXTRA_LR:-}; do for s in 90 91; do echo "$b $V $lr $s"; done; done; done; done |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E6b.py train --body \$0 --variant \$1 --seed \$3 --lr \$2 --steps 600 --no_eval --tag lr\$2 --plan logs/E6/lr0.003_\$0_PLAN_s\$3.pt"
    $PY scripts/E6b.py wybor lr
    ;;
  pilot|main)
    if [ "$1" = pilot ]; then SEEDS="100 101"; else SEEDS=$(seq 0 11); fi
    for s in $SEEDS; do for b in $BODIES; do for V in $VARS; do
      if [ "$1" = pilot ]; then st="--steps 4800 --evals 2400,4800"; else st="--steps $(pick E6b $b $V steps)"; fi
      echo "$b $V $s $(pick E6b $b $V lr) $st"; done; done; done |
      xargs -P "$P" -L 1 sh -c "$PY scripts/E6b.py train --body \$0 --variant \$1 --seed \$2 --lr \$3 \$4 \$5 \$6 \$7"
    date -u +"trening %H:%M:%S"
    if [ "$1" = pilot ]; then
      $PY scripts/E6b.py wybor kroki
      for s in $SEEDS; do for b in C1 C2; do for L in KLAS DWIE SZYBKA PLAN JEDEN; do for lat in 2 4 6 8; do echo "$b $L $s $lat"; done; done; done; done |
        xargs -P "$P" -L 1 sh -c "$PY scripts/E6_kamera.py --body \$0 --learner \$1 --seed \$2 --fr 2 --lat \$3"  # punkty odniesienia dla ziaren pilota
    fi
    if [ "${ADAPT:-1}" = 1 ]; then
      for s in $SEEDS; do for b in $BODIES; do
        echo "$b DWIE_20 $s $(pick E6 $b DWIE lr)"
        for V in $VARS; do [ "$V" = DWIE_60 ] || echo "$b $V $s $(pick E6b $b $V lr)"; done; done; done |
        xargs -P "$P" -L 1 sh -c "$PY scripts/E6b.py adapt --body \$0 --variant \$1 --seed \$2 --lr \$3"
      date -u +"próby %H:%M:%S"
    fi
    [ "${ANALIZA:-1}" = 1 ] && $PY scripts/E6b_analyze.py "$1"
    ;;
esac
date -u +"koniec $1 %H:%M:%S"
