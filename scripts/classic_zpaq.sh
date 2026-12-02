#!/bin/bash
# Mocniejszy klasyczny punkt odniesienia: zpaq (mieszanie kontekstów), metoda 5, jeden blok 256 MiB (-m58), 1 wątek.
# bpb = 8·(|archiwum(całość)| − |archiwum(pierwsze 95%)|)/(bajty walidacji). Użycie: bash scripts/classic_zpaq.sh
cd "$(dirname "$0")/.." || exit 1
W=data/zpaq_tmp; rm -rf "$W"; mkdir -p "$W"
F=data/dl_enwik8/enwik8; N=$(stat -f %z "$F"); SP=$((N*95/100))
head -c "$SP" "$F" > "$W/train95"; cp "$F" "$W/full"
for f in train95 full; do
  /usr/bin/time -p zpaq a "$W/$f.zpaq" "$W/$f" -m${1:-58} -t1 > "$W/$f.log" 2> "$W/$f.time"
done
A=$(stat -f %z "$W/full.zpaq"); B=$(stat -f %z "$W/train95.zpaq")
echo "zpaq_m${1:-58} bpb_val_given_train $(echo "scale=4; 8*($A-$B)/($N-$SP)" | bc) bpb_whole $(echo "scale=4; 8*$A/$N" | bc) user_s_full $(grep user "$W/full.time" | awk '{print $2}') user_s_train $(grep user "$W/train95.time" | awk '{print $2}')" | tee -a logs/classic_zpaq.txt
rm -f "$W/train95" "$W/full" "$W"/*.zpaq
