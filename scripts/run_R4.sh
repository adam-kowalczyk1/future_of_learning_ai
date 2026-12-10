#!/bin/bash
# R4: etapy biegu (tylko symulacja). Użycie: scripts/run_R4.sh stroj|pilot|main|dod
# Każdy etap najpierw losuje i zapisuje cele testowe (jeśli ich jeszcze nie ma) i liczy modele sprzed zmiany, potem uczniów.
# stroj: ziarna 90, 91 (dane L ze strojenia E9); siatki: A_KOREKTA i BK_ZAMR (osobno) K × postać, B_JEDEN i C_PIEC udział nowych danych f.
# pilot: ziarna 100, 101 (dane L z pilota E9); main: ziarna 0–11 (bieg główny E9); ustawienia z logs/R4/wybor.json.
# dod:   C_PIEC z 3 i 10 sieciami na jednym ziarnie (0). Przełączniki: P (procesy naraz), BODIES, SEEDS, UCZ.
set -u
cd "$(dirname "$0")/.."
export PY=.venv/bin/python L=logs/R4
P=${P:-8}; BODIES=${BODIES:-"KW PR"}; ZM="0.5 2.0"
UCZ=${UCZ:-"A_KOREKTA A0_HEUR BK_ZAMR B_JEDEN C_PIEC C_LOS C_SZUM POMIESZANE"}
mkdir -p $L
etap=$1
echo "start $etap $(date -u +%H:%M:%S)"
job() {  # plik_wyniku, potem argumenty R4.py; pomija bieg, którego wynik już jest
  [ -f "$L/$1" ] && return; if [ -n "${NA_PRADZIE:-}" ]; then until pmset -g batt | grep -q "AC Power"; do sleep 30; done; fi
  [ -f "$L/$1" ] || $PY scripts/R4.py "${@:2}" 2>&1 | grep -E "^koniec|[Ee]rror|Traceback"
}
export -f job
run() { xargs -P $P -L 1 bash -c 'job "$@"' _; }
przygotuj() {  # zrodlo, ziarna, liczby sieci
  for b in $BODIES; do for s in $2; do echo "cele_${b}_s${s}_n50.npy --uczen CELE --body $b --seed $s"; done; done | run
  for b in $BODIES; do for s in $2; do for e in $3; do echo "brak --uczen BAZA --zrodlo $1 --body $b --seed $s --E $e"; done; done; done | run
}
biegi() {  # tag, zrodlo, ziarna, uczniowie, dodatkowe argumenty
  for b in $BODIES; do for z in $ZM; do for s in $3; do for u in $4; do
    echo "$1_${b}_z${z}_${u}_s$s.json --tag $1 --zrodlo $2 --body $b --zmiana $z --seed $s --uczen $u${5:+ $5}"  # bez spacji na końcu: xargs -L 1 skleja wiersz zakończony spacją z następnym
  done; done; done; done
}
case $etap in
  stroj)
    S=${SEEDS:-"90 91"}; przygotuj stroj "$S" "1 5"
    { for K in ${KS:-0.25 0.5 0.75 1.0}; do for fo in ${FORMS:-stala prop}; do biegi "stroj-K${K}${fo}" stroj "$S" "A_KOREKTA BK_ZAMR" "--K $K --forma $fo"; done; done
      for f in ${FS:-brak 0.25 0.5 0.75 1.0}; do biegi "stroj-f${f}" stroj "$S" "B_JEDEN C_PIEC" "--f $f"; done; } | run ;;
  pilot) S=${SEEDS:-"100 101"}; przygotuj pilot "$S" "1 5"; biegi pilot pilot "$S" "$UCZ" "" | run ;;
  main)  S=${SEEDS:-"0 1 2 3 4 5 6 7 8 9 10 11"}; przygotuj main "$S" "1 5"; biegi main main "$S" "$UCZ" "" | run ;;
  odtw)  # odtworzenie wag po zmianie (pierwszy bieg ich nie zapisał); NA_PRADZIE=1: każdy bieg czeka na zasilacz
    S=${SEEDS:-"0 1 2 3 4 5 6 7 8 9 10 11"}; biegi odtw main "$S" "B_JEDEN C_PIEC C_LOS C_SZUM POMIESZANE" "" | run; $PY scripts/R4_odtworz.py ;;
  dod)   S=${SEEDS:-"0"}; przygotuj main "$S" "3 10"; for e in 3 10; do biegi "dod-E$e" main "$S" C_PIEC "--E $e"; done | run ;;
esac
echo "koniec $etap $(date -u +%H:%M:%S)"
