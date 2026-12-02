#!/bin/bash
# Pakiet eskalacji (Iteracja 64): czy „pułapka gotowej podpowiedzi” utrzymuje się w większej skali.
# Trzy ramiona, ten sam model i ta sama liczba kroków:
#   B  — sama sieć (bez priorytetu),
#   P0 — priorytet zliczeń n-gramów dodawany do logitów od kroku 0,
#   PA — ten sam priorytet włączany liniowo między 30% a 50% kroków.
# Użycie (z katalogu głównego repozytorium):
#   bash deploy/prior_order/run.sh                 # pełna skala: GPU z ≥ 24 GB, DEVICE=cuda
#   SMOKE=1 DEVICE=mps bash deploy/prior_order/run.sh   # 2-minutowy test lokalny
# Zmienne: CORPUS (plik bajtów; domyślnie enwik8), DEVICE (cuda | mps | cpu), SEEDS (domyślnie "0 1 2").
set -e
cd "$(dirname "$0")/../.."
PY=${PY:-.venv/bin/python}
CORPUS=${CORPUS:-data/dl_enwik8/enwik8}
DEVICE=${DEVICE:-cuda}
SEEDS=${SEEDS:-"0 1 2"}
if [ -n "$SMOKE" ]; then D=64; L=2; H=4; STEPS=150; BS=32; LR0=0.004; LRA=0.008; SEEDS="0"; TAG=smoke
else D=512; L=8; H=8; STEPS=30000; BS=64; LR0=0.001; LRA=0.002; TAG=full; fi
A=$((STEPS*30/100)); B=$((STEPS*50/100))
E="--corpus $CORPUS --device $DEVICE --d $D --layers $L --heads $H --bs $BS --steps $STEPS --eval_every $((STEPS/6)) --novel 0 --timeout_s 172800"
for s in $SEEDS; do
  $PY scripts/lm.py --name esc_${TAG}_B_s$s  --seed $s --lr $LRA $E | tail -1
  $PY scripts/lm.py --name esc_${TAG}_P0_s$s --seed $s --lr $LR0 $E --ngram_orders 2,3,4,6 --tables counts | tail -1
  $PY scripts/lm.py --name esc_${TAG}_PA_s$s --seed $s --lr $LRA $E --ngram_orders 2,3,4,6 --tables counts --prior_ramp $A,$B | tail -1
done
$PY - <<PYEOF
import json, glob, statistics as st
for arm in ("B", "P0", "PA"):
    v = [json.load(open(f))["final_val_bpb"] for f in sorted(glob.glob("logs/esc_${TAG}_%s_s*.json" % arm))]
    print(arm, v, round(st.mean(v), 4) if v else None)
PYEOF
