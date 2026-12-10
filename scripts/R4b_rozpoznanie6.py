"""R4b, rozpoznanie techniczne 6 (ziarna strojenia 90, 91; bez łaty szumu): czy stół pochylony mocniej niż 10° jest przyczyną, która naprawdę szkodzi.

Dla 10°, 15°, 20° (obie osie, oba znaki): (1) czy klocek W SPOCZYNKU zjeżdża (9 miejsc × 4 obroty, 10 s) — jak w rozpoznaniu 5;
(2) sukces w zamkniętej pętli ZARAZ po zmianie (30 celów, do 10 pchnięć na cel, uczeń C_PIEC bez douczania) wobec poziomu sprzed zmiany.
Wynik: logs/R4b/rozpoznanie6.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import R4b  # noqa: E402
import R4b_rozpoznanie5 as R5  # noqa: E402  (ponytail: import przelicza rozpoznanie 5 od nowa, ok. 1 min — te same liczby, ten sam plik)

U, E9 = R5.U, R5.E9
wyn = {}
for body, k in E9.BODIES.items():
    wyn[body] = dict(przed={s: R4b.przed_zmiana("C_PIEC", body, s, "stroj", lata=False)["sukces"] for s in (90, 91)})
    for deg in (10.0, 15.0, 20.0):
        for o in ("x", "y"):
            for zn in (1, -1):
                z = dict(przyczyna="stol", deg=deg * zn, os=o)
                w, zjazd = U.Ukryty(k, seed=[90, 70], zmiany=[z], lata=False), []
                for x, y in R5.MIEJSCA.values():
                    for th in R5.KATY:
                        w.reset(np.array([x, y, th]))
                        a = w.stan()
                        for _ in range(5):
                            w.pytanie_pusty()
                        zjazd.append(R5.ruch(a, w.stan())[0])
                po = {s: R4b.epizod("C_PIEC", body, s, z, "stroj", budzet=0, oceny=(0,), lata=False)["oceny"]["0"]["sukces"] for s in (90, 91)}
                wyn[body][f"{deg:.0f} st. os {o} znak {'+' if zn > 0 else '-'}"] = dict(zjazd_10s_mm_max=float(max(zjazd)), sukces_zaraz_po=po)
                print(body, deg * zn, o, "zjazd max", round(max(zjazd), 2), "mm | sukces przed", wyn[body]["przed"], "zaraz po", po, flush=True)
Path("logs/R4b/rozpoznanie6.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
