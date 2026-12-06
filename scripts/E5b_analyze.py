"""Analiza E5b według plans/E5b.json (napisana przed biegiem głównym). Użycie: E5b_analyze.py [pilot|main] → logs/E5b/analysis_<etap>.json

Komórka = (ciało, M); miara główna: J w zakresie (d 4–6, wszystkie tarcia) na celu ruchomym w zerowym strzale. „Bije o próg”:
stosunek median ≤ 0,90 i p < 0,01 (sign_flip_p, jednostronne, pary po ziarnie). Werdykt na komórkach rdzenia {C1, C2} × {10, 100}.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p, summarize

D = ROOT / "logs" / "E5b"
LEARNERS = ("OSOBNO", "RAZEM_pelne", "RAZEM_odciete", "WYKONAWCA_SAM", "JEDEN", "KLASYKA")
PAIRS = ("OSOBNO", "RAZEM_pelne", "RAZEM_odciete")
CORE = (("C1", 10), ("C1", 100), ("C2", 10), ("C2", 100))
IN_D, SLOPE_D = (4, 5, 6), (4, 5, 6, 7, 8, 9)


def cell(g, d, task, suffix=""):
    ks = [k for k in g if k.startswith(f"d{d}_b") and k.endswith(f"_{task}{suffix}")]
    return float(np.mean([g[k] for k in ks]))


def main(stage="main"):
    seeds = [100, 101] if stage == "pilot" else list(range(12))
    out, v_cells = {"etap": stage, "ziarna": seeds, "komorki": {}}, {}
    for body in ("C1", "C2"):
        for M in (10, 25, 100):
            G = {}
            for L in LEARNERS:
                fs = [D / f"E5b_{body}_{L}_M{M}_s{s}.json" for s in seeds]
                if all(f.exists() for f in fs):
                    G[L] = [json.load(open(f))["grid"] for f in fs]
            if not G:
                continue
            J = {L: np.array([np.mean([cell(g, d, "moving") for d in IN_D]) for g in v]) for L, v in G.items()}
            Js = {L: np.array([np.mean([cell(g, d, "static") for d in IN_D]) for g in v]) for L, v in G.items()}
            S = {L: np.array([np.polyfit(SLOPE_D, [cell(g, d, "moving") for d in SLOPE_D], 1)[0] for g in v]) for L, v in G.items()}
            med = lambda x: round(float(np.median(x)), 5)
            c = {"J_ruchomy": {L: med(x) for L, x in J.items()}, "J_nieruchomy": {L: med(x) for L, x in Js.items()},
                 "nachylenie": {L: med(x) for L, x in S.items()}, "testy": {}}
            for a in ("RAZEM_pelne", "RAZEM_odciete", "OSOBNO"):
                for b in LEARNERS:
                    if a != b and a in J and b in J:
                        r = float(np.median(J[a]) / np.median(J[b]))
                        p = sign_flip_p(J[b] - J[a])["p_jednostronne"]
                        c["testy"][f"{a}<{b}"] = {"stosunek": round(r, 4), "p": p, "bije_o_prog": bool(r <= 0.90 and p < 0.01),
                                                  "nachylenie_stosunek": round(float(np.median(S[a]) / np.median(S[b])), 4),
                                                  "p_nachylenie": sign_flip_p(S[b] - S[a])["p_jednostronne"]}
            pairs = [L for L in PAIRS if L in Js]
            if len(pairs) > 1:  # kontrola negatywna: na celu nieruchomym pary w granicach 5%
                m = [np.median(Js[L]) for L in pairs]
                c["kontrola_negatywna_rozrzut_par"] = round(float(max(m) / min(m)), 4)
            kc = {}
            for L in PAIRS:
                if L in G:
                    kc[L] = {s: round(float(np.median([np.mean([cell(g, d, "moving", "_" + s) for d in IN_D]) for g in G[L]]) / np.median(J[L])), 4)
                             for s in ("ciety", "atrapy")}
            c["kanal_przeciety_i_atrapy_stosunek"] = kc
            sw = {}
            for L in PAIRS:
                fs = [D / f"swap_E5b_{body}_{L}_M{M}_s{s}.json" for s in seeds]
                if L in J and all(f.exists() for f in fs):
                    js = np.array([np.mean([cell(json.load(open(f))["grid"], d, "moving") for d in IN_D]) for f in fs])
                    sw[L] = {"kara_mediana": round(float(np.median(js / J[L])), 4), "kary": [round(float(x), 4) for x in js / J[L]]}
            c["zamiana_partnera"] = sw
            A = {}
            for L in LEARNERS:
                fs = [D / f"adapt_E5b_{body}_{L}_M{M}_s{s}.json" for s in seeds]
                if all(f.exists() for f in fs):
                    rs = [json.load(open(f)) for f in fs]
                    A[L] = {"proby": [r["proby_do_kryterium"] for r in rs], "J1": [r["curve"][1] for r in rs], "pole": [float(np.mean(r["curve"])) for r in rs]}
            c["proby_po_zmianie"] = {L: summarize(a["proby"], 10) | {"J1_mediana": med(a["J1"]), "pole_mediana": med(a["pole"])} for L, a in A.items()}
            if "RAZEM_pelne" in A:
                tr = lambda L: np.array([11 if x is None else x for x in A[L]["proby"]])
                c["proby_testy"] = {f"RAZEM_pelne<{b}": {"proby_srednia_roznica": round(float((tr(b) - tr("RAZEM_pelne")).mean()), 3),
                                                         "p_proby": sign_flip_p(tr(b) - tr("RAZEM_pelne"))["p_jednostronne"],
                                                         "p_pole": sign_flip_p(np.array(A[b]["pole"]) - np.array(A["RAZEM_pelne"]["pole"]))["p_jednostronne"]}
                                    for b in A if b != "RAZEM_pelne"}
            out["komorki"][f"{body}_M{M}"] = c
            if (body, M) in CORE and all(k in c["testy"] for k in ("RAZEM_pelne<OSOBNO", "RAZEM_pelne<RAZEM_odciete", "RAZEM_pelne<JEDEN")):
                t = c["testy"]
                v_cells[f"{body}_M{M}"] = {"bije_wszystkie_trzy": t["RAZEM_pelne<OSOBNO"]["bije_o_prog"] and t["RAZEM_pelne<RAZEM_odciete"]["bije_o_prog"] and t["RAZEM_pelne<JEDEN"]["bije_o_prog"],
                                           "bije_OSOBNO_lub_odciete": t["RAZEM_pelne<OSOBNO"]["bije_o_prog"] or t["RAZEM_pelne<RAZEM_odciete"]["bije_o_prog"]}
    v = {"komorki_rdzenia": v_cells}
    if len(v_cells) == len(CORE):
        n_all = sum(x["bije_wszystkie_trzy"] for x in v_cells.values())
        any_win = any(x["bije_OSOBNO_lub_odciete"] for x in v_cells.values())
        v["werdykt"] = "POTWIERDZONE" if n_all >= 3 else "ODRZUCONE" if not any_win else "NIEROZSTRZYGNIĘTE"
    out["werdykt"] = v
    D.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(D / f"analysis_{stage}.json", "w"), indent=1, ensure_ascii=False)
    for k, c in out["komorki"].items():
        print(k, "J ruchomy", c["J_ruchomy"])
        print("   nachylenie", c["nachylenie"], "| nieruchomy", c["J_nieruchomy"])
        print("   RAZEM_pelne:", {b: (x["stosunek"], x["p"]) for b, x in c["testy"].items() if b.startswith("RAZEM_pelne<")})
        print("   zamiana", {L: x["kara_mediana"] for L, x in c["zamiana_partnera"].items()}, "| kanał/atrapy", c["kanal_przeciety_i_atrapy_stosunek"])
        print("   próby", {L: (x["mediana"], x["osiagnelo"], x["J1_mediana"]) for L, x in c["proby_po_zmianie"].items()})
    print("werdykt", v)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["main"]))
