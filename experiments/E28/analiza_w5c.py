"""Werdykty W5c (dopisek 5): E1c, E3c, E8c, E9c na robotach 212–223, N = 1000; opisowo N = 300, mediany, T1/T2, kolejność, kategorie, test lampy.
  python analiza_w5c.py   → logs/E28/analiza_w5c.json"""
import json
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]; K = R / "logs/E28/w5c"; ROB = range(212, 224)


def boot(d, n=10000):
    r = np.random.default_rng(0); d = np.asarray(d); m = np.median(d[r.integers(len(d), size=(n, len(d)))], 1); return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def jedno(N):
    O = [json.load(open(f)) for s in ROB if (f := K / f"s{s}_n{N}.json").exists()]; sr = lambda o, w, t: o["wyniki"][w][t]["srednia"]
    tab = {w: {t: float(np.median([sr(o, w, t) for o in O])) for t in ("T0", "T1", "T2", "T3")} for w in O[0]["wyniki"]}
    med = {w: {t: float(np.median([o["wyniki"][w][t]["mediana"] for o in O])) for t in ("T0", "T3")} for w in O[0]["wyniki"]}
    d = [sr(o, "W5c", "T3") - sr(o, "W1", "T3") for o in O]; ci = boot(d)
    r3 = float(np.median([sr(o, "W5c", "T3") / sr(o, "W5c", "T0") for o in O])); r8 = float(np.median([sr(o, "W5c", "T0") / sr(o, "W0", "T0") for o in O]))
    r9 = float(np.median([sr(o, "W5c_pomieszane", "T0") / sr(o, "W0", "T0") for o in O]))
    W = {"E1c": "POTWIERDZONE" if ci[1] < 0 else "ODRZUCONE" if ci[0] > 0 else "NIEROZSTRZYGNIĘTE", "E3c": "POTWIERDZONE" if r3 <= 3 else "ODRZUCONE" if r3 > 6 else "NIEROZSTRZYGNIĘTE",
         "E8c": "POTWIERDZONE" if r8 <= 0.5 else "ODRZUCONE" if r8 >= 0.75 else "NIEROZSTRZYGNIĘTE", "E9c": "POTWIERDZONE" if r9 >= 0.9 else "ODRZUCONE" if r9 <= 0.6 else "NIEROZSTRZYGNIĘTE"}
    kat = {}
    for o in O:
        for q in o["kategorie_punktow"].values():
            for k, v in q.items():
                kat[k] = kat.get(k, 0) + v
    return dict(N=N, roboty=len(O), srednie_mediana_po_robotach=tab, mediany_mediana_po_robotach=med, W5c_minus_W1_T3=dict(mediana=float(np.median(d)), ci95=ci, W5c_lepszy_u=int(sum(x < 0 for x in d))),
                W5c_T3_do_T0=r3, W5c_T0_do_W0=r8, W5c_pomieszane_T0_do_W0=r9, zagniezdzenie_trafione=sum(o["info"]["zagniezdzenie"]["trafiona"] for o in O),
                w_modelu_mediana=float(np.median([o["info"]["W5c"]["w_modelu"] for o in O])), odrzucone_testem_lampy=float(np.median([o["odrzucone_testem_lampy"] for o in O])),
                kategorie_punktow_ucznia=kat, roboty_lista=[o["seed"] for o in O],
                werdykty=("opisowo" if N != 1000 else W if len(O) == 12 else {e: f"NIEROZSTRZYGNIĘTE (bieg niepełny: {len(O)}/12 robotów; liczby wyżej tylko opisowo)" for e in W}),
                gdyby_pelny_bieg_opisowo=W if N == 1000 and len(O) < 12 else None)


if __name__ == "__main__":
    w = dict(n1000=jedno(1000), n300=jedno(300)); (R / "logs/E28/analiza_w5c.json").write_text(json.dumps(w, ensure_ascii=False, indent=1)); print(json.dumps(w, ensure_ascii=False, indent=1))
