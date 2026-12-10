"""R4b, rozpoznanie techniczne 7 (ziarna strojenia 90, 91; bez łaty szumu; darmowe): która przyczyna SPOZA listy naprawdę szkodzi.

Rozpoznanie 6 pokazało, że pochylony stół prawie nie obniża sukcesu w zamkniętej pętli. Kandydaci: środek masy klocka przesunięty o połowę
półwymiaru (4 kierunki), klocek większy / mniejszy w planie (×1,3 / ×0,7), klocek cięższy / lżejszy (×4 / ×0,25).
Miara jak w rozpoznaniu 6: sukces ZARAZ po zmianie (30 celów, uczeń C_PIEC bez douczania) wobec poziomu sprzed zmiany. Wynik: logs/R4b/rozpoznanie7.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import R4b  # noqa: E402

E9, wyn = R4b.E9, {}
for body, k in E9.BODIES.items():
    hx, hy = 500 * k.half[0], 500 * k.half[1]  # połowa półwymiaru w mm
    kand = [dict(przyczyna="srodek", mm=mm) for mm in ([hx, 0], [-hx, 0], [0, hy], [0, -hy])] + [dict(przyczyna="rozmiar", mnoznik=m) for m in (1.3, 0.7)] + [dict(przyczyna="masa", mnoznik=m) for m in (4.0, 0.25)]
    wyn[body] = dict(przed={s: R4b.przed_zmiana("C_PIEC", body, s, "stroj", lata=False)["sukces"] for s in (90, 91)})
    for z in kand:
        po = {s: R4b.epizod("C_PIEC", body, s, z, "stroj", budzet=0, oceny=(0,), lata=False)["oceny"]["0"]["sukces"] for s in (90, 91)}
        wyn[body][json.dumps(z, ensure_ascii=False)] = dict(sukces_zaraz_po=po)
        print(body, z, "| sukces przed", wyn[body]["przed"], "zaraz po", po, flush=True)
        Path("logs/R4b/rozpoznanie7.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
