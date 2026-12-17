#!/bin/zsh
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; P=.venv/bin/python
$P -W ignore experiments/FLOWER/bieg.py logs/FLOWER/glowny S A,A2,B,B2,C,D,E,F,F0,N,G,Z,H,P 0-23 400 -P 4 --slady || exit 1
echo ETAP_S
