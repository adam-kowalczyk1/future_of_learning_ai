#!/bin/zsh
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; P=.venv/bin/python; G=logs/FLOWER; B=experiments/FLOWER/bieg_2.py
until grep -q -E "KONIEC_FLOWER" $G/bieg2.log; do sleep 5; done
$P -W ignore $B $G/drugi S A,B2,D,F0,F1,FT,FO,BG,Z,G 100-123 400 || exit 1
$P -W ignore $B $G/drugi S F0 100-123 400 --pamiec bez_pustych || exit 1
$P -W ignore $B $G/drugi S F0 100-123 400 --pamiec krotka || exit 1
$P -W ignore $B $G/poprawka SWLH D 0-23 400 || exit 1
echo ETAP_DRUGI
$P -W ignore $B $G/dlugi S A,B2,D,G,Z,F0 100-111 1500 || exit 1
echo ETAP_DLUGI
$P -W ignore experiments/FLOWER/robot.py $G/robot 0-15 2000 -P 5 && $P -W ignore experiments/FLOWER/robot_analiza.py && echo KONIEC_ROBOT
