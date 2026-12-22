P=(.venv/bin/python -W ignore); T=logs/E31/pilot/tory2; L=logs/E31/pilot/n4.log
E31_RAMPA=1 $P experiments/E31/nagraj31.py 213 5 1 2 >> $L 2>&1
for m in tapir512 tapiro512; do $P experiments/E31/porownaj31.py logs/E31/surowe 's213_c10*.npz' $m 6 $T >> $L 2>&1; done
$P experiments/E31/odniesienie.py logs/E31/surowe 's213_c10*.npz' dis $T >> $L 2>&1
E31_RAMPA=1 $P experiments/E31/nagraj31.py 199 5 1 2 >> $L 2>&1
for m in tapir512 tapiro512; do $P experiments/E31/porownaj31.py logs/E31/surowe 's199_c10*.npz' $m 6 $T >> $L 2>&1; done
$P experiments/E31/odniesienie.py logs/E31/surowe 's199_c10*.npz' dis $T >> $L 2>&1
echo KONIEC $(date) >> $L
