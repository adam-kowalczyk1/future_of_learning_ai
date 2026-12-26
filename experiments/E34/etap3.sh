#!/bin/zsh
# etap3.sh — po diagnozie: większe oko, klatki równo z różnych odległości, dłuższe patrzenie, potem patrzenie i ruch razem
export D415=1; n=logs/E34/nauczyciel_d415.pt
.venv/bin/python experiments/E34/oko.py d415_oko2 20 70 $n || exit 1
.venv/bin/python experiments/E34/uczen.py d415_r2 21 160 $n logs/E34/d415_oko2/siec.pt razem
experiments/E34/egz2.sh d415_r2 6100
