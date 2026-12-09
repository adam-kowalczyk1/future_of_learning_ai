#!/bin/bash
# E10: etapy biegu (tylko symulacja). Użycie: scripts/run_E10.sh pilot|main
# Runda 0 = uczeń wskazany przez analizę biegu głównego E9 (logs/E9/analysis_main.json → runda0_E10) po 250 pchnięciach.
# pilot: ziarna 100–107; runda 0 liczona tutaj (ten sam uczeń E9); wariant D na 8 ziarnach (rozrzut do progów alarmów),
#        pozostałe warianty na ziarnach 100, 101; sufit: wszyscy czterej uczniowie E9 po 10 000 pchnięć na ziarnach 100, 101.
# main:  ziarna 0–11; runda 0 z biegu głównego E9; sufit: uczeń wybrany w pilocie (logs/E10/progi.json).
# Przełączniki: P (procesy naraz, domyślnie 9), BODIES ("KW PR"), WAR (warianty), SEEDS, UCZEN0.
set -u
cd "$(dirname "$0")/.."
export PY=.venv/bin/python L=logs/E10
P=${P:-9}; BODIES=${BODIES:-"KW PR"}; WAR=${WAR:-"A B C CLOS D NEG LOS"}
mkdir -p $L
etap=$1
U0=${UCZEN0:-$($PY -c "import json; print(json.load(open('logs/E9/analysis_main.json'))['runda0_E10']['uczen'])")}
echo "start $etap $(date -u +%H:%M:%S) runda0=$U0"
job() {  # plik_wyniku, potem argumenty E10.py; pomija bieg, którego wynik już jest
  [ -f "$L/$1" ] || $PY scripts/E10.py "${@:2}" 2>&1 | grep -E "^koniec|Error|Traceback"
}
export -f job
run() { xargs -P $P -L 1 bash -c 'job "$@"' _; }
ko() { $PY -c "import json; print(json.load(open('logs/E9/wybor.json'))['$1']['k_obr'])"; }
if [ $etap = pilot ]; then
  S8=${SEEDS:-"100 101 102 103 104 105 106 107"}; S2="100 101"
  for b in $BODIES; do for s in $S8; do echo "r0_${b}_lata1_${U0}_s$s.json --wariant R0 --body $b --seed $s --uczen0 $U0"; done; done | run
  for b in $BODIES; do
    for s in $S8; do echo "pilot_${b}_D_s$s.json --tag pilot --zrodlo r0 --body $b --wariant D --seed $s --uczen0 $U0"; done
    for s in $S2; do
      echo "pilot_${b}_HEUR_s$s.json --tag pilot --body $b --wariant HEUR --seed $s --k_obr $(ko $b)"
      for v in $WAR; do [ $v = D ] || echo "pilot_${b}_${v}_s$s.json --tag pilot --zrodlo r0 --body $b --wariant $v --seed $s --uczen0 $U0"; done
      for u in L D0 D LP; do echo "pilot_${b}_SUFIT-${u}_s$s.json --tag pilot --body $b --wariant SUFIT --seed $s --uczen0 $u"; done
    done
  done | run
else
  SEEDS=${SEEDS:-"0 1 2 3 4 5 6 7 8 9 10 11"}
  SU=$($PY -c "import json; print(json.load(open('$L/progi.json'))['sufit_uczen'])")
  for b in $BODIES; do for s in $SEEDS; do
    echo "main_${b}_HEUR_s$s.json --tag main --body $b --wariant HEUR --seed $s --k_obr $(ko $b)"
    echo "main_${b}_SUFIT-${SU}_s$s.json --tag main --body $b --wariant SUFIT --seed $s --uczen0 $SU"
    for v in $WAR; do echo "main_${b}_${v}_s$s.json --tag main --zrodlo main --body $b --wariant $v --seed $s --uczen0 $U0"; done
  done; done | run
fi
echo "koniec $etap $(date -u +%H:%M:%S)"
