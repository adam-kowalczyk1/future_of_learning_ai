#!/bin/bash
# Iteracja 20: Muon vs AdamW na enwik8 (fp96, 2000 kroków). Faza 1: dobór lr (seed 0), faza 2: najlepsze lr × seedy 1, 2.
cd "$(dirname "$0")/.." || exit 1
r() { .venv/bin/python scripts/lm.py "$@" --corpus data/dl_enwik8/enwik8; }
r --name m20_adamw_lr1e-3_s0 --seed 0 --lr 1e-3
[ -f logs/m20_adamw_lr2e-3_s0.json ] || cp logs/e8_fp96_s0.json logs/m20_adamw_lr2e-3_s0.json   # ten sam bieg co w Iteracji 13
r --name m20_adamw_lr4e-3_s0 --seed 0 --lr 4e-3
for ml in 0.01 0.02 0.04; do r --name m20_muon_lr${ml}_s0 --seed 0 --opt muon --muon_lr $ml; done
best() { .venv/bin/python - "$1" <<'PY'
import glob, json, sys
runs = [(json.load(open(f))["final_val_bpb"], f) for f in glob.glob(f"logs/m20_{sys.argv[1]}_lr*_s0.json")]
print(min(runs)[1].split("_lr")[1].split("_s0")[0])
PY
}
BA=$(best adamw); BM=$(best muon); echo "NAJLEPSZE LR: adamw $BA, muon $BM"
for s in 1 2; do
  if [ "$BA" = "2e-3" ]; then cp logs/e8_fp96_s$s.json logs/m20_adamw_lr2e-3_s$s.json; else r --name m20_adamw_lr${BA}_s$s --seed $s --lr $BA; fi
  r --name m20_muon_lr${BM}_s$s --seed $s --opt muon --muon_lr $BM
done
