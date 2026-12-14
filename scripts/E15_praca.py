"""E15: pracownik biegu głównego. Pobiera kolejne jednostki (klocek, ziarno) z kolejki zrównoważonej (ziarna 0–11, klocki na przemian), zajmuje je plikiem
(O_EXCL), liczy do końca; nowych jednostek nie zaczyna po `--do` (czas lokalny HH:MM, dziś/jutro wg `--data`). Wznawia po przerwaniu (składowe zapisane).
  python scripts/E15_praca.py --tag main --do "2026-12-14 06:10" """
import argparse
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="main")
    ap.add_argument("--do", required=True, help="po tej chwili (czas lokalny) nie zaczynaj nowych jednostek")
    ap.add_argument("--ziarna", type=int, nargs="+", default=list(range(12)))
    ap.add_argument("--ciala", nargs="+", default=["KW", "PR"])
    ap.add_argument("--bez_eksploracyjnych", action="store_true", help="pomija D, obrót (replikacja)")
    a = ap.parse_args()
    import torch
    torch.set_num_threads(1)
    d = E15.OUT / a.tag
    d.mkdir(parents=True, exist_ok=True)
    kolej = [(b, s) for s in a.ziarna for b in a.ciala]
    koniec = time.mktime(time.strptime(a.do, "%Y-%m-%d %H:%M"))
    for b, s in kolej:
        if time.time() > koniec:
            print("limit czasu — nie zaczynam nowych jednostek", flush=True)
            break
        plik = d / f"{b}_s{s}.json"
        if plik.exists() and '"koniec"' in plik.read_text():
            continue
        try:
            os.close(os.open(d / f"{b}_s{s}.claim", os.O_CREAT | os.O_EXCL | os.O_WRONLY))  # zajęcie jednostki przez jednego pracownika
        except FileExistsError:
            continue
        print(f"jednostka {b} s{s} start {time.strftime('%H:%M:%S')}", flush=True)
        E15.uruchom(b, s, a.tag, eksploracyjne=not a.bez_eksploracyjnych)
        print(f"jednostka {b} s{s} koniec {time.strftime('%H:%M:%S')}", flush=True)
