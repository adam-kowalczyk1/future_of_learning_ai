"""E6 — dokładka D415 (TYLKO symulacja): te same wyuczone sieci z biegu głównego (bez ponownego uczenia) ocenione przy
parametrach bliższych kamerze Intel RealSense D415: klatka co FR = 3 kroki (ok. 33 Hz zamiast 50) i opóźnienie klatki
LAT ∈ {3, 6, 9, 12} kroków (30–120 ms zamiast 20 ms). Klasyka dostaje te same parametry (zna rytm kamery i znaczniki czasu).
JEDEN zachowuje rytm z treningu (budżet obliczeń z biegu głównego).
Użycie: E6_d415.py --body C2 --learner DWIE --seed 0 --lat 6   → logs/E6/d415_C2_DWIE_s0_FR3_LAT6.json
Wymaga w scripts/E6.py wyboru najbliższej klatki klipu (klatki co FR nie trafiają w odstęp 100 ms) — poprawka po biegu głównym."""
import argparse
import importlib.util
import json
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


E6 = _load("E6")
FR_D415, LATS = 3, (3, 6, 9, 12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--body", default="C1")
    ap.add_argument("--learner", default="DWIE")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lat", type=int, default=6)
    ap.add_argument("--fr", type=int, default=FR_D415)
    a = ap.parse_args()
    torch.set_num_threads(1)
    f = E6.OUT / f"d415_{a.body}_{a.learner}_s{a.seed}_FR{a.fr}_LAT{a.lat}.json"
    if f.exists():
        return
    t0 = time.perf_counter()
    body = E6.E5b.body_of(a.body, a.seed)
    ex = E6.executor(body)
    learned = a.learner in E6.LEARNED
    if learned:  # budowa przy parametrach treningu (rytm JEDEN liczony z FR = 2), wagi z biegu głównego
        L = E6.make(a.learner, body, a.seed)
        L.load_state_dict(torch.load(E6.OUT / f"E6_{a.body}_{a.learner}_s{a.seed}.pt"))
    E6.FR, E6.LAT = a.fr, a.lat
    if not learned:  # klasyka zna rytm kamery
        L = E6.make(a.learner, body, a.seed)
    out = {"learner": a.learner, "body": a.body, "seed": a.seed, "FR": a.fr, "LAT": a.lat,
           "oceny": E6.eval_set(L, body, ex, extra=False), "czas_s": None}
    out["czas_s"] = round(time.perf_counter() - t0, 1)
    json.dump(out, open(f, "w"), indent=1)
    print(f.stem, round(sum(v for k, v in out["oceny"].items() if k.endswith("_moving") and "obrot" not in k)
                        / sum(1 for k in out["oceny"] if k.endswith("_moving") and "obrot" not in k), 5), out["czas_s"], flush=True)


if __name__ == "__main__":
    main()
