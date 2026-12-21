"""Kolejka biegów, 4 naraz: python kolejka.py PLIK.json  (lista [katalog, robot, wariant, okresy, ziarno, hp]); ukończone pomija."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parents[2]


def bieg(z):
    kat, s, w, ok, zi, hp = z; (R / kat).mkdir(parents=True, exist_ok=True); env = {**os.environ, "OMP_NUM_THREADS": "1", "E30_ZIARNO": str(zi), "E30_HP": json.dumps(hp)}
    with open(R / kat / f"s{s}_{w}.log", "a") as L:
        k = subprocess.run([str(R / ".venv/bin/python"), "-W", "ignore", str(R / "experiments/E30/e30.py"), str(s), w, kat, str(ok)], env=env, stdout=L, stderr=L, cwd=R).returncode
    print("BŁĄD" if k else "ok", *z[:4], flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as ex:
        list(ex.map(bieg, json.load(open(sys.argv[1]))))
    print("KONIEC", flush=True)
