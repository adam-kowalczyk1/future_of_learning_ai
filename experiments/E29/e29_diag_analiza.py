"""E29, analiza PO FAKCIE (dopisek 1), 95%, bez werdyktów: kara za duży ruch w planerze (logs/E29/diag) wobec biegu głównego; ciągła miara błędu końcowego
(mediana odległości do celu, px) tam, gdzie liczba trafień leży na podłodze; wykres logs/E29/etap1/wynik.svg."""
import json
import pickle
from pathlib import Path

import numpy as np

from e29_analiza import ms

R = Path(__file__).resolve().parents[2]; K, KD, S = R / "logs/E29/etap1", R / "logs/E29/diag", range(212, 236)
Z = {v: {s: pickle.load(open(K / f"s{s}_{v}.pkl", "rb")) for s in S} for v in ("A", "B", "C", "D", "E", "E0", "Eaug", "Ebliz")}
Sd = [s for s in S if all((KD / f"s{s}_{v}.pkl").exists() for v in "ACE")]; Z.update({v + "ρ": {s: pickle.load(open(KD / f"s{s}_{v}.pkl", "rb")) for s in Sd} for v in "ACE"})
g = lambda v, o, SS: np.array([np.mean([sum(c["trafiony"] for c in Z[v][s]["okresy"][i]["cele"]) for i in o]) for s in SS])
d = lambda v, o, SS: np.array([np.median([c["d"] for i in o for c in Z[v][s]["okresy"][i]["cele"]]) for s in SS])
f = lambda m: dict(mediana=round(m["mediana"], 2), ci95=[round(x, 2) for x in m["ci"]], dodatnie=m["dodatnie"]); W = dict(roboty_diag=len(Sd)); O = dict(P0=(0,), zmiany=(1, 2, 3, 4), X1=(7,), X2=(8,))
W["trafienia"] = {f"{a} − {b} ({n})": f(ms(g(a, o, Sd) - g(b, o, Sd))) for n, o in O.items() for a, b in (("Aρ", "A"), ("Cρ", "C"), ("Eρ", "E"), ("Cρ", "B"), ("Eρ", "B"), ("Eρ", "Aρ"), ("Cρ", "Aρ"))}
W["mediany_trafien"] = {v: {n: round(float(np.median(g(v, o, Sd))), 2) for n, o in O.items()} for v in Z}
W["blad_koncowy_px"] = {f"{a} − {b} ({n})": f(ms(d(a, o, SS) - d(b, o, SS))) for n, o in O.items() for a, b, SS in (("E", "A", S), ("E", "Ebliz", S), ("Eaug", "A", S), ("D", "A", S), ("C", "B", S), ("Cρ", "B", Sd), ("Eρ", "Aρ", Sd))}
W["mediany_bledu_px"] = {v: {n: round(float(np.median(d(v, o, Sd))), 1) for n, o in O.items()} for v in Z}
json.dump(W, open(K / "diagnoza.json", "w"), ensure_ascii=False, indent=1)
for k in ("trafienia", "blad_koncowy_px"):
    for a, b in W[k].items():
        print(k, a, b)
print(W["mediany_trafien"], W["mediany_bledu_px"], sep="\n")
# wykres: średnia liczba trafień na okres (24 roboty)
ser = [("B", "serwo wizualne", "#2a78d6"), ("Ebliz", "korektor, życie bez zmian", "#898781"), ("A", "zamrożony W5c", "#eda100"), ("E", "uczony korektor", "#e34948"), ("C", "W5c + serwo", "#1baa7a")]; ok = ["dom", "zmiana 1", "zmiana 2", "zmiana 3", "zmiana 4", "powrót: dom", "powrót: zm. 1", "znane, nowy zestaw", "wszystko nowe"]
X, Y = (lambda i: 70 + i * 92), (lambda v: 330 - v * 58); s_ = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 430" font-family="Helvetica,Arial"><rect width="1010" height="430" fill="#fcfcfb"/>',
     '<text x="20" y="28" font-size="17" font-weight="600" fill="#0b0b0b">Cele osiągnięte w 40 ruchach, okres po okresie (średnia z 24 robotów)</text>']
for v in range(6):
    s_.append(f'<line x1="60" x2="815" y1="{Y(v)}" y2="{Y(v)}" stroke="#e4e3df"/><text x="50" y="{Y(v) + 4}" font-size="12" text-anchor="end" fill="#52514e">{v}</text>')
for i, t in enumerate(ok):
    s_.append(f'<text x="{X(i)}" y="352" font-size="11" text-anchor="middle" fill="#52514e">{t}</text>')
kon = []
for v, n, c in ser:
    m = [float(np.mean(g(v, (i,), S))) for i in range(9)]; s_.append(f'<polyline fill="none" stroke="{c}" stroke-width="2.5" points="{" ".join(f"{X(i):.0f},{Y(x):.1f}" for i, x in enumerate(m))}"/>'); s_ += [f'<circle cx="{X(i)}" cy="{Y(x):.1f}" r="4" fill="{c}" stroke="#fcfcfb" stroke-width="1.5"/>' for i, x in enumerate(m)]; kon.append([Y(m[-1]) + 4, n, c])
kon.sort(); [kon[i].__setitem__(0, max(kon[i][0], kon[i - 1][0] + 17)) for i in range(1, len(kon))]; ov = max(0, kon[-1][0] - 338)
for y, n, c in kon:
    s_.append(f'<circle cx="822" cy="{y - ov - 4:.0f}" r="5" fill="{c}"/><text x="832" y="{y - ov:.0f}" font-size="12.5" fill="#0b0b0b">{n}</text>')
s_.append('<text x="20" y="395" font-size="12" fill="#52514e">Położenie punktu mierzone idealnie. „Korektor, życie bez zmian”: w okresach zmian 1–4 jego świat się nie zmieniał (kontrola ćwiczenia).</text><text x="20" y="413" font-size="12" fill="#52514e">Kolejność zmian kamery i napędów różna u różnych robotów. Cel osiągnięty: ≤ 10 px według prawdy.</text></svg>')
(K / "wynik.svg").write_text("\n".join(s_))
