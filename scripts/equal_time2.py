"""Iteracja 51: wsad dla baseline'u i dla przepisu przy RÓWNYM czasie treningu (nieobciążona maszyna, biegi sekwencyjne).
Sonda czasu kroku (750 kroków) → liczba kroków z zapasem 3% → strojenie lr z domknięciem. Wynik: logs/iter51_plan.json,
logs/m51_<wariant>_bracket.json; czas każdego biegu jest w jego pliku (curve[-1].t_train_s).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUDGET_S, SAFETY = 103.9, 0.97
E = ["--corpus", "data/dl_enwik8/enwik8"]
R = [*E, "--opt", "muon", "--muon_lr", "0.04", "--ngram_orders", "2,3,4,6", "--layers", "1"]
VARIANTS = {"base_bs32": (E, ["--bs", "32"], "0.008"), "base_bs128": (E, ["--bs", "128"], "0.008"), "base_bs256": (E, ["--bs", "256"], "0.008"),
            "rec_bs512": (R, ["--bs", "512"], "0.032"), "rec_bs1024": (R, ["--bs", "1024"], "0.032")}
py = sys.executable
plan = {}
for v, (base, extra, lr0) in VARIANTS.items():
    name = f"m51_probe_{v}"
    subprocess.run([py, "scripts/lm.py", "--name", name, *base, *extra, "--steps", "900", "--eval_every", "150", "--lr", lr0, "--novel", "0", "--timeout_s", "1800"], cwd=ROOT, check=True, capture_output=True, text=True)
    j = json.load(open(ROOT / "logs" / f"{name}.json"))
    t = {c["step"]: c["t_train_s"] for c in j["curve"]}
    ms = (t[900] - t[150]) / 750 * 1e3
    steps = int(SAFETY * BUDGET_S * 1e3 / ms) // 10 * 10
    plan[v] = {"ms_na_krok": round(ms, 2), "tokeny_na_s": round(j["cfg"]["bs"] * 128 / ms * 1e3), "kroki": steps, "rss_gib": j["profile"]["peak_rss_gib"], "mps_gib": j["profile"]["mps_driver_gib"]}
    print("SONDA", v, json.dumps(plan[v]), flush=True)
    json.dump(plan, open(ROOT / "logs" / "iter51_plan.json", "w"), indent=1, ensure_ascii=False)
for v, (base, extra, lr0) in VARIANTS.items():
    steps = plan[v]["kroki"]
    ptq = ["--ng_ptq_bits", "4"] if "--ngram_orders" in base else []
    r = subprocess.run([py, "scripts/lr_bracket.py", "--tag", f"m51_{v}", "--start", lr0, "--", *base, *extra, "--steps", str(steps), "--eval_every", str(max(steps // 5, 1)), *ptq, "--timeout_s", "1800"],
                       cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1][:400] if r.stdout.strip() else f"{v}: brak wyniku", flush=True)
