P=(.venv/bin/python -W ignore); L=logs/E31/pilot
$P experiments/E31/porownaj.py logs/E30/surowe 's19[89]_c3001_[0-4].npz' tapnext 6 $L/tory >> $L/por.log 2>&1
$P experiments/E31/porownaj.py logs/E30/surowe 's19[89]_c300[12]_[0-4].npz' tapir512 6 $L/tory >> $L/por.log 2>&1
for m in xfeat dis kom; do $P experiments/E31/odniesienie.py logs/E30/surowe 's19[89]_c300[12]_[0-4].npz' $m $L/tory >> $L/odn.log 2>&1; done
echo KONIEC $(date) >> $L/por.log
