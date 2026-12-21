#!/bin/zsh
# Egzamin E30: D (serwo), C (rozkład), T (śledzenie). Po 4 roboty naraz, wznawialne (gotowe pliki pomijane).
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; mkdir -p logs/E30/egzD logs/E30/egzC logs/E30/egzT; N=logs/E30/noc.log
(cd experiments/E30 && shasum -c FROZEN.sha256) >> $N 2>&1 || { echo "ZŁE SKRÓTY" >> $N; exit 1; }
echo "START D $(date)" >> $N; seq 212 235 | xargs -P 4 -I{} sh -c '.venv/bin/python -W ignore experiments/E30/e30_serwo.py {} logs/E30/egzD wszystkie 5 >> logs/E30/egzD/s{}.log 2>&1 || echo "BŁĄD D {}" >> logs/E30/noc.log'
echo "START C $(date)" >> $N; seq 212 235 | xargs -P 4 -I{} sh -c '[ -s logs/E30/egzC/s{}.json ] || .venv/bin/python -W ignore experiments/E30/rozklad.py {} logs/E30/egzC >> logs/E30/egzC/s{}.log 2>&1 || echo "BŁĄD C {}" >> logs/E30/noc.log'
echo "START T $(date)" >> $N; .venv/bin/python experiments/E30/kolejka.py logs/E30/kolejka_T.json >> $N 2>&1
echo "KONIEC NOCY $(date)" >> $N
