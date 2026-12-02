"""Uczciwe strojenie tempa uczenia: podwajaj lr od wartości startowej, dopóki val bpb się poprawia (maks. `--max_doublings`),
tak żeby optimum NIE leżało na krawędzi siatki; potem uruchom dodatkowe seedy przy najlepszym lr.

Rodzina = stałe argumenty scripts/lm.py; strojony jest `lr` (AdamW) albo `muon_lr` (Muon).
Przykład: .venv/bin/python scripts/lr_bracket.py --tag a21_fp96 --start 4e-3 --known 1e-3:2.7978,2e-3:2.4651 -- --corpus data/dl_enwik8/enwik8
Wynik: logs/<tag>_bracket.json + pojedyncze logs/<tag>_lr<lr>_s<seed>.json.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--param", default="lr", choices=["lr", "muon_lr", "table_lr_mult", "flip_frac"], help="strojony parametr scripts/lm.py (bez myślników)")
ap.add_argument("--start", type=float, required=True)
ap.add_argument("--known", default="", help="już zmierzone punkty seed 0: lr:bpb,lr:bpb (nie są powtarzane)")
ap.add_argument("--max_doublings", type=int, default=4)
ap.add_argument("--seeds", type=int, default=3)
ap.add_argument("--fixed_trunk_lr", type=float, default=0.0, help="> 0: lr pnia (wszystko poza tablicami) stałe; strojone jest tylko lr tablic (przez --trunk_lr_mult)")
ap.add_argument("rest", nargs=argparse.REMAINDER, help="po `--`: stałe argumenty scripts/lm.py")
a = ap.parse_args()
rest = a.rest[1:] if a.rest[:1] == ["--"] else a.rest


def run(lr: float, seed: int) -> float:
    name = f"{a.tag}_lr{lr:g}_s{seed}"
    out = ROOT / "logs" / f"{name}.json"
    if not out.exists():
        extra = ["--trunk_lr_mult", f"{a.fixed_trunk_lr / lr:g}"] if a.fixed_trunk_lr else []
        r = subprocess.run([sys.executable, "scripts/lm.py", "--name", name, "--seed", str(seed), "--" + a.param, f"{lr:g}", *extra, *rest], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:  # rozbieżność (strata nieskończona) albo limit czasu: traktuj jako porażkę tego lr
            print(f"{name}: NIEUDANY ({r.stderr.strip().splitlines()[-1][:120] if r.stderr.strip() else 'kod ' + str(r.returncode)})", flush=True)
            return float("inf")
    bpb = json.load(open(out))["final_val_bpb"]
    print(f"{name}: val_bpb {bpb}", flush=True)
    return bpb


pts = {float(k): float(v) for k, v in (kv.split(":") for kv in a.known.split(",") if kv)}
lr = a.start
for _ in range(a.max_doublings + 1):
    if lr not in pts:
        pts[lr] = run(lr, 0)
    best = min(pts, key=pts.get)
    if best < lr:  # ostatnie podwojenie pogorszyło wynik: optimum jest w środku siatki
        break
    lr *= 2
best = min(pts, key=pts.get)
bracketed = best != max(pts) and best != min(pts)
seeds = [pts[best]] + [run(best, s) for s in range(1, a.seeds)]
res = {"tag": a.tag, "param": a.param, "points_seed0": {f"{k:g}": v for k, v in sorted(pts.items())}, "best": best, "bracketed": bracketed, "best_seeds": seeds, "rest": rest}
json.dump(res, open(ROOT / "logs" / f"{a.tag}_bracket.json", "w"), indent=1)
print("WYNIK", json.dumps(res), flush=True)
