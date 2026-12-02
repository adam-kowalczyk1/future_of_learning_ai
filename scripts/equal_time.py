"""Iteracja 50: warianty kroku przy RÓWNYM czasie treningu (uruchamiać na nieobciążonej maszynie, sekwencyjnie).
Dla każdego wariantu: sonda czasu kroku → liczba kroków mieszcząca się w budżecie → strojenie lr z domknięciem (lr_bracket).
Wynik: logs/iter50_plan.json (czasy kroku, liczby kroków) + logs/n50_<wariant>_bracket.json.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUDGET_S = 103.9
BASE = ["--corpus", "data/dl_enwik8/enwik8", "--opt", "muon", "--muon_lr", "0.04", "--ngram_orders", "2,3,4,6", "--layers", "1"]
VARIANTS = {"W128": ["--bs", "128"], "W256": ["--bs", "256"], "R15": ["--ngram_rows_log2", "15"], "R14": ["--ngram_rows_log2", "14"],
            "W128R15": ["--bs", "128", "--ngram_rows_log2", "15"]}
py = sys.executable


def lm(name, extra):
    subprocess.run([py, "scripts/lm.py", "--name", name, *BASE, *extra], cwd=ROOT, check=True, capture_output=True, text=True)
    return json.load(open(ROOT / "logs" / f"{name}.json"))


# weryfikacja czasu punktu wyjścia (Iteracja 45): 3300 kroków, wsad 64, lr 0,032, seed 0
j = lm("n50_check_L1d96_3300", ["--steps", "3300", "--eval_every", "550", "--lr", "0.032", "--seed", "0", "--novel", "0"])
plan = {"weryfikacja_iter45": {"t_train_s": j["curve"][-1]["t_train_s"], "val_bpb": j["final_val_bpb"]}, "warianty": {}}
print("WERYFIKACJA", json.dumps(plan["weryfikacja_iter45"]), flush=True)
for v, extra in VARIANTS.items():
    j = lm(f"n50_probe_{v}", [*extra, "--steps", "600", "--eval_every", "150", "--lr", "0.032", "--novel", "0"])
    t = {c["step"]: c["t_train_s"] for c in j["curve"]}
    ms = (t[600] - t[150]) / 450 * 1e3
    steps = int(BUDGET_S * 1e3 / ms) // 10 * 10
    plan["warianty"][v] = {"ms_na_krok": round(ms, 2), "tokeny_na_s": round(j["cfg"]["bs"] * 128 / ms * 1e3), "kroki": steps, "rss_gib": j["profile"]["peak_rss_gib"], "mps_gib": j["profile"]["mps_driver_gib"]}
    print("SONDA", v, json.dumps(plan["warianty"][v]), flush=True)
    json.dump(plan, open(ROOT / "logs" / "iter50_plan.json", "w"), indent=1, ensure_ascii=False)
for v, extra in VARIANTS.items():
    steps = plan["warianty"][v]["kroki"]
    r = subprocess.run([py, "scripts/lr_bracket.py", "--tag", f"n50_{v}", "--start", "0.032", "--", *BASE, *extra, "--steps", str(steps), "--eval_every", str(steps // 5), "--ng_ptq_bits", "4",
                        "--timeout_s", "1800"], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1][:400] if r.stdout.strip() else f"{v}: brak wyniku", flush=True)
