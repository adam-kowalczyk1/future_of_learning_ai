#!/bin/bash
# Iteracja 10: uczenie ciągłe A (strony man) -> B (kod Pythona); zapominanie A po treningu na B.
cd "$(dirname "$0")/.." || exit 1
b() { python3 experiments/lm_bench.py "$@"; }
NG="--ngram_orders 2,3,4,6 --ngram_rows_log2 16"
for s in 0 1; do
  b --name clA_fp_s$s --d 96 --seed $s --save logs/ckpt_fp_s$s.pt
  b --name clA_ng_s$s --d 96 --seed $s $NG --save logs/ckpt_ng_s$s.pt
  B="--corpus data/code.bin --eval_also data/corpus.bin --steps 1000 --d 96 --seed $s"
  b --name clB_fp_uni_s$s $B --load logs/ckpt_fp_s$s.pt
  b --name clB_fp_low_s$s $B --load logs/ckpt_fp_s$s.pt --trunk_lr_mult 0.1
  b --name clB_ng_uni_s$s $B $NG --load logs/ckpt_ng_s$s.pt
  b --name clB_ng_slowtrunk_s$s $B $NG --load logs/ckpt_ng_s$s.pt --trunk_lr_mult 0.1
done
