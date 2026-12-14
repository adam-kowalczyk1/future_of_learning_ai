"""E16: pracownik biegu głównego (jednostki testowe klocek × ziarno 0–11; zajęcie jednostki plikiem O_EXCL; wznawia składowe). python scripts/E16_praca.py --tag main"""
import argparse
import os
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E16  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="main")
    ap.add_argument("--ziarna", type=int, nargs="+", default=list(range(12)))
    a = ap.parse_args()
    torch.set_num_threads(1)
    d = E16.OUT / a.tag
    d.mkdir(parents=True, exist_ok=True)
    for s in a.ziarna:
        for b in ("KW", "PR"):
            plik = d / f"{b}_s{s}.json"
            if plik.exists() and '"koniec"' in plik.read_text():
                continue
            try:
                os.close(os.open(d / f"{b}_s{s}.claim", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            except FileExistsError:
                continue
            print(f"jednostka {b} s{s} start", flush=True)
            E16.jednostka(b, s, a.tag)
            print(f"jednostka {b} s{s} koniec", flush=True)
