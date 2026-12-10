"""R4b, rozpoznanie techniczne 4 (bez uczniów; ziarno strojenia 90): czy przy stole pochylonym o 10° klocek W SPOCZYNKU zjeżdża.

Pomiar: prawdziwy stan klocka przed i po ruchu ramienia BEZ dotykania klocka (ruch-pytanie „pusty”, ok. 2 s symulacji) — raz zaraz po
ustawieniu klocka, raz po prawdziwym pchnięciu (tarcie takie, jakie zostawiło ostatnie pchnięcie; w łacie szumu bywa bardzo niskie).
Wynik: logs/R4b/rozpoznanie4.json. Dla porównania ten sam pomiar na stole poziomym („brak”).
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("E9", ROOT / "scripts" / "E9.py")
E9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E9)
from src.sim import pchanie as P  # noqa: E402
from src.sim import pchanie_ukryte as U  # noqa: E402

N = 40
ZM = [("poziomy", dict(przyczyna="brak"))] + [(f"10 st. os {o} znak {'+' if z > 0 else '-'}", dict(przyczyna="stol", deg=10.0 * z, os=o)) for o in ("x", "y") for z in (1, -1)]


def dryf(w):
    a = w.stan()
    r = w.pytanie_pusty()
    b = w.stan()
    if not r["wykonane"]:
        return None
    return 1e3 * float(np.linalg.norm(b[:2] - a[:2])), float(np.degrees(abs((b[2] - a[2] + np.pi) % (2 * np.pi) - np.pi))), bool(P.w_prostokacie(a[:2], P.LATA)), bool(w.lezy())


def opis(v):
    if not v:
        return dict(n=0)
    mm, deg = np.array([x[0] for x in v]), np.array([x[1] for x in v])
    return dict(n=len(v), mm_max=float(mm.max()), mm_q90=float(np.quantile(mm, 0.9)), mm_mediana=float(np.median(mm)), deg_max=float(deg.max()), ponad_1mm=float((mm > 1).mean()),
                ponad_5mm=float((mm > 5).mean()), spadl_ze_stolu=float(np.mean([not x[3] for x in v])))


wyn = {}
for body, k in E9.BODIES.items():
    wyn[body] = {}
    for i, (nazwa, z) in enumerate(ZM):
        w, rng = U.Ukryty(k, seed=[90, 40 + i], zmiany=[z], lata=True), np.random.default_rng([90, 41 + i])
        po_ust, po_pch = [], []
        for _ in range(N):
            w.reset()
            d = dryf(w)
            if d:
                po_ust.append(d)
            w.reset()
            c = E9.kandydaci(w, w.obs(), rng)
            if c is None:
                continue
            j = int(rng.integers(len(c[0])))
            r = w.pchnij(c[0][j], c[1][j], c[2][j])
            if r["wykonane"] and not r["poza"]:
                d = dryf(w)
                if d:
                    po_pch.append(d)
        wyn[body][nazwa] = dict(po_ustawieniu=opis(po_ust), po_pchnieciu=opis(po_pch), po_pchnieciu_w_lacie=opis([x for x in po_pch if x[2]]), po_pchnieciu_poza_lata=opis([x for x in po_pch if not x[2]]))
        o = wyn[body][nazwa]
        print(body, nazwa, "| po ustawieniu: max", round(o["po_ustawieniu"].get("mm_max", -1), 2), "mm | po pchnięciu poza łatą: n", o["po_pchnieciu_poza_lata"]["n"], "max", round(o["po_pchnieciu_poza_lata"].get("mm_max", -1), 2),
              "mm | w łacie: n", o["po_pchnieciu_w_lacie"]["n"], "max", round(o["po_pchnieciu_w_lacie"].get("mm_max", -1), 2), "mm", flush=True)
(ROOT / "logs/R4b/rozpoznanie4.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
