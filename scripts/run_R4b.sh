#!/bin/bash
# R4b: etapy biegu uczniów klasycznych (tylko symulacja). Użycie: scripts/run_R4b.sh stroj|stroj2|pilot|main
# stroj: ziarna 90, 91 (dane L ze strojenia E9); siatki 3 × 3: A_KOREKTA (K × postać), BAYES (próg pytania × pewność naprawy),
#        IDENT (siła przyciągania × liczba pchnięć w dopasowaniu); C_PIEC z ustawieniami z R4 (bez strojenia).
# pilot: ziarna 100, 101; main: ziarna 0–11; ustawienia z logs/R4b/wybor.json. Gotowe wyniki są pomijane (bieg wznawialny).
# Przełączniki: P (procesy naraz), BODIES, SEEDS, UCZ.
set -u
cd "$(dirname "$0")/.."
PY=.venv/bin/python; L=logs/R4b
P=${P:-8}; BODIES=${BODIES:-"KW PR"}; UCZ=${UCZ:-"A_KOREKTA C_PIEC BAYES IDENT"}
mkdir -p $L
etap=$1
echo "start $etap $(date -u +%H:%M:%S)"
run() { xargs -P $P -L 1 $PY scripts/R4b.py 2>&1 | grep -E "^koniec|[Ee]rror|Traceback"; }
biegi() {  # tag, zrodlo, ziarna, uczen, ustawienia (albo puste)
  for b in $BODIES; do for s in $3; do echo "$1 --zrodlo $2 --body $b --seed $s --uczen $4${5:+ --ust $5}"; done; done
}
ust() { $PY -c "import json,sys; print(','.join(f'{k}={v}' for k,v in json.load(open('$L/wybor.json'))['$1'].get('$2',{}).items() if not k.startswith('_')))"; }
case $etap in
  stroj)
    S=${SEEDS:-"90 91"}
    $PY -c "import sys; sys.path.insert(0,'scripts'); import R4b; [R4b.kalibracja(b) for b in '$BODIES'.split()]"  # kalibracja raz, przed biegami
    { for K in 0.25 0.5 1.0; do for fo in stala prop srednia3; do biegi stroj stroj "$S" A_KOREKTA "K=$K,forma=$fo"; done; done
      for pr in 3 5 10; do for pe in 0.8 0.9 0.95; do biegi stroj stroj "$S" BAYES "prog=$pr,pewnosc=$pe"; done; done
      for la in 0.1 1.0 10.0; do for n in 5 10 20; do biegi stroj stroj "$S" IDENT "lam=$la,n_pch=$n"; done; done
      biegi stroj stroj "$S" C_PIEC ""; } | run ;;
  stroj2)  # rozszerzenie siatek, których optimum wypadło na brzegu (ta sama procedura dla obu ciał): K w dół, pewność w dół, przyciąganie w górę
    S=${SEEDS:-"90 91"}
    { for fo in stala prop srednia3; do biegi stroj stroj "$S" A_KOREKTA "K=0.125,forma=$fo"; done; biegi stroj stroj "$S" A_KOREKTA "K=0.0,forma=stala"
      for pr in 3 5 10; do biegi stroj stroj "$S" BAYES "prog=$pr,pewnosc=0.7"; done
      for n in 5 10 20; do biegi stroj stroj "$S" IDENT "lam=100.0,n_pch=$n"; done; } | run ;;
  pilot|main)
    [ $etap = pilot ] && S=${SEEDS:-"100 101"} || S=${SEEDS:-"0 1 2 3 4 5 6 7 8 9 10 11"}
    for u in $UCZ; do for b in $BODIES; do BODIES=$b biegi $etap $etap "$S" $u "$(ust $b $u)"; done; done | run ;;
esac
echo "koniec $etap $(date -u +%H:%M:%S)"
