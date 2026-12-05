#!/bin/bash
# E1 (TYLKO symulacja). Każdy bieg osobnym procesem, pomijany, gdy jest plik wyniku w logs/E1/. Uruchamiać przez launchd
# (procesy z aplikacji Claude są dławione, gdy jej okno jest schowane — patrz research-state.yaml, zasady_lokalne).
#   bash scripts/run_E1.sh pilot   — ziarna 100, 101
#   bash scripts/run_E1.sh main    — ziarna 0–11 (po prerejestracji), potem analiza
cd "$(dirname "$0")/.." || exit 1
P=${P:-8}
PY=${PY:-.venv/bin/python}
export PY
case $1 in
  pilot) SEEDS="100 101" ;;
  main) SEEDS=$(seq 0 11) ;;
  *) echo "etap: pilot | main"; exit 2 ;;
esac
for f in H U1 U2 U6; do [ -f logs/E1/ref_$f.json ] || $PY scripts/E1.py ref --fault $f; done
for s in $SEEDS; do for f in U1 U2 U6; do for L in ${LEARNERS:-L4 L0 L2 L3 L2pom L2init}; do echo "$L $f $s"; done; done; done |
  xargs -P "$P" -L 1 sh -c '$PY scripts/E1.py run --learner $0 --fault $1 --seed $2'
[ "$1" = main ] && $PY scripts/E1_analyze.py main
