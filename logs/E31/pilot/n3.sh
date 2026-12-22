P=(.venv/bin/python -W ignore); T=logs/E31/pilot/tory2; L=logs/E31/pilot/n3.log
$P experiments/E31/porownaj31.py logs/E31/surowe 's213_*.npz' tapir512 6 $T >> $L 2>&1
$P experiments/E31/odniesienie.py logs/E31/surowe 's213_*.npz' dis $T >> $L 2>&1
$P experiments/E31/nagraj31.py 199 5 1 2 >> $L 2>&1
for m in tapiro512 tapir512; do $P experiments/E31/porownaj31.py logs/E31/surowe 's199_*.npz' $m 6 $T >> $L 2>&1; done
$P experiments/E31/odniesienie.py logs/E31/surowe 's199_*.npz' dis $T >> $L 2>&1
$P experiments/E31/porownaj31.py logs/E31/surowe '*.npz' cotr 3 $T >> $L 2>&1
$P experiments/E31/porownaj31.py logs/E31/surowe '*.npz' tapnext 6 $T >> $L 2>&1
echo KONIEC $(date) >> $L
