#!/bin/zsh
cd /Users/admin/future_of_learning_ai; mkdir -p logs/E25/pilot logs/E25/ruch
.venv/bin/python scripts/E25_pilot.py sondy -P 5
.venv/bin/python scripts/E25_pilot.py bieg -P 5
.venv/bin/python scripts/E25_ruch.py losowe -P 5
.venv/bin/python scripts/E25_ruch.py bieg --ziarna 0-3 -P 5
echo KONIEC $(date)
