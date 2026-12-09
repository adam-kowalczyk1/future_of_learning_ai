"""Analiza E6b (Iteracja 100; napisana przed pomiarem). Użycie: E6b_analyze.py pilot|main → logs/E6b/analysis_{etap}.json
J = średnia z d 4–6 (i tarć C1) na obiekcie ruchomym, bez obróconej kamery (lista kluczy sprawdzana); J̄ = średnia J po opóźnieniach
klatki 2, 4, 6, 8; mediany po ziarnach, pary po ziarnie, sign_flip_p jednostronny. Punkty odniesienia (DWIE_20, PLAN, JEDEN, KLAS,
SZYBKA) z plików dokładki 99b (logs/E6/kamera_*). Reguła przewagi przy danym opóźnieniu: J ≤ 0,80 × J(PLAN) i ≤ 0,80 × J(JEDEN), p < 0,01."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p

D, D6 = ROOT / "logs" / "E6b", ROOT / "logs" / "E6"
LATS, NEW, REF = (2, 4, 6, 8), ("DWIE_LOS", "DWIE_ZN", "DWIE_60"), {"DWIE_20": "DWIE", "PLAN": "PLAN", "JEDEN": "JEDEN", "KLAS": "KLAS", "SZYBKA": "SZYBKA"}
KEYS = {"C1": 9, "C2": 3}  # d 4–6 × tarcia (C1: 3, C2: 1)


def J(o, body):
    v = [x for k, x in o.items() if k.endswith("_moving") and k.startswith("d") and "obrot" not in k]
    assert len(v) == KEYS[body], f"{body}: {len(v)} kluczy miary głównej zamiast {KEYS[body]}: {sorted(o)}"
    return float(np.mean(v))


def Jst(o):
    return float(np.mean([x for k, x in o.items() if k.endswith("_static")]))


def test(a, c):
    """Czy a < c (mniejszy błąd): stosunek median, p jednostronne, w ilu ziarnach."""
    return {"stosunek": round(float(np.median(a) / np.median(c)), 4), "p": sign_flip_p(c - a)["p_jednostronne"], "lepszy_w": int((a < c).sum())}


def med_trials(n):
    """Mediana prób do kryterium; None, gdy mediana wypada na wyniku cenzurowanym (kryterium nieosiągnięte w budżecie)."""
    m = float(np.median([np.inf if x is None else x for x in n]))
    return m if np.isfinite(m) else None


def main(stage):
    seeds = (100, 101) if stage == "pilot" else tuple(range(12))
    pmax = 1.01 if stage == "pilot" else 0.01  # pilot: 2 ziarna, p ≥ 0,25 — reguły liczone z samych stosunków (bez werdyktu)
    out = {"etap": stage, "ziarna": list(seeds), "ciala": {}}
    for b in ("C1", "C2"):
        new = {V: [json.load(open(D / f"E6_{b}_{V}_s{s}.json")) for s in seeds] for V in NEW if (D / f"E6_{b}_{V}_s{seeds[0]}.json").exists()}
        Jm, Js = {}, {}
        for V, fs in new.items():
            Jm[V] = np.array([[J(f["oceny"][f"LAT{l}"], b) for l in LATS] for f in fs])  # ziarno × opóźnienie
            Js[V] = np.array([[Jst(f["oceny"][f"LAT{l}"]) for l in LATS] for f in fs])
        if "DWIE_ZN" in new:
            Jm["ZN_PRZECIETY"] = np.array([[J(f["oceny_przeciety"][f"LAT{l}"], b) for l in LATS] for f in new["DWIE_ZN"]])
        for name, L in REF.items():
            o = [[json.load(open(D6 / f"kamera_{b}_{L}_s{s}_FR2_LAT{l}.json"))["oceny"] for l in LATS] for s in seeds]
            Jm[name], Js[name] = np.array([[J(x, b) for x in r] for r in o]), np.array([[Jst(x) for x in r] for r in o])
        ks = D / f"klas_str_{b}.json"
        if ks.exists():  # klasyka dostrojona do opóźnienia (nie zależy od ziarna — ta sama liczba w każdym ziarnie)
            o = json.load(open(ks))["oceny"]
            Jm["KLAS_STR"] = np.tile([J(o[f"LAT{l}"], b) for l in LATS], (len(seeds), 1))
        c = {"J": {V: [round(float(x), 5) for x in np.median(a, 0)] for V, a in Jm.items()},
             "J_srednie": {V: round(float(np.median(a.mean(1))), 5) for V, a in Jm.items()},
             "J_nieruchomy": {V: [round(float(x), 5) for x in np.median(a, 0)] for V, a in Js.items()}, "przewaga": {}, "testy": {}}
        for V in [v for v in ("DWIE_20",) + NEW if v in Jm]:  # reguła przewagi przy każdym opóźnieniu
            r = []
            for i, l in enumerate(LATS):
                tp, tj = test(Jm[V][:, i], Jm["PLAN"][:, i]), test(Jm[V][:, i], Jm["JEDEN"][:, i])
                r.append({"LAT": l, "wobec_PLAN": tp, "wobec_JEDEN": tj, "przechodzi": bool(all(t["stosunek"] <= 0.80 and t["p"] < pmax for t in (tp, tj)))})
            c["przewaga"][V] = {"punkty": r, "ile_przechodzi": sum(x["przechodzi"] for x in r)}
        m = {V: a.mean(1) for V, a in Jm.items()}
        pairs = [("DWIE_ZN", "DWIE_LOS"), ("DWIE_LOS", "DWIE_20"), ("DWIE_ZN", "DWIE_20"), ("DWIE_LOS", "ZN_PRZECIETY"), ("DWIE_ZN", "ZN_PRZECIETY"),
                 ("KLAS", "DWIE_ZN"), ("DWIE_ZN", "KLAS"), ("KLAS_STR", "DWIE_ZN"), ("DWIE_ZN", "KLAS_STR"), ("KLAS_STR", "DWIE_LOS"), ("KLAS", "DWIE_LOS"), ("DWIE_60", "DWIE_LOS"), ("DWIE_60", "DWIE_ZN")]
        for a, d in pairs:
            if a in m and d in m:
                c["testy"][f"srednie_{a}<{d}"] = test(m[a], m[d])
                c["testy"][f"LAT_{a}<{d}"] = [test(Jm[a][:, i], Jm[d][:, i]) for i in range(len(LATS))]
        if "DWIE_ZN" in Jm:  # kontrola negatywna: w punkcie treningu DWIE_20 (20 ms) odporność nie ma dawać przewagi
            c["kontrola_20ms"] = {"stosunek_ZN_do_20": round(float(np.median(Jm["DWIE_ZN"][:, 0]) / np.median(Jm["DWIE_20"][:, 0])), 4)}
            c["kontrola_20ms"]["przechodzi"] = c["kontrola_20ms"]["stosunek_ZN_do_20"] >= 0.95
        c["koszt_z_gory"] = {V: {"kroki_treningu": fs[0]["steps"], "lr": fs[0]["lr"], "params_szybka": fs[0]["params_szybka"],
                                 "czas_s_mediana": round(float(np.median([f["czas_s"] for f in fs])), 1)} for V, fs in new.items()}
        ad = {}
        for V in ("DWIE_20", "DWIE_LOS", "DWIE_ZN"):  # próby po zmianie 20 → 60 ms (opisowo)
            fs = [D / f"adapt_E6_{b}_{V}_s{s}.json" for s in seeds]
            if all(f.exists() for f in fs):
                r = [json.load(open(f)) for f in fs]
                n = [x["proby_do_kryterium"] for x in r]
                ad[V] = {"proby": n, "osiagnelo": sum(x is not None for x in n), "mediana_prob": med_trials(n),
                         "J_zerowy": round(float(np.median([x["curve"][0] for x in r])), 5), "J_po_1": round(float(np.median([x["curve"][1] for x in r])), 5),
                         "J_po_10": round(float(np.median([x["curve"][-1] for x in r])), 5), "prog": r[0]["prog"]}
        c["proby_po_zmianie"] = ad
        out["ciala"][b] = c
    C = out["ciala"]
    if all("DWIE_ZN" in C[b]["przewaga"] and "srednie_DWIE_ZN<DWIE_LOS" in C[b]["testy"] for b in C):
        zl = {b: C[b]["testy"]["srednie_DWIE_ZN<DWIE_LOS"] for b in C}
        pot = all(C[b]["przewaga"]["DWIE_ZN"]["ile_przechodzi"] == 4 and zl[b]["stosunek"] <= 0.90 and zl[b]["p"] < pmax for b in C)
        odr = all(zl[b]["stosunek"] >= 0.95 for b in C) or all(C[b]["przewaga"]["DWIE_ZN"]["ile_przechodzi"] <= 2 for b in C)
        out["werdykt"] = "POTWIERDZONE" if pot else "ODRZUCONE" if odr else "NIEROZSTRZYGNIĘTE"
        if stage == "pilot":
            out["werdykt"] = f"pilot (2 ziarna, p ≥ 0,25 — bez werdyktu; z samych stosunków byłoby: {out['werdykt']})"
    json.dump(out, open(D / f"analysis_{stage}.json", "w"), indent=1, ensure_ascii=False)
    for b, c in C.items():
        print(b, "J przy opóźnieniu klatki 2/4/6/8 (mediany)")
        for V, x in c["J"].items():
            pw = c["przewaga"].get(V)
            print("  ", V.ljust(13), x, "średnie", c["J_srednie"][V], "" if pw is None else f"| reguła przewagi: {pw['ile_przechodzi']}/4 " + str([p['przechodzi'] for p in pw["punkty"]]))
        for k in ("srednie_DWIE_ZN<DWIE_LOS", "srednie_DWIE_LOS<ZN_PRZECIETY", "srednie_KLAS<DWIE_ZN", "srednie_KLAS_STR<DWIE_ZN", "srednie_DWIE_60<DWIE_LOS"):
            if k in c["testy"]:
                print("  ", k, c["testy"][k])
        print("   kontrola 20 ms:", c.get("kontrola_20ms"), "| koszt:", c["koszt_z_gory"])
        for V, x in c["proby_po_zmianie"].items():
            print("   próby", V.ljust(9), x)
    print("werdykt:", out.get("werdykt"))


if __name__ == "__main__":
    main(sys.argv[1])
