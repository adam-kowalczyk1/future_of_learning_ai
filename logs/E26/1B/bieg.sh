#!/bin/zsh
cd /Users/admin/future_of_learning_ai; P=(.venv/bin/python -W ignore)
$P scripts/E26_1B.py nauka && $P scripts/E26_1B.py ocena && $P scripts/E26_1B_analiza.py && $P scripts/E26_1B_pokrycie.py logs/E26/1B/egzamin.pkl
echo KONIEC $(date)
