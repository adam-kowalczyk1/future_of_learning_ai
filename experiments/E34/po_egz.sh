#!/bin/zsh
# po_egz.sh — po sprawdzianie wersji z dwiema kamerami rusza nauczyciel etapu 2 (D415)
until grep -q KONIEC_EGZAMINU logs/E34/ld/pl.fol.e34.egz.out; do pgrep -f "egz.sh ruch3" >/dev/null || { echo "sprawdzian przerwany"; exit 1; }; sleep 5; done
.venv/bin/python experiments/E34/nauczyciel.py d415_n1 0 30
