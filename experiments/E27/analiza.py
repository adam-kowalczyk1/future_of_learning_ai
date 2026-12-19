"""E27: analiza według E27_PREREGISTRATION.md. Jednostka = robot (ziarno). Przedziały 95%: bootstrap po robotach. → logs/E27/analiza.json"""
import json
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[2] / "logs/E27"; R = np.random.default_rng(0)


def ci(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; b = x[R.integers(len(x), size=(10000, len(x)))].mean(1) if len(x) else np.array([np.nan]); return [round(float(v), 2) for v in (x.mean(), *np.quantile(b, [0.025, 0.975]))]


def auroc(u, e, prog=20.0):
    y = e > prog; u = np.asarray(u)
    if y.all() or not y.any():
        return np.nan
    from itertools import product
    a, b = u[y], u[~y]; return float(((a[:, None] > b[None]).mean() + 0.5 * (a[:, None] == b[None]).mean()))


def nachylenie(e, d):
    """mm błędu na 100 mm odległości czubka od najbliższego punktu z dzieciństwa (regresja liniowa)."""
    return float(100 * np.polyfit(d, e, 1)[0])


def rownowazna(k, p, wplyw=None):
    """Kolejność uznana za prawdziwą: identyczna albo różniąca się tylko miejscem kanału szczęki (bez wpływu na czubek)."""
    sz = p[-1]; return [x for x in k if x != sz] == [x for x in p if x != sz]


def e27_1():
    D = {}
    for f in sorted((K / "e27_1").glob("s*_n*.json")):
        q = json.loads(f.read_text()); D.setdefault(q["N"], {})[q["seed"]] = q
    o = {"opis": {}, "kryteria": {}}
    for N, S in sorted(D.items()):
        o["opis"][N] = {}
        for nm in ("B0", "M0", "M1", "M2", "M3", "M4", "M5"):
            L = [s["modele"][nm] for s in S.values() if nm in s["modele"]]
            if not L:
                continue
            w = {t: ci([q[t]["srednia"] for q in L]) for t in ("T0", "T1", "T2", "T3")}
            if nm != "B0":
                w.update({f"{t} p95": ci([q[t]["p95"] for q in L]) for t in ("T0", "T3")}); w.update({f"{t} z polecenia": ci([q[t]["akcja"]["srednia"] for q in L]) for t in ("T0", "T3")}); w["T4 łańcuch 5 poleceń"] = ci([q["T4"]["srednia"] for q in L]); w["T5"] = ci([q["T5"]["srednia"] for q in L if "T5" in q])
                w["nachylenie_mm_na_100mm"] = ci([nachylenie(np.r_[q["T0"]["bledy"], q["T3"]["bledy"]], np.r_[s["odleglosc"]["T0"]["czubek"], s["odleglosc"]["T3"]["czubek"]]) for q, s in zip(L, S.values())])
                w["AUROC_20mm"] = ci([auroc(np.r_[q["T0"]["niepewnosc"], q["T3"]["niepewnosc"]], np.r_[q["T0"]["bledy"], q["T3"]["bledy"]]) for q in L])
                w["sukces_10mm T3"] = ci([q["T3"]["sukces_10mm"] for q in L]); w["czas_s"] = ci([q["czas_s"] for q in L])
                if nm == "M5":
                    w["kolejnosc_trafiona"] = int(sum(rownowazna(q["kolejnosc"], q["kolejnosc_prawdziwa"]) for q in L)); w["kolejnosc_dokladnie"] = int(sum(q["kolejnosc"] == q["kolejnosc_prawdziwa"] for q in L)); w["n"] = len(L)
            o["opis"][N][nm] = w
    S = D.get(1000, {}); g = lambda nm, t, s: S[s]["modele"][nm][t]["srednia"]; sd = sorted(S)
    if sd:
        k = o["kryteria"]; m1 = o["opis"][1000]["M1"]; m4 = o["opis"][1000]["M4"]; m5 = o["opis"][1000]["M5"]
        k["P1 MLP T0"] = m1["T0"]; k["P2 MLP T3/T0"] = ci([g("M1", "T3", s) / g("M1", "T0", s) for s in sd]); k["P2 nachylenie"] = m1["nachylenie_mm_na_100mm"]
        k["P3 M4 T3 − (2·T0 + 5)"] = ci([g("M4", "T3", s) - 2 * g("M4", "T0", s) - 5 for s in sd]); k["P4 kolejność trafiona"] = f"{m5['kolejnosc_trafiona']} z {m5['n']}"
        k["P5 M5 − M1 na T3"] = ci([g("M5", "T3", s) - g("M1", "T3", s) for s in sd]); k["P6 T1/T0, T2/T0"] = [ci([g("M1", "T1", s) / g("M1", "T0", s) for s in sd]), ci([g("M1", "T2", s) / g("M1", "T0", s) for s in sd])]
        k["P7 AUROC"] = m1["AUROC_20mm"]
        if 3000 in D and 100 in D:
            k["P8 M5(100) − M1(3000) na T3"] = ci([D[100][s]["modele"]["M5"]["T3"]["srednia"] - D[3000][s]["modele"]["M1"]["T3"]["srednia"] for s in sd if s in D[3000] and s in D[100]])
    return o


def e27_2():
    D = {json.loads(f.read_text())["seed"]: json.loads(f.read_text()) for f in sorted((K / "e27_2").glob("s*.json"))}
    if not D:
        return {}
    o = {"wykrycie": {}, "diagnoza": {}, "krzywe": {}, "kryteria": {}}; Z = list(next(iter(D.values()))["zmiany"]); kat = {"brak": "bez zmiany", "dlugosc+": "geometria", "dlugosc-": "geometria", "wzmocnienie": "napęd", "zakres": "napęd", "masa": "napęd", "opoznienie": "napęd", "kamera": "obserwacja", "enkoder": "enkoder"}
    trafne = []
    for z in Z:
        a = [D[s]["zmiany"][z]["alarm_kinematyka"] for s in D]; b = [D[s]["zmiany"][z]["alarm_naped"] for s in D]; pierw = [min([x for x in (p, q) if x is not None], default=None) for p, q in zip(a, b)]
        o["wykrycie"][z] = dict(wykryto=sum(x is not None for x in pierw), mediana_interakcji=float(np.median([x for x in pierw if x is not None])) if any(x is not None for x in pierw) else None, n=len(D))
        dg = [D[s]["zmiany"][z]["diagnoza"] for s in D]; f = lambda d: "enkoder" if d.startswith("enkoder") else d
        o["diagnoza"][z] = dict(wskazania={x: sum(f(d) == x for d in dg) for x in set(map(f, dg))}, trafne=sum(f(d) == kat[z] for d in dg)); trafne += [f(d) == kat[z] for d in dg]
        o["krzywe"][z] = {}
        for st in next(iter(D.values()))["zmiany"][z]["k"]["100"]:
            o["krzywe"][z][st] = {k: {t: ci([D[s]["zmiany"][z]["k"][k][st][t] if st in D[s]["zmiany"][z]["k"][k] else D[s]["zmiany"][z]["k"]["0"]["zamrożony"][t] for s in D]) for t in ("T0", "T3", "T0 akcja", "T3 akcja")} for k in next(iter(D.values()))["zmiany"][z]["k"]}
            o["krzywe"][z][st]["stare ciało T0 akcja"] = ci([D[s]["zmiany"][z]["k"]["100"][st]["stare ciało T0 akcja"] for s in D])
    kr = o["kryteria"]; zm = [z for z in Z if z != "brak"]; kr["A1 wykryte w ≤ 25 (zmiany z medianą ≤ 25)"] = sum((o["wykrycie"][z]["mediana_interakcji"] or 999) <= 25 for z in zm); kr["A1 fałszywe alarmy w kontroli"] = o["wykrycie"]["brak"]["wykryto"]
    kr["A2 trafna diagnoza"] = round(float(np.mean(trafne)), 3)
    ref = lambda z, s: D[s]["zmiany"]["brak"]["k"]["0"]["zamrożony"]["T0 akcja"]
    naj = {}
    for z in zm:
        st = [x for x in D[next(iter(D))]["zmiany"][z]["k"]["25"] if x != "od zera"]; naj[z] = min(st, key=lambda x: np.mean([D[s]["zmiany"][z]["k"]["25"][x]["T0 akcja"] for s in D]))
    kr["A3 najlepszy po 25 / przed zmianą"] = {z: (naj[z], ci([D[s]["zmiany"][z]["k"]["25"][naj[z]]["T0 akcja"] / ref(z, s) for s in D])) for z in zm}; kr["A3 od zera po 25 / przed zmianą"] = {z: ci([D[s]["zmiany"][z]["k"]["25"]["od zera"]["T0 akcja"] / ref(z, s) for s in D]) for z in zm}
    geo = ("dlugosc+", "dlugosc-", "kamera", "enkoder"); mlp = ("wszystko", "okno1", "okno5", "okno20", "replay losowy", "replay podobny", "krótka+długa", "kontekst")
    kr["A4 łańcuch (lepszy z dwóch) − najlepsze MLP, T3 po 10"] = ci([min(D[s]["zmiany"][z]["k"]["10"][x]["T3"] for x in ("Ł nowe", "Ł kontekst")) - min(D[s]["zmiany"][z]["k"]["10"][x]["T3"] for x in mlp) for s in D for z in geo])
    kr["A5 kontrola: okno5 − zamrożony po 100, T0"] = ci([D[s]["zmiany"]["brak"]["k"]["100"]["okno5"]["T0"] - D[s]["zmiany"]["brak"]["k"]["100"]["zamrożony"]["T0"] for s in D])
    kr["A6 stare ciało po 100 / przed zmianą (najlepszy wariant)"] = {z: (naj[z], ci([D[s]["zmiany"][z]["k"]["100"][naj[z]]["stare ciało T0 akcja"] / ref(z, s) for s in D])) for z in zm}
    return o


if __name__ == "__main__":
    o = dict(e27_1=e27_1(), e27_2=e27_2()); (K / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    for N, v in o["e27_1"]["opis"].items():
        print("N =", N); [print(f"  {m:3s} T0 {w['T0']} T1 {w['T1'][0]} T2 {w['T2'][0]} T3 {w['T3']} " + (f"nach {w.get('nachylenie_mm_na_100mm', [None])[0]} AUROC {w.get('AUROC_20mm', [None])[0]} kol {w.get('kolejnosc_trafiona')}" if m != 'B0' else "")) for m, w in v.items()]
    print(json.dumps(o["e27_1"]["kryteria"], ensure_ascii=False, indent=0))
    if o["e27_2"]:
        print(json.dumps({k: v for k, v in o["e27_2"].items() if k != "krzywe"}, ensure_ascii=False, indent=0)[:5000])
