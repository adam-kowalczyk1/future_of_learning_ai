#!/bin/zsh
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; P=.venv/bin/python; G=logs/FLOWER; B=experiments/FLOWER/bieg_3.py
until grep -q KONIEC_ROBOT $G/bieg3.log; do sleep 5; done
for k in okno:5 okno:20 okno:80; do $P -W ignore $B $G/trzeci SH D,F0 200-223 400 --pamiec $k || exit 1; done
$P -W ignore $B $G/trzeci SH D,F0 200-223 400 || exit 1
echo KONIEC_TRZECI
