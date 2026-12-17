#!/bin/zsh
cd /Users/admin/future_of_learning_ai; P=.venv/bin/python
$P scripts/E26_etap1.py zycie oslep && $P scripts/E26_etap1.py zycie ciekawosc && $P scripts/E26_etap1.py nauka && $P scripts/E26_etap1.py egzamin && $P scripts/E26_analiza.py
echo KONIEC $(date)
