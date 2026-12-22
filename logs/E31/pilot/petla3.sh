while ps -Ao args | grep "e31.py [0-9]* logs/E31/pilot/petla2" | grep -v grep > /dev/null; do sleep 2; done
for x in "198 E" "213 E" "198 Dwyr" "199 E" "212 E" "198 D" "213 Dwyr" "198 Etas"; do .venv/bin/python -W ignore experiments/E31/e31.py ${x% *} logs/E31/pilot/petla2 ${x#* }; done >> logs/E31/pilot/petla2.log 2>&1
echo KONIEC $(date) >> logs/E31/pilot/petla2.log
