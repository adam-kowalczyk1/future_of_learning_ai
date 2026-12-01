#!/bin/bash
# Iteracja 21: audyt Red-Team — strojenie lr z domknięciem siatki dla baseline'u, tablic n-gramów i Muona (enwik8, fp96, 2000 kroków).
cd "$(dirname "$0")/.." || exit 1
E="--corpus data/dl_enwik8/enwik8"
B() { .venv/bin/python scripts/lr_bracket.py "$@"; }
# baseline AdamW: znane punkty seed 0 z Iteracji 13 i 20
for s in 0 1 2; do [ -f logs/m20_adamw_lr4e-3_s$s.json ] && cp logs/m20_adamw_lr4e-3_s$s.json logs/a21_fp96_lr0.004_s$s.json; done
B --tag a21_fp96 --start 8e-3 --known 1e-3:2.7978,2e-3:2.4651,4e-3:2.2425 -- $E
# tablice n-gramów: znany punkt lr 2e-3 (Iteracja 13)
B --tag a21_ng16 --start 4e-3 --known 2e-3:2.0021 -- $E --ngram_orders 2,3,4,6
# Muon: lr pomocniczego AdamW = najlepsze lr baseline'u; znane punkty przy aux 2e-3 nie są porównywalne, więc siatka od 0,02
BEST=$(.venv/bin/python -c "import json;print(json.load(open('logs/a21_fp96_bracket.json'))['best'])")
B --tag a21_muon --param --muon_lr --start 0.02 -- $E --opt muon --lr $BEST
