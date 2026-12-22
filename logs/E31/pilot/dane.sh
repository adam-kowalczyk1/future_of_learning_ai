p=$(pgrep -f "ython.*porownaj.py logs/E30" | tr '\n' ' '); kill -STOP ${=p}
for s in 198 199 212 213 214 215 216 217 218 219; do .venv/bin/python -W ignore experiments/E31/e31.py $s logs/E31/pilot/dane2 B; done >> logs/E31/pilot/dane2.log 2>&1
kill -CONT ${=p}; echo KONIEC $(date) >> logs/E31/pilot/dane2.log
