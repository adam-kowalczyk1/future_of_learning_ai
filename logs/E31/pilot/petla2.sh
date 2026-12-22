# bierze kolejne (robot, wariant); jedno dzieciństwo wstrzymane na czas pracy
q=$(ps -Ao pid,args | grep "dziecinstwo.py 243" | grep -v "zsh\|grep\|caffeinate" | awk '{print $1}'); [ -n "$q" ] && kill -STOP ${=q}
for w in C E Cv1 D; do for s in 198 199 212 213 214 215; do echo $s $w; done; done | xargs -P $1 -L 1 sh -c '.venv/bin/python -W ignore experiments/E31/e31.py $0 logs/E31/pilot/petla2 $1' >> logs/E31/pilot/petla2.log 2>&1
[ -n "$q" ] && kill -CONT ${=q}; echo KONIEC $(date) >> logs/E31/pilot/petla2.log
