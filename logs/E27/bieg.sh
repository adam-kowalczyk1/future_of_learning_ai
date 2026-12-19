#!/bin/zsh
cd /Users/admin/future_of_learning_ai/experiments/E27; export OMP_NUM_THREADS=1; P=../../.venv/bin/python
$P -W ignore e27_1.py 0-11 1000,100 -P 5 || exit 1
$P -W ignore e27_1.py 0-11 3000,300 -P 5 --modele M0,M1,M2,M3 || exit 1
echo ETAP_E27_1
$P -W ignore e27_2.py 0-11 -P 5 || exit 1
echo KONIEC_E27_2
