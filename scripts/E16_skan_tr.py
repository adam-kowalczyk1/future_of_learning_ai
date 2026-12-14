"""E16: skan światów TRENINGOWYCH (nie testowych): dla kandydatów zmian — błąd sondy na starcie (po zmianie, przed nauką) wobec świata wyjściowego i poprawa po 300 pchnięciach losowych z nauką.
Cel: ustalić, które zmiany treningowe dają modelowi czego się uczyć (etykieta wartości doświadczenia ma sens tylko wtedy). Ziarna 200, 201 (treningowe), oba klocki. Zapis logs/E16/skan_tr.json."""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15  # noqa: E402
import E16  # noqa: E402

KAND = {"tarcie0.2": ("tarcie", 0.2), "tarcie0.3": ("tarcie", 0.3), "tarcie1.8": ("tarcie", 1.8), "masa4": ("masa", 4.0), "masa8": ("masa", 8.0), "rozmiar0.6": ("rozmiar", 0.6), "rozmiar0.7": ("rozmiar", 0.7),
        "rozmiar1.5": ("rozmiar", 1.5), "stol5": ("stol", 5.0), "stol8": ("stol", 8.0), "stol12": ("stol", 12.0), "bazowy": ("tarcie", 1.0)}


def _s(a):
    torch.set_num_threads(1)
    nm, b, s = a
    r_, v = KAND[nm]
    E15.ZMIANY["sk_" + nm] = E16.spec(r_, v, "x")
    M = E16.baza(b, s)
    w, k = E15.swiat(b, s, "sk_" + nm, 5)
    Xs, Ys = E16.sonda(w, k, np.random.default_rng([s, 94]), 60)
    e0 = E16.blad_sondy(M, Xs, Ys)
    r, M, _ = E16.adaptuj(M, b, s, "sk_" + nm, "cel", 7, oceny=(0, 300), stare=False)
    e1 = E16.blad_sondy(M, Xs, Ys)
    return nm, b, s, e0, e1, r["krzywa"]["0"]["sukces"], r["krzywa"]["300"]["sukces"]


if __name__ == "__main__":
    zad = [(nm, b, s) for nm in KAND for b in ("KW", "PR") for s in (200, 201)]
    with Pool(10) as p:
        w = p.map(_s, zad)
    out = {}
    for nm in KAND:
        x = [q for q in w if q[0] == nm]
        out[nm] = dict(blad_sondy_start=float(np.mean([q[3] for q in x])), blad_sondy_po_300=float(np.mean([q[4] for q in x])), sukces_0=float(np.mean([q[5] for q in x])), sukces_300=float(np.mean([q[6] for q in x])))
        print(nm, {k: round(v, 3) for k, v in out[nm].items()}, flush=True)
    Path("logs/E16/skan_tr.json").write_text(json.dumps(out, indent=1))
