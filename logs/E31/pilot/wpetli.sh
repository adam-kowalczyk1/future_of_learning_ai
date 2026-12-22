# po zakończeniu porównania na nagraniach: widzenie w pętli, 1 zadanie
while ps -Ao args | grep -E "E31/(porownaj|odniesienie).py|pilot/por.sh" | grep -v grep > /dev/null; do sleep 3; done
for s in 198 213 212; do .venv/bin/python -W ignore experiments/E31/e31.py $s logs/E31/pilot/wpetli C,C@tapir512+,C@tapir512,C@dis 3 1 >> logs/E31/pilot/wpetli.log 2>&1; done
echo KONIEC $(date) >> logs/E31/pilot/wpetli.log
