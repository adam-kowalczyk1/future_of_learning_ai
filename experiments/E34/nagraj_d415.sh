#!/bin/zsh
# Nagrywa 12 s koloru wyłącznie z D415 (szuka jej po nazwie; gdy jej nie ma, nie nagrywa niczego). Uruchamiać w zwykłym Terminalu macOS.
cd "$(dirname $0)/../.." || exit 1; ff=/Users/admin/miniforge3/bin/ffmpeg; k=logs/E34/d415; mkdir -p $k; p=$k/$(date +%H%M%S)
nr=$($ff -hide_banner -f avfoundation -list_devices true -i "" 2>&1 | sed -n '/video devices/,/audio devices/p' | grep -i "realsense.*rgb" | sed -E 's/.*\] \[([0-9]+)\].*/\1/' | head -1)
[ -z "$nr" ] && { echo "Nie widzę D415. Nic nie nagrałem."; exit 1; }; echo "D415 to kamera nr $nr"; [ "$1" = "sprawdz" ] && exit 0
for u in 1280x720:30 1280x720:15 1280x720:10 1280x720:6 640x480:30 640x480:15; do
  echo "Próbuję ${u}. Nagrywam 12 sekund..."
  if $ff -hide_banner -loglevel error -y -f avfoundation -framerate ${u#*:} -video_size ${u%:*} -i "$nr:none" -t 12 -c:v libx264 -crf 16 -pix_fmt yuv420p $p.mp4 2> $p.txt && [ -s $p.mp4 ]; then echo "GOTOWE: $p.mp4 ($u)"; exit 0; fi
done
echo "Nie udało się. Powód:"; tail -5 $p.txt; exit 1
