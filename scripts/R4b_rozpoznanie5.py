"""R4b, rozpoznanie techniczne 5 (bez uczniów): wersja (b) BEZ łaty szumu — czy przy stole pochylonym o 10° klocek W SPOCZYNKU zjeżdża.

Oba klocki, obie osie pochylenia i oba znaki, 9 miejsc na stole (środek, 4 środki krawędzi i 4 rogi dozwolonego obszaru), 4 obroty klocka.
Pomiar na prawdziwym stanie: (1) zaraz po ustawieniu — przez jeden ruch ramienia bez dotykania klocka (ok. 2 s) i przez pięć takich
ruchów z rzędu (ok. 10 s); (2) po prawdziwym pchnięciu z tego miejsca — przez jeden taki ruch. Dla porównania stół poziomy.
Wynik: logs/R4b/rozpoznanie5.json.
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

x0, x1, y0, y1 = P.STOL
MIEJSCA = {"srodek": ((x0 + x1) / 2, (y0 + y1) / 2), **{f"krawedz {n}": p for n, p in zip("x- x+ y- y+".split(), [(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)])},
           **{f"rog {a}{b}": (x, y) for a, x in (("x-", x0), ("x+", x1)) for b, y in (("y-", y0), ("y+", y1))}}
KATY = (0.0, np.pi / 4, np.pi / 2, 2.0)
ZM = [("poziomy", dict(przyczyna="brak"))] + [(f"10 st. os {o} znak {'+' if z > 0 else '-'}", dict(przyczyna="stol", deg=10.0 * z, os=o)) for o in ("x", "y") for z in (1, -1)]
ruch = lambda a, b: (1e3 * float(np.linalg.norm(b[:2] - a[:2])), float(np.degrees(abs((b[2] - a[2] + np.pi) % (2 * np.pi) - np.pi))))

wyn = {}
for body, k in E9.BODIES.items():
    wyn[body] = {}
    for i, (nazwa, z) in enumerate(ZM):
        w, rng = U.Ukryty(k, seed=[90, 60 + i], zmiany=[z], lata=False), np.random.default_rng([90, 61 + i])
        rek = []
        for miejsce, (x, y) in MIEJSCA.items():
            for th in KATY:
                st = np.array([x, y, th])
                w.reset(st)
                a = w.stan()
                r1 = w.pytanie_pusty()
                b = w.stan()
                for _ in range(4):
                    w.pytanie_pusty()
                c = w.stan()
                e = dict(miejsce=miejsce, kat=float(th), ruch_wykonany=bool(r1["wykonane"]), po_2s=ruch(a, b), po_10s=ruch(a, c))
                w.reset(st)
                kand = E9.kandydaci(w, w.obs(), rng)
                if kand is not None:
                    j = int(rng.integers(len(kand[0])))
                    p = w.pchnij(kand[0][j], kand[1][j], kand[2][j])
                    if p["wykonane"] and not p["poza"]:
                        a = w.stan()
                        w.pytanie_pusty()
                        e["po_pchnieciu_2s"] = ruch(a, w.stan())
                rek.append(e)
        mm = lambda klucz: [e[klucz][0] for e in rek if klucz in e]
        deg = lambda klucz: [e[klucz][1] for e in rek if klucz in e]
        naj = max(rek, key=lambda e: e["po_10s"][0])
        wyn[body][nazwa] = dict(n=len(rek), po_2s_mm_max=max(mm("po_2s")), po_10s_mm_max=max(mm("po_10s")), po_10s_deg_max=max(deg("po_10s")), po_pchnieciu_n=len(mm("po_pchnieciu_2s")),
                                po_pchnieciu_2s_mm_max=max(mm("po_pchnieciu_2s"), default=None), najgorsze_miejsce=naj["miejsce"], ruch_niewykonany=sum(not e["ruch_wykonany"] for e in rek), rekordy=rek)
        o = wyn[body][nazwa]
        print(f"{body} {nazwa}: n {o['n']} | po 2 s max {o['po_2s_mm_max']:.2f} mm | po 10 s max {o['po_10s_mm_max']:.2f} mm, {o['po_10s_deg_max']:.2f}° ({o['najgorsze_miejsce']}) | po pchnięciu (n {o['po_pchnieciu_n']}) max "
              f"{o['po_pchnieciu_2s_mm_max'] if o['po_pchnieciu_2s_mm_max'] is None else round(o['po_pchnieciu_2s_mm_max'], 2)} mm | ruch niewykonany {o['ruch_niewykonany']}", flush=True)
(ROOT / "logs/R4b/rozpoznanie5.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
