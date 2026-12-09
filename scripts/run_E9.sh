#!/bin/bash
# E9: etapy biegu (tylko symulacja). Użycie: scripts/run_E9.sh stroj|pilot|main|czas
# czas: po biegu głównym, na wolnym procesorze, jeden proces naraz — czas obliczeń na wybór pchnięcia (600 pchnięć, ziarno 0).
# Przełączniki: P (procesy naraz, domyślnie 9), BODIES ("KW PR"), LATY ("1 0"), UCZ (uczniowie), SEEDS.
set -u
cd "$(dirname "$0")/.."
export PY=.venv/bin/python L=logs/E9
P=${P:-9}; BODIES=${BODIES:-"KW PR"}; LATY=${LATY:-"1 0"}; UCZ=${UCZ:-"L D0 D LP POMIESZANE"}
mkdir -p $L
etap=$1
echo "start $etap $(date -u +%H:%M:%S)"
job() {  # tag cialo lata uczen ziarno [dodatkowe argumenty]; pomija bieg, którego wynik już jest
  [ -f "$L/$1_$2_lata$3_$4_s$5.json" ] || $PY scripts/E9.py --tag "$1" --body "$2" --lata "$3" --uczen "$4" --seed "$5" "${@:6}" 2>&1 | grep -E "^koniec|Error|Traceback"
}
export -f job
wyb() { $PY -c "import json; print(json.load(open('$L/wybor.json'))['$1']['$2'])"; }
case $etap in
  stroj)  # wspólny model: krok uczenia i liczba kroków na 25 pchnięć (na L); klasyka: stała obrotu
    for b in $BODIES; do for s in ${SEEDS:-90 91}; do
      for lr in 0.0003 0.001 0.003 0.01; do for k in 100 300; do echo "lr${lr}k${k} $b 1 L $s --lr $lr --kroki $k"; done; done
      for ko in 125 250 500 1000 2000; do echo "heur$ko $b 1 HEUR $s --k_obr $ko"; done
    done; done ;;
  pilot|main)
    [ $etap = pilot ] && SEEDS=${SEEDS:-"100 101"} || SEEDS=${SEEDS:-"0 1 2 3 4 5 6 7 8 9 10 11"}
    for b in $BODIES; do lr=$(wyb $b lr); k=$(wyb $b kroki); ko=$(wyb $b k_obr)
      for s in $SEEDS; do for la in $LATY; do
        echo "$etap $b $la HEUR $s --k_obr $ko"; echo "$etap $b $la LOS0 $s"
        for u in $UCZ; do [ $la = 0 ] && [ $u = POMIESZANE ] && continue; echo "$etap $b $la $u $s --lr $lr --kroki $k"; done
      done; done
    done ;;
  czas) P=1
    for b in $BODIES; do lr=$(wyb $b lr); k=$(wyb $b kroki)
      for u in L D0 D LP; do echo "czas $b 1 $u 0 --lr $lr --kroki $k --n_push 600"; done
    done ;;
esac | xargs -P $P -L 1 bash -c 'job "$@"' _
echo "koniec $etap $(date -u +%H:%M:%S)"
