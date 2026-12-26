#!/bin/zsh
# etap2.sh — uczeń z samą D415: najpierw patrzenie, potem patrzenie i ruch razem
export D415=1; n=logs/E34/nauczyciel_d415.pt
.venv/bin/python experiments/E34/oko.py d415_oko1 10 18 $n || exit 1
.venv/bin/python experiments/E34/uczen.py d415_r1 11 90 $n logs/E34/d415_oko1/siec.pt razem
