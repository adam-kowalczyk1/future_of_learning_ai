"""Pracownia, wersja 0b — analiza: przestrzeń, strojenie, bieg główny, testy generatora, warstwy.
Użycie: .venv/bin/python scripts/PRAC_E0b_analyze.py [tau]  → logs/PRAC/analysis_e0b.json"""
import collections
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def modul(nazwa):
    spec = importlib.util.spec_from_file_location(nazwa, ROOT / "scripts" / f"{nazwa}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


A0, E = modul("PRAC_E0_analyze"), modul("PRAC_E0b")
opis, roznica, sr, LOGI, B = A0.opis, A0.roznica, A0.sr, E.LOGI, E.B
ZAKRESY = A0.G.ZAKRESY
TAU = (0.1, 0.2, 0.34, 0.5, 0.67, 0.9)


def wczytaj(tag, tau):
    return [s for f in sorted(LOGI.glob(f"{tag}_tau{tau}_s*.json")) for s in json.loads(f.read_text())["sesje"]]


def ruchy(S, k="A"):
    """Jak opis(), plus: w ilu sesjach kryterium padło w ≤ 5 ruchach i przy pierwszych trzech próbach."""
    d = [s[k]["proby_do_kryterium"] for s in S]
    return dict(opis(S, k), do_5_ruchow=sr([x is not None and x <= 5 for x in d]), w_3_ruchach=sr([x == 3 for x in d]), max_z_kryterium=max([x for x in d if x is not None], default=None))


if __name__ == "__main__":
    P, wyn = E.przestrzen(), {}
    wyn["przestrzen"] = dict(P.liczby, praw_razem=len(P.z), praw_gl_1_2=P.n12, bity=math.log2(len(P.z)), bity_gl_1_2=math.log2(P.n12), p_max=B.P_MAX, pytan_mozliwych=len(B.QTR), wypelnien=B.N_WYP)
    print("PRZESTRZEŃ", json.dumps(wyn["przestrzen"], ensure_ascii=False))
    kom = lambda s: "G+" if s["skad"] == "G+" else f"g{s['gleb']} {ZAKRESY[s['zakres']]}"
    wyn["stroj"] = {}
    for tau in TAU:
        S = [s for s in wczytaj("strojb", tau) if s["uczen"] == "BAYES_EIG"]
        if S:
            wyn["stroj"][str(tau)] = dict(G=ruchy([s for s in S if s["skad"] == "G"]), G_plus=ruchy([s for s in S if s["skad"] == "G+"]), B=ruchy(S, "B"))
            print("STRÓJ tau", tau, {k: (round(v["pole"], 4), round(v["cenzurowane"], 3), round(v["pytan"], 2)) for k, v in wyn["stroj"][str(tau)].items()})
    tau = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
    S = wczytaj("mainb", tau)
    if S:
        ucz, G_ = sorted({s["uczen"] for s in S}), lambda s: s["skad"] == "G"
        gl = lambda g: (lambda s: s["skad"] == "G" and s["gleb"] == g)
        wyn["main"] = dict(tau=tau, ziarna=sorted({s["seed"] for s in S}), sesji=len(S),
                           A={u: {k: ruchy([s for s in S if s["uczen"] == u and kom(s) == k]) for k in sorted({kom(s) for s in S})} for u in ucz},
                           A_gleb={u: {str(g): ruchy([s for s in S if s["uczen"] == u and gl(g)(s)]) for g in (1, 2, 3)} for u in ucz},
                           A_razem_G={u: ruchy([s for s in S if s["uczen"] == u and G_(s)]) for u in ucz}, B_po_G={u: ruchy([s for s in S if s["uczen"] == u and G_(s)], "B") for u in ucz},
                           od_nowa={u: sr([s["od_nowa"] for s in S if s["uczen"] == u and G_(s)]) for u in ucz},
                           roznice={f"{a} − {b} ({k}, {n})": roznica(S, a, b, k, f) for a, b, k, n, f in [
                               ("BAYES_EIG", "BAYES_MAP", "A", "G", G_), ("BAYES_EIG", "WYCZERPUJACY", "A", "G", G_), ("BAYES_MAP", "WYCZERPUJACY", "A", "G", G_),
                               ("BAYES_EIG", "BAYES_MAP", "A", "gł. 1", gl(1)), ("BAYES_EIG", "BAYES_MAP", "A", "gł. 2", gl(2)), ("BAYES_EIG", "BAYES_MAP", "A", "gł. 3", gl(3)),
                               ("BAYES_EIG", "BAYES_EIG_BEZ_PRIORA_ZMIANY", "B", "po G", G_), ("BAYES_EIG", "BAYES_MAP", "B", "po G", G_)]})
        for u in ucz:
            print("MAIN A", u, {k: (v["proby_sr_z_kryterium"] and round(v["proby_sr_z_kryterium"], 2), round(v["cenzurowane"], 3), round(v["pytan"], 2)) for k, v in wyn["main"]["A"][u].items()})
            a, b = wyn["main"]["A_razem_G"][u], wyn["main"]["B_po_G"][u]
            print("     A na G: pole", round(a["pole"], 3), "cenz", round(a["cenzurowane"], 3), "≤5 ruchów", round(a["do_5_ruchow"], 3), "w 3", round(a["w_3_ruchach"], 3),
                  "| B po G: pole", round(b["pole"], 3), "cenz", round(b["cenzurowane"], 3), "persew", round(b["perseweracje"], 3), "| ops/prawo A:", round(a["ops"]))
        for k, v in wyn["main"]["roznice"].items():
            print("RÓŻNICA pola", k, v and (round(v["srednia"], 4), "p dwustr.", round(v["p_dwustronne"], 4), "dodatnie", v["dodatnie"], "z", v["n_par"]))
    f = LOGI / "generator_b.json"
    if f.exists():
        Gn = [g for g in json.loads(f.read_text()) if "prawo" in g]
        wyn["generator"] = {}
        for k in sorted({g["komorka"] for g in Gn}) + ["razem"]:
            x = [g for g in Gn if k in (g["komorka"], "razem")]
            m = lambda kl, fn=np.mean: float(fn([g[kl] for g in x if g[kl] is not None]))
            wyn["generator"][k] = dict(praw=len(x), poprawnych_sr=m("poprawnych_sr"), poprawnych_min=m("poprawnych_min", min), p_losowy_sr=m("p_losowy"), p_losowy_max=m("p_losowy", max), kryterium_losowy_sr=m("kryterium_losowy"),
                                       kryterium_losowy_max=m("kryterium_losowy", max), ponad_1_na_10000=m("kryterium_losowy", lambda v: np.mean(np.array(v) > 1e-4)), asekuracja_sr=m("asekuracja_sr"),
                                       asekuracja_ponad_pol=m("asekuracja_ponad_pol"), zywych_po_przykladzie=m("zywych_po_przykladzie"))
            print("GENERATOR", k, {a: (b if b is None else float(f"{b:.4g}")) for a, b in wyn["generator"][k].items()})
    f = LOGI / "losowy_symulacja_b.json"
    if f.exists():
        wyn["losowy_symulacja"] = json.loads(f.read_text())
        print("LOSOWY symulacja", wyn["losowy_symulacja"])
    wyn["warstwy_liczba_praw"] = {B.OSOBNE[r]: dict(zip(B.ETYKIETY, np.bincount(B.podzial(P, rot=r), minlength=len(B.ETYKIETY)).tolist())) for r in range(3)}
    print("WARSTWY", wyn["warstwy_liczba_praw"])
    (LOGI / "analysis_e0b.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
