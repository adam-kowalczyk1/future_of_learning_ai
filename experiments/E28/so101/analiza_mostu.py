"""Most E27.1 → SO-101: analiza tym samym kodem co E27 (experiments/E27/analiza.py, funkcja e27_1) na logs/E28/so101/e27_1 (roboty 100–111),
werdykty P1–P8 według progów z E27_PREREGISTRATION.md i PM1–PM2 z E28_PREREGISTRATION.md. → logs/E28/so101/analiza.json"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / "experiments/E27"))
import analiza  # noqa: E402

analiza.K = R / "logs/E28/so101"
o = analiza.e27_1(); k = o["kryteria"]; m = o["opis"][1000]


def w(pot, odr):
    return "POTWIERDZONE" if pot else "ODRZUCONE" if odr else "NIEROZSTRZYGNIĘTE"


trafione = int(k["P4 kolejność trafiona"].split()[0])
v = {
    "P1": w(k["P1 MLP T0"][0] < 10, k["P1 MLP T0"][0] > 15),
    "P2": w(k["P2 MLP T3/T0"][0] > 5 and k["P2 nachylenie"][0] > 30, k["P2 MLP T3/T0"][0] < 2),
    "P3": w(k["P3 M4 T3 − (2·T0 + 5)"][2] < 0, m["M4"]["T3"][0] > 5 * m["M4"]["T0"][0]),
    "P4": w(trafione >= 9, trafione < 6),
    "P5": w(k["P5 M5 − M1 na T3"][2] < 0, k["P5 M5 − M1 na T3"][1] > 0),
    "P6": w(all(x[0] < 2 for x in k["P6 T1/T0, T2/T0"]), any(x[0] > 3 for x in k["P6 T1/T0, T2/T0"])),
    "P7": w(k["P7 AUROC"][0] >= 0.8, k["P7 AUROC"][0] < 0.65),
    "P8": w(k["P8 M5(100) − M1(3000) na T3"][2] < 0, k["P8 M5(100) − M1(3000) na T3"][1] > 0),
}
v["PM1"] = w(all(v[p] == "POTWIERDZONE" for p in ("P2", "P3", "P4", "P5")), any(v[p] == "ODRZUCONE" for p in ("P3", "P4", "P5")))
v["PM2"] = w(m["M5"]["T3"][0] <= 2 * 4.9, m["M5"]["T3"][0] > 3 * 4.9)
o["werdykty"] = v; o["roboty"] = sorted(int(f.stem.split("_")[0][1:]) for f in (analiza.K / "e27_1").glob("s*_n1000.json"))
(analiza.K / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
for N, q in o["opis"].items():
    print("N =", N, {nm: (x["T0"][0], x["T3"][0]) for nm, x in q.items()})
print(json.dumps(k, ensure_ascii=False)); print(v); print("roboty", o["roboty"])
