while pgrep -f "e31.py [0-9]* logs/E31/pilot/dane2" > /dev/null; do sleep 2; done
sleep 3; p=$(ps -Ao pid,comm,args | grep "porownaj.py logs/E30" | grep -v "zsh\|grep" | awk '{print $1}' | tr '\n' ' '); kill -STOP ${=p}
for s in 198 199 212 213 214 215 216 217 218 219; do .venv/bin/python -W ignore experiments/E31/e31.py $s logs/E31/pilot/petla1 C,D,E; done >> logs/E31/pilot/petla1.log 2>&1
kill -CONT ${=p}; echo KONIEC $(date) >> logs/E31/pilot/petla1.log
