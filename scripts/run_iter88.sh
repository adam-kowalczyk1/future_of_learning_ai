#!/bin/bash
# Iteracja 88: pakiet eskalacyjny deploy/prior_order uruchomiony LOKALNIE (MPS), seed 0, kolejność P0 → PA → B.
# Te same ustawienia co w deploy/prior_order/run.sh (pełna skala): 8 warstw, d = 512, 30 000 kroków, wsad 64; lr 0,001 (P0) / 0,002 (PA, B);
# priorytet w PA włączany między 30% a 50% kroków. Ok. 3,5 h na bieg. PID w logs/iter88.pid (zatrzymanie: kill -TERM -<PID>).
cd "$(dirname "$0")/.." || exit 1
echo $$ > logs/iter88.pid
E="--corpus data/dl_enwik8/enwik8 --device mps --d 512 --layers 8 --heads 8 --bs 64 --steps 30000 --eval_every 2500 --novel 0 --timeout_s 172800"
for arm in P0 PA B; do
  [ -f logs/esc_full_${arm}_s0.json ] && continue
  case $arm in
    P0) X="--lr 0.001 --ngram_orders 2,3,4,6 --tables counts";;
    PA) X="--lr 0.002 --ngram_orders 2,3,4,6 --tables counts --prior_ramp 9000,15000";;
    B)  X="--lr 0.002";;
  esac
  echo "start $arm $(date)"
  .venv/bin/python scripts/lm.py --name esc_full_${arm}_s0 --seed 0 $E $X > logs/esc_full_${arm}_s0.log 2>&1
  tail -1 logs/esc_full_${arm}_s0.log | cut -c1-260
done
echo "koniec $(date)"
rm -f logs/iter88.pid
