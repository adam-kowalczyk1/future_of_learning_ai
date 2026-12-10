"""Pracownia, etap 1 — analiza. Użycie: .venv/bin/python scripts/PRAC_E1_analyze.py <tag> [<tag> …]  → logs/PRAC/analysis_e1_<tag>.json
Tabela: uczeń × kanał → pole na A i B, odsetek bez kryterium, pytania, koszt; różnica różnic (B − A) względem tego samego ucznia bez kanału."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p  # noqa: E402

OUT = ROOT / "logs" / "PRAC" / "e1"
sr = lambda x: None if len(x) == 0 else float(np.mean(x))
WARSTWY = ("T0", "T1", "T2", "T3a", "T3b", "T4", "G+")
OSOBNE = ("KOLEJNOSC", "LICZBA", "MIEJSCE")  # jak w src/sim/pracownia_b.py: pozostałe cztery rodziny dają się zapisać atomami innych
POROWNANIA = (("LLM_ELIM:brak", "LLM_GOLY:brak"), ("LLM_ELIM:brak", "BAYES_EIG:brak"), ("LLM_ELIM:brak", "WYCZERPUJACY:brak"), ("LLM_ELIM:slownik", "LLM_ELIM:brak"), ("LLM_ELIM:przemieszane", "LLM_ELIM:brak"))


def rangi(v):
    """Rangi ze średnią dla remisów (korelacja rangowa bez scipy)."""
    u, odw, ile = np.unique(v, return_inverse=True, return_counts=True)
    return (np.cumsum(ile) - (ile - 1) / 2)[odw]


def wczytaj(tag):
    return [json.loads(f.read_text()) for f in sorted(OUT.glob(f"{tag}_*.json"))]


def opis(S, k):
    d = [s[k]["proby_do_kryterium"] for s in S]
    return dict(n=len(S), pole=sr([s[k]["pole"] for s in S]), bez_kryterium=sr([x is None for x in d]), ruchy_z_kryterium=sr([x for x in d if x is not None]), pytan=sr([s[k]["pytan"] for s in S]),
                perseweracje=sr([s[k]["perseweracje"] for s in S]), niewazne=sr([s[k]["niewazne"] for s in S]), wywolan=sr([s[k]["wywolan"] for s in S]), usd=sr([s[k]["usd"] for s in S]),
                s_modelu=sr([s[k]["s_modelu"] for s in S]), czas_s=sr([s[k]["czas_s"] for s in S]))


def pary(S, a, b, f):
    """Średnia po ziarnach różnicy f(sesja) między warunkami a i b (te same prawa), test znakowy po ziarnach."""
    d = collections.defaultdict(lambda: collections.defaultdict(dict))
    for s in S:
        w = (s["uczen"], s["kanal"])
        if w in (a, b):
            d[s["seed"]][s["para"]][w] = f(s)
    r = [np.mean([v[a] - v[b] for v in p.values() if a in v and b in v]) for p in d.values() if any(a in v and b in v for v in p.values())]
    return dict(sign_flip_p(np.array(r)), dodatnie=int((np.array(r) > 0).sum())) if len(r) > 1 else dict(srednia=sr(r), n_par=len(r))


def analiza(tag):
    S = wczytaj(tag)
    war = sorted({(s["uczen"], s["kanal"]) for s in S})
    wyn = dict(tag=tag, sesji=len(S), ziarna=sorted({s["seed"] for s in S}), usd=sum(s["A"]["usd"] + s["B"]["usd"] for s in S), warunki={})
    for u, k in war:
        X = [s for s in S if (s["uczen"], s["kanal"]) == (u, k)]
        G = [s for s in X if s["skad"] != "G+"]
        wyn["warunki"][f"{u}:{k}"] = dict(A_G=opis(G, "A"), B_po_G=opis(G, "B"), A_Gplus=opis([s for s in X if s["skad"] == "G+"], "A"), A_gleb={str(g): opis([s for s in G if s["gleb"] == g], "A") for g in (1, 2, 3)},
                                         usd=sum(s["A"]["usd"] + s["B"]["usd"] for s in X), godzin_modelu=sum(s["A"]["s_modelu"] + s["B"]["s_modelu"] for s in X) / 3600)
    # układ warstwowy: każda warstwa nowości osobno (T0 … T4, G⁺), z indeksem pokrycia i wynikiem znormalizowanym: 0 = LOSOWY (pole 0), 1 = BAYES_EIG bez kanału na tych samych prawach
    wyn["warstwy"] = {}
    for u, k in war:
        X = [s for s in S if (s["uczen"], s["kanal"]) == (u, k)]
        for w in WARSTWY:
            Y = [s for s in X if s["skad"] == w]
            if Y:
                o = opis(Y, "A")
                o.update(B_pole=sr([s["B"]["pole"] for s in Y]), pokrycie=sr([s["pokrycie"] for s in Y if "pokrycie" in s]), pokrycie_lit=sr([s["pokrycie_lit"] for s in Y if "pokrycie_lit" in s]))
                o["z_kryterium"] = sum(s["A"]["proby_do_kryterium"] is not None for s in Y)
                if w == "T4":
                    o["osobna_rodzina"], o["wyrazalna_rodzina"] = (sr([s["A"]["pole"] for s in Y if (s["rodzina_T4"] in OSOBNE) == t]) for t in (True, False))
                wyn["warstwy"].setdefault(f"{u}:{k}", {})[w] = o
    # R4: korelacja rangowa indeksu pokrycia (po literałach) z polem na A w warstwach, gdzie indeks się zmienia
    wyn["pokrycie_a_pole"] = {}
    for u, k in war:
        Y = [(s["pokrycie_lit"], s["A"]["pole"]) for s in S if (s["uczen"], s["kanal"]) == (u, k) and s["skad"] in ("T0", "T2", "T3a", "T3b") and "pokrycie_lit" in s]
        if len(Y) > 3:
            x, y = (rangi(np.array(v, float)) for v in zip(*Y))
            if x.std() > 0 and y.std() > 0:
                rho, rng = float(np.corrcoef(x, y)[0, 1]), np.random.default_rng(0)
                wyn["pokrycie_a_pole"][f"{u}:{k}"] = dict(rho=rho, p_permutacyjne=float(np.mean([abs(np.corrcoef(rng.permutation(x), y)[0, 1]) >= abs(rho) for _ in range(5000)])), n=len(Y))
    odn = wyn["warstwy"].get("BAYES_EIG:brak", {})
    for v in wyn["warstwy"].values():
        for w, o in v.items():
            o["znormalizowany"] = o["pole"] / odn[w]["pole"] if w in odn and odn[w]["pole"] else None
    wyn["roznice_warstwy"] = {f"{a} − {b}": {w: pary([s for s in S if s["skad"] == w], tuple(a.split(":")), tuple(b.split(":")), lambda s: s["A"]["pole"]) for w in WARSTWY}
                              for a, b in POROWNANIA if a in wyn["warstwy"] and b in wyn["warstwy"]}
    wyn["roznice"] = {}
    for u, k in war:
        if k != "brak" and (u, "brak") in war:
            g = lambda s: s["skad"] != "G+"
            wyn["roznice"][f"{u}:{k} − {u}:brak"] = dict(A=pary([s for s in S if g(s)], (u, k), (u, "brak"), lambda s: s["A"]["pole"]), B=pary([s for s in S if g(s)], (u, k), (u, "brak"), lambda s: s["B"]["pole"]),
                                                         roznica_roznic=pary([s for s in S if g(s)], (u, k), (u, "brak"), lambda s: s["B"]["pole"] - s["A"]["pole"]))
    # werdykty i reguły z prerejestracji (Iteracja 106)
    ma = lambda *w: all((x, y) in war for x, y in w)
    G, E, L, BE = [s for s in S if s["skad"] != "G+"], ("LLM_ELIM", "brak"), ("LLM_GOLY", "brak"), ("BAYES_EIG", "brak")
    wyn["werdykty"] = {}
    if ma(E, L):
        x = pary(G, E, L, lambda s: s["A"]["pole"])
        wyn["werdykty"]["1_eliminacja"] = dict(x, wynik="POTWIERDZONE" if x["srednia"] >= 0.05 and x["p_dwustronne"] < 0.05 else "ODRZUCONE" if x["srednia"] <= 0.025 else "NIEROZSTRZYGNIĘTE")
    r = wyn["roznice"]
    sl, pm = (r.get(f"LLM_ELIM:{k} − LLM_ELIM:brak", {}).get("roznica_roznic") for k in ("slownik", "przemieszane"))
    if sl and pm and "p_dwustronne" in sl and "p_dwustronne" in pm:
        poz = lambda x: x["srednia"] > 0 and x["p_dwustronne"] < 0.05
        wyn["werdykty"]["2_kanal"] = dict(slownik=sl, przemieszane=pm, wynik="POTWIERDZONE" if poz(sl) and not poz(pm) else "ODRZUCONE" if sl["srednia"] <= 0 or pm["srednia"] >= sl["srednia"] else "NIEROZSTRZYGNIĘTE")
    for n, u in (("R2_BAYES−ELIM", E), ("R2_BAYES−GOLY", L)):
        if ma(u, BE):
            x = pary(G, BE, u, lambda s: s["A"]["pole"])
            wyn["werdykty"][n] = dict(x, zachodzi=bool(x["srednia"] >= 0.10 and x["p_dwustronne"] < 0.05))
    if ma(("LLM_ELIM", "slownik"), ("LLM_ELIM", "przemieszane")):  # słownik wobec kontroli: czy liczy się treść wiadomości
        wyn["werdykty"]["slownik−przemieszane"] = {k: pary(G, ("LLM_ELIM", "slownik"), ("LLM_ELIM", "przemieszane"), lambda s, k=k: s[k]["pole"]) for k in ("A", "B")}
    for n, x in wyn["werdykty"].items():
        print("WERDYKT/REGUŁA", n, json.dumps(x, ensure_ascii=False))
    (ROOT / "logs" / "PRAC" / f"analysis_e1_{tag}.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
    print(f"== {tag}: {len(S)} sesji, ziarna {wyn['ziarna']}, {wyn['usd']:.2f} USD")
    for w, v in wyn["warunki"].items():
        a, b, p = v["A_G"], v["B_po_G"], v["A_Gplus"]
        f = lambda x: "—" if x is None else f"{x:.3f}"
        print(f"{w:28s} A: pole {f(a['pole'])} bez {f(a['bez_kryterium'])} pyt {f(a['pytan'])} | B: pole {f(b['pole'])} bez {f(b['bez_kryterium'])} | G+: bez {f(p['bez_kryterium'])} (n {p['n']}) | "
              f"gł. 1/2/3: {' / '.join(f(v['A_gleb'][g]['pole']) for g in '123')} | n {a['n']} | {v['usd']:.2f} USD, {v['godzin_modelu']:.2f} h modelu, wyw./prawo {f(a['wywolan'])}, nieważne {f(a['niewazne'])}")
    for w, v in wyn["warstwy"].items():
        print(f"WARSTWY {w:28s}", " | ".join(f"{x} {f(o['pole'])} (bez {f(o['bez_kryterium'])}, n {o['n']})" for x, o in v.items()))
    for w, v in wyn["roznice"].items():
        print("RÓŻNICA", w, {k: (None if x.get("srednia") is None else round(x["srednia"], 3), x.get("p_dwustronne") and round(x["p_dwustronne"], 4), x.get("n_par")) for k, x in v.items()})
    return wyn


if __name__ == "__main__":
    for t in sys.argv[1:]:
        analiza(t)
