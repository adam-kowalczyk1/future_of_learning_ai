#!/bin/zsh
cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; P=.venv/bin/python
until grep -q KONIEC_TRZECI logs/FLOWER/bieg4.log; do sleep 5; done
$P -W ignore experiments/FLOWER/E26_1C.py dane || exit 1
n=$($P -c "import pickle;L=pickle.load(open('logs/FLOWER/E26_1C/zycie_zamiar.pkl','rb'))['L'];print(sum(z['rodzaj']=='uniesiony' for z in L))")
echo "uniesien w danych zamiar: $n"
[ $n -ge 20 ] || { echo "WARUNEK E26.1C NIESPELNIONY"; exit 0; }
$P -W ignore experiments/FLOWER/E26_1C.py nauka && $P -W ignore experiments/FLOWER/E26_1C.py ocena && echo KONIEC_E26_1C
