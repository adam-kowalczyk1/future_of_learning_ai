#!/bin/bash
# Iteracja 42: czyste czasy kroku. Uruchamiać TYLKO na nieobciążonej maszynie (skrypt sam czeka, aż nie będzie innych moich biegów).
cd "$(dirname "$0")/.." || exit 1
while pgrep -f "scripts/l[m].py|arm_sysi[d].py|lr_bracke[t].py|scripts/ar[m].py|so10[0].py" > /dev/null; do sleep 20; done
E="--corpus data/dl_enwik8/enwik8 --steps 1000 --eval_every 250 --novel 0"
T="--ngram_orders 2,3,4,6"; M="--opt muon --muon_lr 0.04"
run() { n=$1; shift; .venv/bin/python scripts/lm.py --name tm_$n $E "$@" > /dev/null 2>&1 || echo "tm_$n NIEUDANY"; }
run base --lr 0.016
run tables $T --lr 0.032
run muon $M --lr 0.016
run combo $M $T --lr 0.064
run combo_rows $M $T --lr 0.064 --table_opt rows --table_lr_mult 2
run L1d96 $M $T --lr 0.064 --layers 1
run L1d32 $M $T --lr 0.128 --layers 1 --d 32
run L0d96 $T --lr 0.064 --layers 0
run fp240 --d 240 --lr 0.004
.venv/bin/python - <<'PY'
import json
names = ["base", "tables", "muon", "combo", "combo_rows", "L1d96", "L1d32", "L0d96", "fp240"]
out = {}
for n in names:
    try:
        j = json.load(open(f"logs/tm_{n}.json"))
    except FileNotFoundError:
        continue
    t = {c["step"]: c["t_train_s"] for c in j["curve"]}
    ms = (t[1000] - t[250]) / 750 * 1e3
    out[n] = {"ms_na_krok": round(ms, 2), "tokeny_na_s": round(8192 / ms * 1e3), "rss_gib": j["profile"]["peak_rss_gib"], "mps_gib": j["profile"]["mps_driver_gib"], "val_bpb_1000": j["final_val_bpb"]}
    print("CZAS", n, json.dumps(out[n]), flush=True)
json.dump(out, open("logs/timing_clean.json", "w"), indent=1)
PY
