#!/bin/bash
# E10: etapy biegu (tylko symulacja). Użycie: scripts/run_E10.sh pilot|main
# Runda 0 = uczeń wskazany przez analizę E9 (logs/E9/analysis_<etap>.json → runda0_E10) albo UCZEN0.
# Przełączniki: P (procesy naraz, domyślnie 9), BODIES ("KW PR"), WAR (warianty), SEEDS.
set -u
cd "$(dirname "$0")/.."
export PY=.venv/bin/python L=logs/E10
P=${P:-9}; BODIES=${BODIES:-"KW PR"}; WAR=${WAR:-"A B C CLOS D NEG LOS"}
mkdir -p $L
etap=$1
[ $etap = pilot ] && SEEDS=${SEEDS:-"100 101"} || SEEDS=${SEEDS:-"0 1 2 3 4 5 6 7 8 9 10 11"}
U0=${UCZEN0:-$($PY -c "import json; print(json.load(open('logs/E9/analysis_$etap.json'))['runda0_E10']['uczen'])")}
echo "start $etap $(date -u +%H:%M:%S) runda0=$U0"
job() {  # etap cialo wariant ziarno [dodatkowe argumenty]; pomija bieg, którego wynik już jest
  [ -f "$L/$1_$2_$3_s$4.json" ] || $PY scripts/E10.py --tag "$1" --zrodlo "$1" --body "$2" --wariant "$3" --seed "$4" "${@:5}" 2>&1 | grep -E "^koniec|Error|Traceback"
}
export -f job
for b in $BODIES; do ko=$($PY -c "import json; print(json.load(open('logs/E9/wybor.json'))['$b']['k_obr'])")
  for s in $SEEDS; do
    echo "$etap $b HEUR $s --k_obr $ko"
    for v in $WAR; do echo "$etap $b $v $s --uczen0 $U0"; done
  done
done | xargs -P $P -L 1 bash -c 'job "$@"' _
echo "koniec $etap $(date -u +%H:%M:%S)"
