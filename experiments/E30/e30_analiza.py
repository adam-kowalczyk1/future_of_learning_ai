"""E30: analiza według E30_PREREGISTRATION.md (zamrożona przed egzaminem). Jednostka: robot; pary po robocie; bootstrap mediany różnic, rng(0), 10 000, przedział 99,6% (12 tez).
  python e30_analiza.py KATALOG_SERWO KATALOG_SLEDZENIE KATALOG_ROZKLAD [WYJŚCIE]"""
import json
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
DELTA = 0.5  # najmniejszy ważny efekt [cele na 40 ruchów]


def boot(d, a=0.2):
    r = np.random.default_rng(0); d = np.asarray(d, float); m = np.median(d[r.integers(len(d), size=(10000, len(d)))], 1); return [round(float(np.percentile(m, a)), 3), round(float(np.percentile(m, 100 - a)), 3)]


def lepszy(d):
    """Teza „A lepsze od B”: POTWIERDZONE, gdy przedział > 0 i mediana ≥ DELTA; ODRZUCONE, gdy przedział wyklucza DELTA; inaczej NIEROZSTRZYGNIĘTE."""
    c = boot(d); m = float(np.median(d)); return dict(mediana=round(m, 3), ci996=c, dodatnie=int((np.asarray(d) > 0).sum()), n=len(d), werdykt="POTWIERDZONE" if c[0] > 0 and m >= DELTA else "ODRZUCONE" if c[1] < DELTA else "NIEROZSTRZYGNIĘTE")


def niegorszy(d):
    """Teza „A nie gorsze od B”: POTWIERDZONE, gdy przedział > −DELTA; ODRZUCONE, gdy przedział < 0 i mediana ≤ −DELTA; inaczej NIEROZSTRZYGNIĘTE."""
    c = boot(d); m = float(np.median(d)); return dict(mediana=round(m, 3), ci996=c, n=len(d), werdykt="POTWIERDZONE" if c[0] > -DELTA else "ODRZUCONE" if c[1] < 0 and m <= -DELTA else "NIEROZSTRZYGNIĘTE")


def wczytaj(K):
    D = {}
    for f in sorted((R / K).glob("s*.json")):
        s, w = f.stem.split("_", 1); D.setdefault(w, {})[int(s[1:])] = json.load(open(f))["okresy"]
    return D


def G(okr, sel):
    """Średnia liczba celów trafionych (≤ 10 px według prawdy) na okres 40 ruchów; sel: P (dom), K (kamera), N (napędy), Z (wszystkie zmiany)."""
    x = [sum(c["trafiony"] for c in o["cele"]) for o in okr if (sel == "P" and o["nazwa"] == "P0") or (sel == "Z" and o["nazwa"] != "P0") or f":{sel}" in o["nazwa"]]; return float(np.mean(x))


def tab(D):
    return {w: {k: round(float(np.median([G(o, k) for o in S.values()])), 2) for k in "PKNZ" if any(k == "P" or k == "Z" or any(f":{k}" in p["nazwa"] for p in o) for o in S.values())} | dict(n=len(S)) for w, S in D.items() if S}


def roz(D, a, b, sel):
    s = sorted(set(D[a]) & set(D[b])); return [G(D[a][i], sel) - G(D[b][i], sel) for i in s]


