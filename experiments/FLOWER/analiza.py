"""FLOWER: analiza zamrożona przed głównym biegiem. Jednostka = ziarno (świat, ciało, cel), pary po ziarnie. Przedziały: bootstrap po ziarnach, 95%. → logs/FLOWER/analiza.json"""
import json
from pathlib import Path

import numpy as np

KAT = Path(__file__).resolve().parents[2] / "logs/FLOWER"; SUK = 0.10; R = np.random.default_rng(0)
NAZWY = dict(A="los", A2="los wokół własnych prób", B="ciekawość: błąd przewidywania", B2="ciekawość: niezgoda modeli", C="postęp modelu świata", D="prosto do celu (model)", E="postęp kompetencji, własne cele", F="porażki → oczekiwana poprawa + rzadkie skutki", F0="porażki → sama oczekiwana poprawa", N="tylko rzadkie skutki", G="CMA-ES", Z="poprawianie najlepszej próby", H="hindsight", P="podcele od człowieka")


def wez(kat, tryb, met, dop=""):
    o = {}
    for f in sorted((KAT / kat).glob(f"{tryb}_{met}{dop}_[0-9]*.json")):
        q = json.loads(f.read_text()); o[q["seed"]] = q
    return o


def ci(x):
    x = np.asarray(x, float); b = x[R.integers(len(x), size=(10000, len(x)))].mean(1); return [round(float(v), 3) for v in (x.mean(), *np.quantile(b, [0.025, 0.975]))]


def para(a, b, f):
    """średnia różnica f(a) − f(b) na wspólnych ziarnach, przedział, p z testu znaków losowych (dwustronny)"""
    s = sorted(set(a) & set(b)); d = np.array([f(a[k]) - f(b[k]) for k in s], float); zn = R.choice([-1, 1], (20000, len(d))); return dict(n=len(d), roznica=ci(d), p=float((1 + (np.abs((zn * d).mean(1)) >= abs(d.mean()) - 1e-12).sum()) / 20001))


naj = lambda q: min(q["e"]); suk = lambda q: float(min(q["e"]) < SUK); nowe = lambda q: float(np.mean(q["nowe_model"])); losowe = lambda q: np.log(q["wiedza_losowe"]); rys = lambda q: np.log(q["wiedza_rysowanie"])
pierw = lambda v, w: int(np.argmax(w)) + 1 if any(w) else None


def opis(D):
    L = list(D.values()); t = [pierw(q["e"], np.array(q["e"]) < SUK) for q in L]; t1 = [pierw(0, q["slad"]) for q in L]; h = lambda t: float(np.median([400 * 10 if x is None else x for x in t]))
    return dict(n=len(L), najlepszy_blad=ci([naj(q) for q in L]), sukces=ci([suk(q) for q in L]), do_sukcesu_mediana=h(t) if h(t) <= 400 else ">400", do_pierwszego_sladu_mediana=h(t1) if h(t1) <= 400 else ">400", udzial_prob_ze_sladem=ci([np.mean(q["slad"]) for q in L]), nowe_rysunki_blad=ci([nowe(q) for q in L]), nowe_z_pamieci=ci([np.mean(q["nowe_pamiec"]) for q in L]), blad_wiedzy_losowe=ci([q["wiedza_losowe"] for q in L]), blad_wiedzy_rysowanie=ci([q["wiedza_rysowanie"] for q in L]), czas_zycia_s=round(float(np.mean([q["czas_zycie"] for q in L])), 1), krzywa=[round(float(np.mean([min(q["e"][:k]) for q in L])), 3) for k in (20, 50, 100, 200, 300, 400)])


if __name__ == "__main__":
    o = dict(opis={}, pary={}, przyczyny={}, przeniesienie={})
    for t in "WSLH":
        D = {m: wez("glowny", t, m) for m in NAZWY}; o["opis"][t] = {m: opis(v) for m, v in D.items() if v}; o["pary"][t] = {}
        for a, b in [(m, "A") for m in NAZWY if m != "A"] + [("F", m) for m in ("Z", "G", "D", "F0", "E", "B2", "H", "P", "N")] + [("Z", "G")]:
            if D[a] and D[b]:
                o["pary"][t][f"{a} − {b}"] = dict(blad=para(D[a], D[b], naj), sukces=para(D[a], D[b], suk), nowe=para(D[a], D[b], nowe), ln_wiedza_losowe=para(D[a], D[b], losowe), ln_wiedza_rysowanie=para(D[a], D[b], rys))
    for m in ("F", "Z"):
        P0 = wez("glowny", "S", m)
        for d in ("_tasowana", "_krotka", "_tak_nie", "_ukryj"):
            q = wez("przyczyny", "S", m, d)
            if q:
                o["przyczyny"][m + d] = dict(opis(q), roznica_do_pelnej=para(q, P0, naj), roznica_do_losu=para(q, wez("glowny", "S", "A"), naj))
    T = {n: {json.loads(f.read_text())["seed"]: json.loads(f.read_text()) for f in (KAT / "przeniesienie").glob(f"{n}_[0-9]*.json")} for n in ("cel_zero", "cel_F", "cel_A", "cel_B2", "cel_tasowana", "dyn_zero", "dyn_F", "dyn_tasowana")}
    for n, q in T.items():
        if q:
            o["przeniesienie"][n] = dict(najlepszy_blad=ci([naj(x) for x in q.values()]), sukces=ci([suk(x) for x in q.values()]), po_20=ci([min(x["e"][:20]) for x in q.values()]), do_zera=para(q, T[n.split("_")[0] + "_zero"], naj))
    (KAT / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    for t, v in o["opis"].items():
        print("\nTryb", t); [print(f"  {m:3s} błąd {q['najlepszy_blad']} sukces {q['sukces']} do sukcesu {q['do_sukcesu_mediana']} ślad {q['udzial_prob_ze_sladem'][0]} nowe {q['nowe_rysunki_blad']} wiedza {q['blad_wiedzy_losowe'][0]} / {q['blad_wiedzy_rysowanie'][0]}") for m, q in v.items()]
        [print("   ", k, "błąd", q["blad"]["roznica"], "p", round(q["blad"]["p"], 4), "sukces", q["sukces"]["roznica"]) for k, q in o["pary"][t].items()]
    for k, q in o["przyczyny"].items():
        print(k, q["najlepszy_blad"], "wobec pełnej", q["roznica_do_pelnej"]["roznica"], "wobec losu", q["roznica_do_losu"]["roznica"], "p", q["roznica_do_losu"]["p"])
    for k, q in o["przeniesienie"].items():
        print(k, q["najlepszy_blad"], "sukces", q["sukces"], "wobec zera", q["do_zera"]["roznica"], "p", q["do_zera"]["p"])
