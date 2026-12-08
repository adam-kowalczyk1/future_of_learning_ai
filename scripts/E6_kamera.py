"""E6 — dokładka pod kamerę (TYLKO symulacja): te same wyuczone sieci z biegu głównego (bez ponownego uczenia) ocenione
przy innych parametrach kamery. Siatka główna — InnoMaker OV9281 USB (kamera docelowa): klatka co 2 kroki jak w biegu,
opóźnienie klatki LAT ∈ {2, 4, 6, 8} kroków (20–80 ms). Obok — Intel RealSense D415 (zapasowa): klatka co 3 kroki
(ok. 33 Hz), LAT ∈ {2, 6, 10, 13}. Klasyka dostaje te same parametry (zna rytm kamery i znaczniki czasu). JEDEN zachowuje
rytm z treningu (budżet obliczeń z biegu głównego). W punkcie biegu (FR = 2, LAT = 2) wynik musi być identyczny z plikiem
biegu głównego — skrypt to sprawdza.
Użycie: E6_kamera.py --body C2 --learner DWIE --seed 0 --fr 2 --lat 6   → logs/E6/kamera_C2_DWIE_s0_FR2_LAT6.json
Klatka co 3 kroki wymaga w scripts/E6.py wyboru najbliższej klatki klipu i bufora startowego na wielokrotnościach FR."""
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
SIATKI = {"OV9281": (2, (2, 4, 6, 8)), "D415": (3, (2, 6, 10, 13))}  # kamera → (FR, opóźnienia klatki w krokach)


def J_moving(oceny):
    v = [x for k, x in oceny.items() if k.endswith("_moving") and "obrot" not in k]
    return sum(v) / len(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--body", default="C1")
    ap.add_argument("--learner", default="DWIE")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fr", type=int, default=2)
    ap.add_argument("--lat", type=int, default=2)
    a = ap.parse_args()
    torch.set_num_threads(1)
    f = E6.OUT / f"kamera_{a.body}_{a.learner}_s{a.seed}_FR{a.fr}_LAT{a.lat}.json"
    if f.exists():
        return
    t0 = time.perf_counter()
    stem = f"E6_{a.body}_{a.learner}_s{a.seed}"
    body = E6.E5b.body_of(a.body, a.seed)
    ex = E6.executor(body)
    learned = a.learner in E6.LEARNED
    if learned:  # budowa przy parametrach treningu (rytm JEDEN liczony z FR = 2), wagi z biegu głównego
        L = E6.make(a.learner, body, a.seed)
        L.load_state_dict(torch.load(E6.OUT / f"{stem}.pt"))
    E6.FR, E6.LAT = a.fr, a.lat
    if not learned:  # klasyka zna rytm kamery
        L = E6.make(a.learner, body, a.seed)
    oceny = E6.eval_set(L, body, ex, extra=False)
    if (a.fr, a.lat) == (2, 2):  # punkt biegu głównego: te same liczby co w jego pliku
        ref = json.load(open(E6.OUT / f"{stem}.json"))["oceny"]
        diff = {k: (v, ref[k]) for k, v in oceny.items() if v != ref[k]}
        assert not diff, f"{stem}: dokładka w punkcie biegu różni się od biegu głównego: {diff}"
    json.dump({"learner": a.learner, "body": a.body, "seed": a.seed, "FR": a.fr, "LAT": a.lat, "oceny": oceny,
               "czas_s": round(time.perf_counter() - t0, 1)}, open(f, "w"), indent=1)
    print(f.stem, round(J_moving(oceny), 5), round(time.perf_counter() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
