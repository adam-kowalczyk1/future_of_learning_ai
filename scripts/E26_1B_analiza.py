"""E26.1B: zamrożona analiza. python scripts/E26_1B_analiza.py [kat] → analiza.json. Przedziały: losowanie ziaren nauki i przedmiotów (po 10 ruchów na przedmiot), te same losowania dla wszystkich modeli. Błędy obcięte do 200 mm (wyrzucony przedmiot nie może rządzić średnią)."""
import json
import sys
from pathlib import Path

import numpy as np

F = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/E26/1B"); W = json.loads((F / "wyniki.json").read_text()); NB, g = 10000, np.random.default_rng(7); SKL = json.loads((F / "kryteria.json").read_text())["skladany"]


def zbior(maska):
    """Łączy rodzaje egzaminu; → {model: [ziarno, ruch, miara]}, numer przedmiotu, wysokość spodu naprawdę."""
    o, p, h = {}, [], []
    for i, (nm, q) in enumerate(W.items()):
        w = np.array([maska(nm, r) for r in q["rodzaj"]]); p.append(1000 * i + np.array(q["przedmiot"])[w]); h.append(np.array(q["prawda_spod"])[w])
        for m, v in q["modele"].items():
            o.setdefault(m, []).append(np.array(v)[:, w])
    return {m: np.concatenate(v, 1) for m, v in o.items()}, np.concatenate(p), np.concatenate(h)


def losowania(p, ns=3):
    """Wagi ruchów z losowania przedmiotów i numery ziaren."""
    u, i = np.unique(p, return_inverse=True); L = g.multinomial(len(u), np.full(len(u), 1 / len(u)), size=NB)[:, i].astype(float); return L / L.sum(1, keepdims=True), g.integers(ns, size=(NB, ns))


def srednie(x, L, Z):
    """x [ziarno, ruch] → punkt i losowania średniej."""
    if len(x) == 1:
        return float(x.mean()), L @ x[0]
    return float(x.mean()), (L @ x.T)[np.arange(NB)[:, None], Z].mean(1)


ci = lambda pt, b: [pt, *np.quantile(b, [0.025, 0.975]).tolist()]; o = dict(bledy={}, porownania={})
ZB = {"podniesienie udane": lambda n, r: n == "podniesienie" and r == "uniesiony", "podniesienie nieudane": lambda n, r: n == "podniesienie" and r != "uniesiony", "samo ściśnięcie": lambda n, r: n == "samo ściśnięcie", "ściśnięcie i przesunięcie": lambda n, r: n == "ściśnięcie i przesunięcie",
      "znane: przesunięty": lambda n, r: n in ("pchnięcie", "pchnięcie wysoko", "na oślep") and r == "przesunięty", "znane: przewrócony": lambda n, r: n in ("pchnięcie", "pchnięcie wysoko", "na oślep") and r == "przewrócony", "znane: nietknięty": lambda n, r: n == "na oślep" and r == "nietknięty"}
for nz, m in ZB.items():
    X, p, h = zbior(m); L, Z = losowania(p); B = {(q, c): srednie(np.clip(v[:, :, k], 0, 200), L, Z) for q, v in X.items() for k, c in enumerate(("po_05s", "koniec"))}; o["bledy"][nz] = dict(n=len(p), przedmiotow=len(np.unique(p)), **{q: {c: ci(*B[q, c]) for c in ("po_05s", "koniec")} for q in X})
    o["porownania"][nz] = {f"{a} − {b}": {c: dict(mm=ci(B[a, c][0] - B[b, c][0], B[a, c][1] - B[b, c][1]), wzglednie=ci(B[a, c][0] / B[b, c][0] - 1, B[a, c][1] / B[b, c][1] - 1)) for c in ("po_05s", "koniec")} for a in ("M1", SKL, "M0") for b in ("M0", "B0", "B0 bez chwytu", "nic", "M0 duży", "M2 miesza", "M0 etap 1") if a != b} | {f"{a} (nauka bez dwustronnych) − {a}": {c: dict(mm=ci(B[f"{a} (nauka bez dwustronnych)", c][0] - B[a, c][0], B[f"{a} (nauka bez dwustronnych)", c][1] - B[a, c][1])) for c in ("po_05s", "koniec")} for a in ("M0", SKL)}
X, p, h = zbior(lambda n, r: n == "podniesienie"); o["czy przewiduje uniesienie (spód > 15 mm)"] = {q: dict(wykryte=float((v[:, h > 15, 2] > 15).mean()), falszywe=float((v[:, h <= 15, 2] > 15).mean())) for q, v in X.items()}
U, zn = o["porownania"]["podniesienie udane"], ("znane: przesunięty", "znane: przewrócony")


def werdykt(a):
    """Kryteria z PREREG Iteracji 129."""
    d, b, z = U[f"{a} − M0"]["koniec"], U[f"{a} − B0"]["koniec"], [o["porownania"][n][f"{a} − M0"][c]["wzglednie"] for n in zn for c in ("po_05s", "koniec")]
    k = {"1. błąd przy podnoszeniu ≥ 20% mniejszy niż M0, cały przedział < 0": d["wzglednie"][0] <= -0.20 and d["mm"][2] < 0, "2. lepszy od reguły B0, cały przedział < 0": b["mm"][2] < 0, "3. znane interakcje: górna granica pogorszenia ≤ 10%": max(q[2] for q in z) <= 0.10, "4. lepszy od obu kontroli (M0 duży, M2 miesza), cały przedział < 0": max(U[f"{a} − {q}"]["koniec"]["mm"][2] for q in ("M0 duży", "M2 miesza")) < 0, "5. lepszy też od „nic się nie rusza”": U[f"{a} − nic"]["koniec"]["mm"][2] < 0}
    return dict(kryteria={x: bool(y) for x, y in k.items()}, sukces=all(k.values()))


o["werdykt"] = {a: werdykt(a) for a in ("M1", SKL)}
o["werdykt"]["lacznie"] = "POTWIERDZONE" if any(o["werdykt"][a]["sukces"] for a in ("M1", SKL)) else "ODRZUCONE" if all(U[f"{a} − M0"]["koniec"]["wzglednie"][1] > -0.20 for a in ("M1", SKL)) else "NIEROZSTRZYGNIĘTE"
(F / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False)); f = lambda v: "%.1f [%.1f; %.1f]" % tuple(v)
for nz, q in o["bledy"].items():
    print(nz, "n", q["n"]); [print("   %-32s 0,5 s %-22s koniec %s" % (m, f(v["po_05s"]), f(v["koniec"]))) for m, v in q.items() if isinstance(v, dict)]
print(json.dumps(o["czy przewiduje uniesienie (spód > 15 mm)"], ensure_ascii=False)); print(json.dumps(o["werdykt"], ensure_ascii=False, indent=1))
for a in ("M1", SKL):
    print(a, {b: (f(U[f"{a} − {b}"]["koniec"]["mm"]), "%.0f%%" % (100 * U[f"{a} − {b}"]["koniec"]["wzglednie"][0])) for b in ("M0", "B0", "B0 bez chwytu", "nic", "M0 duży", "M2 miesza")})
