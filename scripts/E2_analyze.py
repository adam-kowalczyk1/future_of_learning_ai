"""Analiza E2 według prerejestracji (PREREG.md, Iteracja 91). Użycie: E2_analyze.py [pilot|main] → logs/E2/analysis_<etap>.json

Nachylenie = współczynnik prostej najmniejszych kwadratów kosztu J względem opóźnienia d ∈ {4, …, 9}; J uśredniony po
tarciach; osobno zadanie nieruchome i ruchome, potem średnia obu. Pary po ziarnie. Próby po zmianie: src/analysis/trials.py.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import bootstrap_ci_median, paired_permutation_test, summarize

D = ROOT / "logs" / "E2"
LEARNED = ["NN", "PD_za", "PD_przed", "PARA_przed", "PARA_za", "JEDEN", "MALY_przed"]
CLASSIC = ["KLASYKA_przed", "KLASYKA_za_predyktor"]
SLOPE_D, FRICS, TASKS, BUDGET = (4, 5, 6, 7, 8, 9), (0.45, 1.0, 1.8), ("static", "moving"), 10


def load(stage):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    G, A = {}, {}
    for L in LEARNED + CLASSIC:
        fs = [D / f"E2_{L}_s{s}.json" for s in seeds]
        if not all(f.exists() for f in fs):
            continue
        rs = [json.load(open(f)) for f in fs]
        G[L] = [r["grid"] for r in rs]
        if L in CLASSIC:
            A[L] = {ch: [r["adapt"][ch]["proby_do_kryterium"] for r in rs] for ch in ("U4a", "U4b")}
    for L in LEARNED:
        fs = {ch: [D / f"adapt_{L}_{ch}_s{s}.json" for s in seeds] for ch in ("U4a", "U4b")}
        if all(f.exists() for v in fs.values() for f in v):
            A[L] = {ch: [json.load(open(f))["proby_do_kryterium"] for f in v] for ch, v in fs.items()}
    return seeds, G, A


def cell(g, d, task, b=None, suffix=""):
    bs = FRICS if b is None else (b,)
    return float(np.mean([g[f"d{d}_b{x}_{task}{suffix}"] for x in bs]))


def slope(g, task, suffix=""):
    y = [cell(g, d, task, suffix=suffix) for d in SLOPE_D]
    return float(np.polyfit(SLOPE_D, y, 1)[0])


def slopes(grids, suffix=""):
    """Na ziarno: nachylenie średnie z dwóch zadań oraz osobno dla każdego."""
    return {t: np.array([slope(g, t, suffix) for g in grids]) for t in TASKS} | {
        "mean": np.array([np.mean([slope(g, t, suffix) for t in TASKS]) for g in grids])}


def perm_less(a, b, n=20000, seed=0):
    """Jednostronne p, że a < b (pary), test permutacyjny ze zmianą znaku różnic."""
    d = np.asarray(b) - np.asarray(a)
    rng = np.random.default_rng(seed)
    null = (rng.choice([-1.0, 1.0], size=(n, len(d))) * d).mean(1)
    return float((null >= d.mean() - 1e-12).mean())


def main(stage="main"):
    seeds, G, A = load(stage)
    S = {L: slopes(G[L]) for L in G}
    out = {"etap": stage, "ziarna": seeds, "nachylenie_mediana": {L: {k: round(float(np.median(v)), 5) for k, v in S[L].items()} for L in S}}
    J = {L: {d: np.array([np.mean([cell(g, d, t) for t in TASKS]) for g in G[L]]) for d in (0, 2, 4, 5, 6, 7, 8, 9)} for L in G}
    out["J_mediana_po_d"] = {L: {d: round(float(np.median(v)), 5) for d, v in J[L].items()} for L in J}
    out["J_mediana_d8_b045"] = {L: {t: round(float(np.median([cell(g, 8, t, b=0.45) for g in G[L]])), 5) for t in TASKS} for L in G}

    def cmp(a, b, key="mean"):
        if a not in S or b not in S:
            return None
        ra = float(np.median(S[a][key]) / np.median(S[b][key]))
        return {"a": a, "b": b, "mediana_a": round(float(np.median(S[a][key])), 5), "mediana_b": round(float(np.median(S[b][key])), 5),
                "stosunek_median": round(ra, 3), "p_a_mniejsze": perm_less(S[a][key], S[b][key])}

    c = {k: cmp(*k.split("|")) for k in ("PARA_przed|PARA_za", "PARA_przed|JEDEN", "PD_przed|PD_za", "PARA_za|JEDEN", "PD_przed|NN", "PARA_przed|KLASYKA_przed", "PARA_przed|MALY_przed")}
    c |= {f"{k}|{t}": cmp(*k.split("|"), key=t) for k in ("PARA_przed|JEDEN", "PARA_przed|PARA_za") for t in TASKS}
    out["porownania_nachylen"] = c

    inter = None
    if "PARA_przed" in J and "PARA_za" in J:
        dd = {d: float(np.median(J["PARA_za"][d] - J["PARA_przed"][d])) for d in (0, 8)}
        inter = {"roznica_d0": round(dd[0], 5), "roznica_d8": round(dd[8], 5), "warunek": abs(dd[0]) < abs(dd[8]) / 3}
    out["interakcja"] = inter

    if "PARA_przed" in G:  # kontrole pary na wytrenowanej PARA_przed: w zakresie (d 4–6) i poza nim (d 7–9)
        def ctrl(suffix, ds):
            return np.array([np.mean([cell(g, d, t, suffix=suffix) for d in ds for t in TASKS]) for g in G["PARA_przed"]])
        out["kontrole_pary"] = {zak: {s or "normalnie": round(float(np.median(ctrl(s, ds))), 5) for s in ("", "_ciety", "_atrapy")}
                                for zak, ds in (("w_zakresie", (4, 5, 6)), ("poza", (7, 8, 9)))}
        out["kontrole_pary"]["nachylenie_ciety"] = round(float(np.median(slopes(G["PARA_przed"], "_ciety")["mean"])), 5)
        out["kontrole_pary"]["nachylenie_atrapy"] = round(float(np.median(slopes(G["PARA_przed"], "_atrapy")["mean"])), 5)

    T = {}
    for L, v in A.items():
        x = v["U4a"] + v["U4b"]
        T[L] = {"U4a": summarize(v["U4a"], BUDGET), "U4b": summarize(v["U4b"], BUDGET), "razem": summarize(x, BUDGET),
                "ci95_mediany": bootstrap_ci_median(x, BUDGET), "surowe": v}
    out["proby_po_zmianie"] = T
    pt = {}
    for a, b in (("PARA_przed", "JEDEN"), ("PARA_przed", "PARA_za"), ("PD_przed", "PD_za"), ("PD_przed", "NN"), ("PARA_przed", "KLASYKA_przed"), ("PARA_przed", "MALY_przed")):
        if a in A and b in A:
            pt[f"{a}|{b}"] = paired_permutation_test(A[a]["U4a"] + A[a]["U4b"], A[b]["U4a"] + A[b]["U4b"], BUDGET)
    out["proby_testy"] = pt

    so = D / ("so100.json" if stage == "pilot" else "so100_main.json")
    if so.exists():
        js = json.load(open(so))["J"]
        sets = [js] if stage == "pilot" else list(js.values())  # pilot: jeden zestaw; główny: 12 zestawów zadań i szumu
        sl = {k: np.array([np.polyfit(SLOPE_D, [x[k][str(d)] for d in SLOPE_D], 1)[0] for x in sets]) for k in ("PD_przed", "PD_za", "SERWO")}
        out["C2"] = {k: round(float(np.median(v)), 5) for k, v in sl.items()} | {"p_PD_przed_mniejsze": perm_less(sl["PD_przed"], sl["PD_za"]), "n_zestawow": len(sets)}

    # werdykt według progów z prerejestracji
    v = {}
    if all(c.get(k) for k in ("PARA_przed|PARA_za", "PARA_przed|JEDEN", "PD_przed|PD_za", "PARA_za|JEDEN")):
        a1, a2, pd, zj = c["PARA_przed|PARA_za"], c["PARA_przed|JEDEN"], c["PD_przed|PD_za"], c["PARA_za|JEDEN"]
        v["i"] = a1["mediana_a"] <= 0.8 * a1["mediana_b"] and a1["p_a_mniejsze"] < 0.01 and a2["mediana_a"] <= 0.8 * a2["mediana_b"] and a2["p_a_mniejsze"] < 0.01
        v["ii"] = pd["mediana_a"] <= 0.8 * pd["mediana_b"] and pd["p_a_mniejsze"] < 0.01 and ("C2" in out and out["C2"]["PD_przed"] < out["C2"]["PD_za"])
        v["iii"] = bool(inter and inter["warunek"])
        t1, t2 = pt.get("PARA_przed|JEDEN"), pt.get("PARA_przed|PARA_za")
        v["iv"] = bool(t1 and t2 and t1["srednia_roznica_b_minus_a"] > 0 and t1["p_a_lepsze"] < 0.05 and t2["srednia_roznica_b_minus_a"] > 0 and t2["p_a_lepsze"] < 0.05)
        v["a"] = a1["mediana_a"] >= 0.9 * min(a1["mediana_b"], a2["mediana_b"])
        v["b"] = all(out["J_mediana_po_d"]["JEDEN"][d] <= out["J_mediana_po_d"]["PARA_przed"][d] for d in (7, 8, 9))
        v["c"] = zj["mediana_a"] <= 0.8 * zj["mediana_b"] and zj["p_a_mniejsze"] < 0.01 and abs(a1["mediana_a"] - a1["mediana_b"]) < 0.1 * abs(a1["mediana_b"])
        v["werdykt"] = "POTWIERDZONE" if all(v[k] for k in ("i", "ii", "iii", "iv")) else "ODRZUCONE" if any(v[k] for k in ("a", "b", "c")) else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    f = D / f"analysis_{stage}.json"
    json.dump(out, open(f, "w"), indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps({k: out[k] for k in ("nachylenie_mediana", "J_mediana_po_d", "porownania_nachylen", "interakcja", "werdykt")}, indent=1, ensure_ascii=False, default=str))
    print("próby po zmianie (mediana razem, osiągnęło):", {L: (t["razem"]["mediana"], t["razem"]["osiagnelo"], t["razem"]["n"]) for L, t in T.items()})
    print("testy prób:", {k: (round(x["srednia_roznica_b_minus_a"], 2), x["p_a_lepsze"]) for k, x in pt.items()})
    print("kontrole pary:", out.get("kontrole_pary"), "C2:", out.get("C2"))


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
