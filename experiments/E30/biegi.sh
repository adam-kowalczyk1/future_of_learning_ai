#!/bin/zsh
# biegi.sh KATALOG "ROBOTY" "WARIANTY" [OKRESY] — 4 procesy naraz, wznawialne po okresie
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; mkdir -p $1
for s in ${=2}; do for w in ${=3}; do echo $s $w; done; done | xargs -P 4 -L 1 sh -c '.venv/bin/python -W ignore experiments/E30/e30.py $1 $2 '$1' '${4:-2}' >> '$1'/s$1_$2.log 2>&1' _
echo KONIEC >> $1/koniec.log
