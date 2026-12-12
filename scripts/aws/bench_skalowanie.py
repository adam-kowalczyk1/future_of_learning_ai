"""E14 na wynajętej maszynie: pomiar skalowania przy 1, 4 i 8 komórkach liczonych naraz (każda komórka osobnym procesem).
Komórka pomiarowa = ramię A, pula wszystkich praw, budżet 1/10 pełnego (24 tys. ruchów, 800 kroków) — tak samo jak w biegu głównym
ma rundę losową, 4 rundy własnych gier i ocenę. Co 5 s zapis: procesor (%), pamięć RAM (GB), karta (%), pamięć karty (GB).
Wynik: logs/E14/aws_bench.json — czas komórki i przepustowość (komórek na godzinę) przy każdej równoległości.
  python scripts/aws/bench_skalowanie.py [--rownolegle 1 4 8] [--ruchow 24000 --kroki 800]"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import psutil

KORZEN = Path(__file__).resolve().parents[2]


def karta():
    try:
        o = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout
        u, m = o.strip().splitlines()[0].split(",")
        return float(u), float(m) / 1024
    except Exception:
        return None, None


def pomiar(k, ruchow, kroki):
    procesy, t0 = [], time.time()
    for s in range(k):
        procesy.append(subprocess.Popen([sys.executable, "scripts/E14.py", "bieg", "--ramie", "A", "--N", "0", "--seed", str(900 + s), "--rot", "2",
                                         "--ruchow", str(ruchow), "--kroki", str(kroki)], cwd=KORZEN, stdout=open(KORZEN / f"logs/E14/bench_k{k}_{s}.out", "w"), stderr=subprocess.STDOUT,
                                        env=dict(os.environ, OMP_NUM_THREADS=str(max(1, psutil.cpu_count() // k // 2)))))
    probki = []
    while any(p.poll() is None for p in procesy):
        u, m = karta()
        probki.append(dict(t=round(time.time() - t0), cpu=psutil.cpu_percent(interval=None), ram_gb=psutil.virtual_memory().used / 2 ** 30, gpu=u, vram_gb=m))
        time.sleep(5)
    s = time.time() - t0
    ok = sum(p.returncode == 0 for p in procesy)
    sr = lambda c: float(sum(p[c] for p in probki if p[c] is not None) / max(1, sum(p[c] is not None for p in probki)))
    mx = lambda c: max((p[c] for p in probki if p[c] is not None), default=None)
    return dict(rownolegle=k, udanych=ok, sekund=s, komorek_na_godzine=3600 * ok / s, cpu_sr=sr("cpu"), ram_gb_max=mx("ram_gb"), gpu_sr=sr("gpu") if mx("gpu") is not None else None,
                vram_gb_max=mx("vram_gb"), probki=probki)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rownolegle", type=int, nargs="+", default=[1, 4, 8])
    ap.add_argument("--ruchow", type=int, default=24000)
    ap.add_argument("--kroki", type=int, default=800)
    a = ap.parse_args()
    psutil.cpu_percent(interval=None)
    wyn = dict(maszyna=dict(rdzeni=psutil.cpu_count(), ram_gb=psutil.virtual_memory().total / 2 ** 30, karta=subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.strip() if karta()[0] is not None else None),
               budzet_komorki=dict(ruchow=a.ruchow, kroki=a.kroki, czesc_pelnej=a.ruchow / 240000), pomiary=[])
    for k in a.rownolegle:
        for f in (KORZEN / "logs/E14").glob(f"r2_A_N0_s9[0-9][0-9]_b{a.ruchow // 1000}k.*"):
            f.unlink()  # pomiar ma liczyć od zera, nie wczytywać gotowych wyników
        r = pomiar(k, a.ruchow, a.kroki)
        wyn["pomiary"].append(r)
        print({q: (round(v, 2) if isinstance(v, float) else v) for q, v in r.items() if q != "probki"}, flush=True)
        (KORZEN / "logs/E14/aws_bench.json").write_text(json.dumps(wyn, indent=1))
