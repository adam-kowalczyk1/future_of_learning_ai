#!/bin/zsh
# co 15 minut: czas, obciążenie, wolna pamięć, suma RSS procesów python E17, liczba gotowych składowych (E17-0)
cd /Users/admin/future_of_learning_ai
while true; do
  l=$(sysctl -n vm.loadavg | tr -d '{}')
  free=$(memory_pressure | grep "free percentage" | awk '{print $5}')
  rss=$(ps -axo rss,command | grep "[E]17.py\|[m]ultiprocessing" | awk '{s+=$1} END {printf "%.2f", s/1048576}')
  n=$(for e in x1 x2 x3 x4 x5; do printf "%s=%s " $e $(ls logs/E17/$e 2>/dev/null | grep -c json); done)
  echo "$(date '+%Y-%m-%d %H:%M:%S') load=[$l] wolna_pamiec=$free rss_python_GB=$rss gotowe: $n"
  sleep 900
done
