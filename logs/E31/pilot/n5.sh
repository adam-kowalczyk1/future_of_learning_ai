P=(.venv/bin/python -W ignore); L=logs/E31/pilot/n5.log
for s in 213 198; do for w in C@tapir512+ C@tapir512 C@ideal C@dis; do $P experiments/E31/e31.py $s logs/E31/pilot/wpetli3 $w 3 1 >> $L 2>&1; done; done
$P experiments/E31/odniesienie.py logs/E31/surowe 's213_c10*.npz' dis logs/E31/pilot/tory2 >> $L 2>&1
echo KONIEC $(date) >> $L
