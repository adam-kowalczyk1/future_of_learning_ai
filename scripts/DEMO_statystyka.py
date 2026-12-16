"""EKSPLORACYJNIE (PREREG, Dopisek 3 do Iteracji 124): sukces całego robota po 0, 10, 50, 100, 250, 500 i 1000 interakcjach, 24 ziarna E23.
Model ruchu tylko z pchnięć, które zmieściły się w pierwszych e interakcjach; oczy V1 i samokalibracja jak w ramieniu „V1”; światy i zadania jak w komórce D (8 światów × 3). 0 = ruchy losowe.
  python scripts/DEMO_statystyka.py -P 5 → logs/DEMO/statystyka.json"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E23_bieg as B  # noqa: E402
from E21 import *  # noqa: E402,F401,F403
from E17_4_analiza import ci  # noqa: E402

ETAPY, WY, G, P, V = (0, 10, 50, 100, 250, 500, 1000), Path("logs/DEMO/statystyka"), B.G, B.P, B.V


def pchniec(seed, e):
    """Ile pchnięć życia „S3 z” mieści się w pierwszych e interakcjach (10 spojrzeń na wzorzec i 10 przed każdą serią też kosztuje)."""
    ile, z, n, b = B.BUDZET - B.K_DIAG - B.SPOJRZEN, B.SPOJRZEN, 0, 0
    while z < ile:
        L = min(int(np.random.default_rng([seed, 250, 3, b]).integers(25, 56)), ile - z - B.SPOJRZEN); z += B.SPOJRZEN
        if L < 1:
            break
        n += int(np.clip(e - z, 0, L)); z += L; b += 1
    return n


def jednostka(seed):
    f = WY / f"s{seed}.json"
    if f.exists():
        return f.name
    import pickle
    torch.set_num_threads(1); t0, tlo, d, q = time.time(), V.puste(B.KAM, seed), np.load(B.plik(seed, "S3 z")), pickle.load(open(B.plik(seed, "S3 z", "pkl"), "rb")); wz = B.SK_.Wzorzec(V.kamera(V.PR, B.KAM, None, seed, droga=0.85), B.KAM, V.swiat(np.zeros(6), 1)[0]); R, stary = [], P.planuj
    assert pchniec(seed, 1000) == len(d["X"]), (pchniec(seed, 1000), len(d["X"]))
    for e in ETAPY:
        k = pchniec(seed, e); X, Y = d["X"][:k], d["Y"][:k]
        m = q["mod"] if e == 1000 else B.ucz_create(X, Y).mod if k >= G.T0 else None
        if m is None and k >= 4:
            m = G.Osie(0); m.ucz(G.Przeszlosc(X, Y))
        if m is None:
            P.planuj = lambda model, w, cel, st, rng, H: (np.concatenate([P._osiagalne(w, st, rng, 64)[:, None], P.losowe(rng, (64, H - 1))], 1), rng.random(64))
        try:
            for j in range(8):
                w, kl, rob, _ = B.robot(seed, "V1", {}, None, tlo, "D", j, {"S3 z": m or q["mod"]}, wz)
                R += [dict(etap=e, pchniec_w_nauce=k, osi=0 if m is None else m.K, **B.proba("V1", "D", seed, j, iz, w, kl, rob)) for iz in range(3)]
        finally:
            P.planuj = stary
    st = json.loads(B.plik(seed, "proby_D_V1", "json").read_text())["wyniki"]; nowe = [r for r in R if r["etap"] == 1000]
    assert [(r["sukces"], r["pchniec"]) for r in st] == [(r["sukces"], r["pchniec"]) for r in nowe], "etap 1000 nie odtwarza biegu"
    B.zapisz_json(f, dict(seed=seed, czas_s=time.time() - t0, wyniki=R)); return f.name


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("-P", type=int, default=5); ap.add_argument("--ziarna", default="540-563"); a = ap.parse_args(); z0, z1 = map(int, a.ziarna.split("-")); t0 = time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, range(z0, z1 + 1)), 1):
            print(f"{time.strftime('%H:%M:%S')} etapy {i} {f}, {time.time() - t0:.0f} s", flush=True)
    D = [json.loads(f.read_text())["wyniki"] for f in sorted(WY.glob("s*.json"))]; m = lambda e, co: np.array([np.mean([r[co] for r in w if r["etap"] == e]) for w in D])
    o = dict(etapy=list(ETAPY), ziaren=len(D), prob_na_etap=24 * len(D), **{co: {str(e): ci(m(e, co)) for e in ETAPY} for co in ("sukces", "naruszenie", "pchniec", "pchniec_w_nauce", "osi")}, wobec_1000={str(e): ci(m(1000, "sukces") - m(e, "sukces")) for e in ETAPY[:-1]}, wobec_0={str(e): ci(m(e, "sukces") - m(0, "sukces")) for e in ETAPY[1:]})
    Path("logs/DEMO/statystyka.json").write_text(json.dumps(o, indent=1, ensure_ascii=False)); print(json.dumps(o["sukces"]), json.dumps(o["wobec_1000"]))