if __name__ == "__main__":
    W = {}; D = wczytaj(sys.argv[1]); W["serwo_mediany"] = tab(D)
    W["D1 zapominanie: B > Bzap"] = lepszy(roz(D, "B", "Bzap", "Z")); W["D2 jednostki lokalne nie gorsze: Bjedn >= B"] = niegorszy(roz(D, "Bjedn", "B", "Z")); W["D3 wspólna suma: Bjedn > Bhebb"] = lepszy(roz(D, "Bjedn", "Bhebb", "Z"))
    W["D4 patrzenie: B > Bslepe"] = lepszy(roz(D, "B", "Bslepe", "Z")); W["D5 kotwica po zmianie napędów: Wkot > Wabs"] = lepszy(roz(D, "Wkot", "Wabs", "N")); W["D6 model z kotwicą i uczeniem: Wkotu > B"] = lepszy(roz(D, "Wkotu", "B", "Z"))
    W["opisowo"] = {f"{a}-{b} {k}": dict(mediana=round(float(np.median(d)), 3), ci996=boot(d)) for a, b in (("Wkot", "B"), ("Wkotu", "B"), ("Wkotu", "Wkot"), ("Wkot", "Wabs"), ("Bbezp", "B"), ("B", "Bzamr")) for k in "PKN" for d in [roz(D, a, b, k)]}
    if len(sys.argv) > 2 and (R / sys.argv[2]).exists():
        T = wczytaj(sys.argv[2]); W["sledzenie_mediany"] = tab(T); A = lambda a, b: [np.mean([x - y for x, y in zip(*[[sum(c["trafiony"] for c in o["cele"]) for o in T[w][s]] for w in (a, b)])]) for s in sorted(set(T[a]) & set(T[b]))]
        W["T1 samoocena przy serwie: pew > stare"] = lepszy(A("pew", "stare")); W["T2 całość bez uprzywilejowania: pew+Wkotu > stare"] = lepszy(A("pew+Wkotu", "stare"))
        W["sledzenie_opisowo"] = {f"{a} - {b}": dict(mediana=round(float(np.median(d)), 3), ci996=boot(d)) for a, b in (("stare+Wkotu", "stare"), ("kom+Wkotu", "stare+Wkotu"), ("pew+Wkotu", "kom+Wkotu"), ("pew+Wkotu", "stare+Wkotu"), ("pew+Wkotu", "pew")) if a in T and b in T for d in [A(a, b)]}
        fal = lambda w: [np.mean([c["zadekl"] and not c["trafiony"] for o in Z for c in o["cele"]]) for _, Z in sorted(T[w].items())]; d = np.array(fal("stare")) - np.array(fal("pew")); c = boot(d); W["T3 mniej fałszywych „trafiłem”: stare − pew"] = dict(stare=round(float(np.median(fal("stare"))), 3), pew=round(float(np.median(fal("pew"))), 3), mediana=round(float(np.median(d)), 3), ci996=c, werdykt="POTWIERDZONE" if c[0] > 0 else "ODRZUCONE" if c[1] < 0.05 else "NIEROZSTRZYGNIĘTE")
        K = [(k["zgoda"], k["sled"]) for w in ("pew", "pew+Wkotu") for Z in T[w].values() for o in Z for x in o["cele"] for k in x["kroki"] if not k["powrot"]]; z, e = np.array(K).T; W["zgoda_a_blad (narastający)"] = {f"{a}-{b}": dict(n=int(q.sum()), mediana_px=round(float(np.median(e[q])), 1), do5=round(float((e[q] <= 5).mean()), 2)) for a, b in ((0, 1), (1, 2), (2, 3), (3, 7)) for q in [(z >= a) & (z < b)] if q.any()}
    if len(sys.argv) > 3 and (R / sys.argv[3]).exists():
        Q = {f.stem: json.load(open(f)) for f in sorted((R / sys.argv[3]).glob("s*.json"))}; m = lambda sel, get: np.array([np.median([get(w) for w in ws if sel in w["swiat"]]) for ws in Q.values()])
        z = m(":N", lambda w: w["zero"]); c = boot(z); W["C1 stały błąd po zmianie napędów > 10 px"] = dict(mediana=round(float(np.median(z)), 1), ci996=c, dom=round(float(np.median(m("P0", lambda w: w["zero"]))), 2), werdykt="POTWIERDZONE" if c[0] > 10 else "ODRZUCONE" if c[1] < 10 else "NIEROZSTRZYGNIĘTE")
        q = m(":N", lambda w: w["ruchy"][0][3] / (w["ruchy"][0][2] + 1e-9)); c = boot(q); W["C2 kotwica zmniejsza błąd małego kroku co najmniej o połowę (napędy)"] = dict(iloraz=round(float(np.median(q)), 3), ci996=c, werdykt="POTWIERDZONE" if c[1] < 0.5 else "ODRZUCONE" if c[0] > 0.5 else "NIEROZSTRZYGNIĘTE")
        u = np.array([np.mean([w["ro_w5"] >= 1 for w in ws if ":K" in w["swiat"]]) for ws in Q.values()]); c = boot(u); W["C3 po zmianie kamery ≥ 50% póz z ro ≥ 1"] = dict(udzial=round(float(np.median(u)), 3), ci996=c, sondy=round(float(np.median([np.mean([w["ro_s"] >= 1 for w in ws if ":K" in w["swiat"]]) for ws in Q.values()])), 3), werdykt="POTWIERDZONE" if c[0] > 0.5 else "ODRZUCONE" if c[1] < 0.5 else "NIEROZSTRZYGNIĘTE")
    t = json.dumps(W, ensure_ascii=False, indent=1); print(t); (Path(R / sys.argv[4]).write_text(t) if len(sys.argv) > 4 else None)
