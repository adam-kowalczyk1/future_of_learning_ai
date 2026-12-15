"""Przegląd wszystkich zapisanych przejść pchania (E9–E19) kontrolą src/sim/kontrola_danych.py. Nic nie zmienia. → logs/audyt_danych.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.sim.kontrola_danych import STOL_PRZEKATNA, sprawdz  # noqa: E402

SK = np.array([0.05, 0.02, 0.3])
ZB = {  # nazwa: (wzorzec, pary (X, Y), czy Y w jednostkach SK)
    "E9 nauka": ("logs/E9/dane_main_*.npz", [("X", "Y")], True), "E10 nauka": ("logs/E10/dane_*.npz", [("X", "Y")], True), "modele bazowe E16/E17 (stary świat)": ("logs/E16/baza/*.pt", None, True),
    "E17 sondy stół 14°": ("logs/E17/sondy/*_e171_stol14.npz", [("nX", "nY"), ("zX", "zY")], False), "E17 sondy stół 7°": ("logs/E17/sondy/*_e171_stol7.npz", [("nX", "nY"), ("zX", "zY")], False), "E17 sondy stół 10°": ("logs/E17/sondy/*_t_stol.npz", [("nX", "nY"), ("zX", "zY")], False),
    "E17 sondy tarcie ×3": ("logs/E17/sondy/*_e171_tarcie3.npz", [("nX", "nY"), ("zX", "zY")], False), "E17 sondy napęd 0,7": ("logs/E17/sondy/*_e171_naped07.npz", [("nX", "nY"), ("zX", "zY")], False), "E17 sondy rozmiar 0,7": ("logs/E17/sondy/*_e171_rozmiar07.npz", [("nX", "nY"), ("zX", "zY")], False), "E17 sondy inny klocek": ("logs/E17/sondy/*_klocek.npz", [("nX", "nY"), ("zX", "zY")], False),
    "E17-3 nauka stół, pierwotne": ("logs/E17/e173/dane/*_stol.npz", [("X", "Y")], True), "E17-3 nauka stół, ograniczone": ("logs/E17/e173/dane_ogr/*_stol.npz", [("X", "Y")], True), "E17-3 nauka stary świat": ("logs/E17/e173/dane_ogr/*_stary.npz", [("X", "Y")], True),
    "E17-4 dzieciństwo": ("logs/E17/e174/dane/*_strumien_*.npz", [("X", "Y")], False), "E17-4 ocena 0–14°": ("logs/E17/e174/dane/*_ocena_[0-9].npz", [("X", "Y")], False), "E17-4 ocena 10–14°": ("logs/E17/e174/dane/*_ocena_1[0-4].npz", [("X", "Y")], False), "E17-4 ocena 16°": ("logs/E17/e174/dane/*_ocena_16.npz", [("X", "Y")], False),
    "E17-4 inne obiekty": ("logs/E17/e174/dane/*_obiekt_*.npz", [("X", "Y")], False), "E18-0": ("logs/E18/pelny/dane/*.npz", [("X", "Y")], False), "E19 dane odniesienia": ("logs/E19/bogaty/*.npz", [("X", "Y")], False)}
out = {}
for nm, (wz, pary, sk) in ZB.items():
    X, Y, zle, n = [], [], 0, 0
    for f in sorted(glob.glob(wz)):
        if pary is None:
            import torch
            z = torch.load(f, weights_only=False)
            q = [(np.asarray(z["X"]), np.asarray(z["Y"]))]
        else:
            with np.load(f) as z:
                q = [(z[a], z[b]) for a, b in pary if a in z.files]
        for x, y in q:
            y = y * SK if sk else y
            n += 1; zle += bool([u for u in sprawdz(x, y) if "powtórzonych" not in u]); X.append(x); Y.append(y)
    if not X:
        continue
    X, Y = np.concatenate(X), np.concatenate(Y)
    r = np.hypot(Y[:, 0], Y[:, 1])
    out[nm] = dict(zbiory=n, zbiory_z_naruszeniem=zle, przejscia=len(Y), maks_przesuniecie_m=float(r.max()), odsetek_ponad_przekatna_stolu=float((r > STOL_PRZEKATNA).mean()), naruszenia=sprawdz(X, Y))
    print(f"{nm:38s} zbiorów {n:4d} z naruszeniem {zle:4d} | przejść {len(Y):7d} | maks {r.max():7.2f} m | ponad stół {100 * (r > STOL_PRZEKATNA).mean():.2f}%")
Path("logs/audyt_danych.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
