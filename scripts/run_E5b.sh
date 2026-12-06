#!/bin/bash
# E5b (TYLKO symulacja). Każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E5b/. Uruchamiać przez launchd.
#   bash scripts/run_E5b.sh pilot   — progi (klasyka w prawdziwym świecie po zmianie), model świata C2, ziarna 100, 101:
#                                    trening, próby po zmianie, zamiana partnera, analiza; lr tymczasowe 1e-3 (pomiar czasu i działania)
cd "$(dirname "$0")/.." || exit 1
P=${P:-9}
MS=${MS:-"10 100"}
BODIES=${BODIES:-"C1 C2"}
LEARNERS=${LEARNERS:-"OSOBNO RAZEM_pelne RAZEM_odciete WYKONAWCA_SAM JEDEN KLASYKA"}
LR=${LR:-1e-3}
case $1 in
  pilot) SEEDS="100 101" ;;
  *) echo "etap: pilot"; exit 2 ;;
esac
date -u +"start %H:%M:%S"
for b in $BODIES; do for M in $MS; do echo "ref $b $M 0"; done; done | xargs -P "$P" -L 1 sh -c '.venv/bin/python scripts/E5b.py $0 --body $1 --M $2 --seed $3'
for s in $SEEDS; do echo "wm C2 10 $s"; done | xargs -P "$P" -L 1 sh -c '.venv/bin/python scripts/E5b.py $0 --body $1 --M $2 --seed $3'
date -u +"progi i model świata %H:%M:%S"
for s in $SEEDS; do for b in $BODIES; do for M in $MS; do for L in $LEARNERS; do echo "train $b $L $M $s"; done; done; done; done |
  xargs -P "$P" -L 1 sh -c ".venv/bin/python scripts/E5b.py \$0 --body \$1 --learner \$2 --M \$3 --seed \$4 --lr $LR"
date -u +"trening %H:%M:%S"
for s in $SEEDS; do for b in $BODIES; do for M in $MS; do for L in $LEARNERS; do echo "adapt $b $L $M $s"; done; done; done; done |
  xargs -P "$P" -L 1 sh -c ".venv/bin/python scripts/E5b.py \$0 --body \$1 --learner \$2 --M \$3 --seed \$4 --lr $LR"
for s in $SEEDS; do for b in $BODIES; do for M in $MS; do for L in OSOBNO RAZEM_pelne RAZEM_odciete; do echo "swap $b $L $M $s"; done; done; done; done |
  xargs -P "$P" -L 1 sh -c '.venv/bin/python scripts/E5b.py $0 --body $1 --learner $2 --M $3 --seed $4'
date -u +"próby i zamiana %H:%M:%S"
.venv/bin/python scripts/E5b_analyze.py pilot
