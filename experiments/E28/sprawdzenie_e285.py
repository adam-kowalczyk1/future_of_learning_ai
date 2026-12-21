"""Niezależne sprawdzenie najważniejszych liczb raportu E28.5 (tylko odczyt): trafność wyboru z surowych skutków gałęzi (pary.pkl) i przewidywań (decyzje.json),
H1/H4b z zapisanych przewidywań pakietu A. Inny kod i inny generator bootstrapu niż w e285_analiza.py."""
import json
import pickle
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]


def boot2(x, a):
    r = np.random.default_rng(1); x = np.asarray(x); m = np.array([np.median(r.choice(x, len(x))) for _ in range(20000)]); return [float(np.quantile(m, a)), float(np.quantile(m, 1 - a))]


K = R / "logs/E28/e285/cz3"; acc = {u: [] for u in ("W5c", "W1_f", "VS")}; roznice_pliku = 0
for s in range(212, 224):
    P = {p["ocena"]["idx"]: p for p in pickle.load(open(K / f"s{s}_pary.pkl", "rb")) if p["uczen"]}; D = json.load(open(K / f"s{s}_decyzje.json"))["pary"]; t = {u: [] for u in acc}
    for q in D:
        p = P[q["idx"]]; g = p["uczen"]["g"]; d = [np.hypot(*(p["ocena"]["wynik"][l]["u"] - g)) for l in "AB"]; roznice_pliku = max(roznice_pliku, abs(d[0] - q["prawda"]["dA"]), abs(d[1] - q["prawda"]["dB"]))
        if abs(d[0] - d[1]) < 5:
            continue
        for u in acc:
            e = [np.hypot(*(np.array(x) - g)) for x in q["uczniowie"][u]["pred"]]; t[u].append(int(np.argmin(e)) == int(np.argmin(d)))
    for u in acc:
        acc[u].append(np.mean(t[u]))
out = dict(cz3_trafnosc={u: float(np.median(v)) for u, v in acc.items()}, D1_W5c_minus_W1_f=dict(mediana=float(np.median(np.subtract(acc["W5c"], acc["W1_f"]))), ci98_75=boot2(np.subtract(acc["W5c"], acc["W1_f"]), 0.00625)),
           max_roznica_odleglosci_px=float(roznice_pliku))
A = R / "logs/E28/e285/pakietA"; d1, d4 = [], []
for s in range(224, 236):
    Z = np.load(A / f"s{s}_n1000_przewidywania.npz"); e = lambda u: np.linalg.norm(Z[f"{u}_T3"] - Z["prawda_T3"], axis=1).mean(); d1.append(e("W5c_wyr") - e("W1_f")); d4.append(e("W5c_auto") - e("W5c_wyr"))
out.update(H1=dict(mediana=float(np.median(d1)), ci98_75=boot2(d1, 0.00625)), H4b=dict(mediana=float(np.median(d4)), ci98_75=boot2(d4, 0.00625)))
json.dump(out, open(R / "logs/E28/e285/sprawdzenie.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
