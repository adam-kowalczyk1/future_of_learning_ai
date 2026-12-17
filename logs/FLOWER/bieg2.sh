#!/bin/zsh
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; P=.venv/bin/python; G=logs/FLOWER
n() { grep -q KONIEC logs/E26/1B/bieg.log && echo 5 || echo 4 }
until grep -q ETAP_S $G/bieg.log; do sleep 5; done
for m in F Z; do
  for d in tasowana krotka tak_nie; do $P -W ignore experiments/FLOWER/bieg.py $G/przyczyny S $m 0-23 400 -P $(n) --pamiec $d || exit 1; done
  $P -W ignore experiments/FLOWER/bieg.py $G/przyczyny S $m 0-23 400 -P $(n) --ukryj || exit 1
done
echo ETAP_PRZYCZYNY
$P -W ignore experiments/FLOWER/przeniesienie.py 0-23 -P $(n) || exit 1
echo ETAP_PRZENIESIENIE
$P -W ignore experiments/FLOWER/bieg.py $G/glowny WLH A,A2,B,B2,C,D,E,F,F0,N,G,Z,H,P 0-23 400 -P $(n) || exit 1
echo KONIEC_FLOWER
