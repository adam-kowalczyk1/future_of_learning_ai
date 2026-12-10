"""Pracownia, etap 0 — analiza: wielkość przestrzeni, strojenie, uczniowie (bieg główny), warstwy, testy generatora, test nowości.
Użycie: .venv/bin/python scripts/PRAC_E0_analyze.py [tau]  → logs/PRAC/analysis_e0.json"""
import collections
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import sign_flip_p  # noqa: E402

spec = importlib.util.spec_from_file_location("PRAC_E0", ROOT / "scripts" / "PRAC_E0.py")
E0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E0)
G, LOGI, P = E0.G, E0.LOGI, E0.przestrzen()
sr = lambda x: None if len(x) == 0 else float(np.mean(x))


def wczytaj(tag, tau):
    return [s for f in sorted(LOGI.glob(f"{tag}_tau{tau}_s*.json")) for s in json.loads(f.read_text())["sesje"]]


def opis(S, k="A"):
    d = [s[k]["proby_do_kryterium"] for s in S]
    ok = [x for x in d if x is not None]
    return dict(n=len(S), proby_sr_z_kryterium=sr(ok), proby_mediana=None if len(ok) * 2 <= len(d) else float(np.median([x if x is not None else 99 for x in d])), cenzurowane=1 - len(ok) / max(len(d), 1),
                pole=sr([s[k]["pole"] for s in S]), pytan=sr([s[k]["pytan"] for s in S]), trafien_na_probe=sr([s[k]["trafien"] / max(s[k]["prob_gotowe"], 1) for s in S]),
                perseweracje=sr([s[k]["perseweracje"] for s in S]), ops=sr([s[k]["ops"] for s in S]))


def roznica(S, a, b, k="A", filtr=lambda s: True):
    """Pole (a − b) w parach po ziarnie: średnia po prawach ziarna, test znakowy po ziarnach."""
    d = collections.defaultdict(lambda: collections.defaultdict(list))
    for s in S:
        if filtr(s) and s["uczen"] in (a, b):
            d[s["seed"]][s["uczen"]].append(s[k]["pole"])
    r = [np.mean(v[a]) - np.mean(v[b]) for v in d.values() if a in v and b in v]
    return dict(sign_flip_p(np.array(r)), dodatnie=int((np.array(r) > 0).sum())) if len(r) > 1 else None


def nowosc():
    """Każda rodzina wobec reszty gramatyki: (1) kompresja wspólna / osobna (≤ 0,5 = zbyt podobne); (2) jaka część atomów rodziny
    ma tablicę prawdy równą formule głębokości ≤ 2 z literałów POZOSTAŁYCH rodzin (wtedy „nowa rodzina” to w istocie nowe złożenie)."""
    fam = np.array([m["rodzina"] for m in G.META])
    neg = np.array([m["neg"] for m in G.META])
    out = {}
    for r in G.RODZINY:
        inne = np.flatnonzero(fam != r)
        i, j = np.triu_indices(len(inne), 1)
        I, J, F = np.concatenate([inne, inne[i], inne[i]]), np.concatenate([inne, inne[j], inne[j]]), np.concatenate([np.zeros(len(inne), int), np.ones(len(i), int), 2 * np.ones(len(i), int)])
        H = np.concatenate([G.skrot_tablic(G.prawda(G.LIT, I[a:a + 4000], J[a:a + 4000], J[a:a + 4000], F[a:a + 4000])) for a in range(0, len(I), 4000)])
        swoje = np.flatnonzero((fam == r) & ~neg)
        out[r] = dict(atomow=len(swoje), kompresja=G.nowosc_kompresja(G.LIT[fam == r], G.LIT[fam != r]), wyrazalne_gl2=float(np.isin(G.skrot_tablic(G.LIT[swoje]), H).mean()))
    return out


if __name__ == "__main__":
    wyn = {}
    gra = P.gra
    wyn["przestrzen"] = dict(literalow=G.K, atomow_wg_rodziny=dict(collections.Counter(m["rodzina"] for m in G.META if not m["neg"])), zapisow=P.surowe,
                            klas={str(g): int((P.g == g).sum()) for g in (1, 2)}, roznych_tablic={str(g): int((P.g == g).sum()) // 3 for g in (1, 2)},
                            grywalne={f"g{g} {G.ZAKRESY[z]}": int((gra & (P.g == g) & (P.z == z)).sum()) for g in (1, 2) for z in range(3)}, grywalne_razem=int(gra.sum()), bity_grywalne=math.log2(gra.sum()),
                            grywalne_gl1_wg_rodziny=dict(collections.Counter(G.META[i]["rodzina"] for i in P.i[gra & (P.g == 1)])))
    print("PRZESTRZEŃ", json.dumps(wyn["przestrzen"], ensure_ascii=False))
    wyn["stroj"] = {}
    for tau in (0.34, 0.5, 0.67, 0.9):
        S = [s for s in wczytaj("stroj", tau) if s["uczen"] == "BAYES_EIG"]
        if S:
            wyn["stroj"][str(tau)] = dict(G=opis([s for s in S if s["skad"] == "G"]), G_plus=opis([s for s in S if s["skad"] == "G+"]))
            print("STRÓJ tau", tau, {k: (round(v["pole"], 4), v["cenzurowane"], round(v["pytan"], 2)) for k, v in wyn["stroj"][str(tau)].items()})
    tau = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
    S = wczytaj("main", tau)
    if S:
        et = G.podzial(P, rot=0)
        ip = G.indeks_pokrycia(P, et)
        ucz = sorted({s["uczen"] for s in S})
        kom = lambda s: "G+" if s["skad"] == "G+" else f"g{s['gleb']} {G.ZAKRESY[s['zakres']]}"
        wyn["main"] = dict(tau=tau, ziarna=sorted({s["seed"] for s in S}), A={u: {k: opis([s for s in S if s["uczen"] == u and kom(s) == k]) for k in sorted({kom(s) for s in S})} for u in ucz},
                           A_razem_G={u: opis([s for s in S if s["uczen"] == u and s["skad"] == "G"]) for u in ucz}, B={u: opis([s for s in S if s["uczen"] == u], "B") for u in ucz},
                           B_po_G={u: opis([s for s in S if s["uczen"] == u and s["skad"] == "G"], "B") for u in ucz},
                           warstwy={u: {w: dict(opis([s for s in S if s["uczen"] == u and s["skad"] == "G" and et[s["a"]] == w]), indeks_pokrycia_sr=sr([ip[s["a"]] for s in S if s["uczen"] == u and s["skad"] == "G" and et[s["a"]] == w]))
                                        for w in sorted(set(et.values()))} for u in ("BAYES_EIG", "WYCZERPUJACY")},
                           roznice={f"{a} − {b} ({k}{', ' + n if n else ''})": roznica(S, a, b, k, f) for a, b, k, n, f in [
                               ("BAYES_EIG", "BAYES_MAP", "A", "G", lambda s: s["skad"] == "G"), ("BAYES_EIG", "WYCZERPUJACY", "A", "G", lambda s: s["skad"] == "G"),
                               ("BAYES_EIG", "BAYES_EIG_BEZ_WIEDZY_O_GENERATORZE", "A", "G", lambda s: s["skad"] == "G"), ("WYCZERPUJACY", "WYCZERPUJACY_BEZ_WIEDZY_O_GENERATORZE", "A", "G", lambda s: s["skad"] == "G"),
                               ("BAYES_EIG", "BAYES_EIG_BEZ_PRIORA_ZMIANY", "B", "po G", lambda s: s["skad"] == "G"), ("BAYES_EIG", "BAYES_MAP", "A", "G+", lambda s: s["skad"] == "G+")]})
        for u in ucz:
            print("MAIN A", u, {k: (v["proby_sr_z_kryterium"] and round(v["proby_sr_z_kryterium"], 2), round(v["cenzurowane"], 3), round(v["pytan"], 2)) for k, v in wyn["main"]["A"][u].items()})
            b = wyn["main"]["B_po_G"][u]
            print("     B po G:", b["proby_sr_z_kryterium"] and round(b["proby_sr_z_kryterium"], 2), "cenz", round(b["cenzurowane"], 3), "persew", round(b["perseweracje"], 3), "| ops/prawo A:", round(wyn["main"]["A_razem_G"][u]["ops"]))
        for k, v in wyn["main"]["roznice"].items():
            print("RÓŻNICA pola", k, v and (round(v["srednia"], 4), "p dwustr.", round(v["p_dwustronne"], 4), "dodatnie", v["dodatnie"], "z", v["n_par"]))
        for w, v in wyn["main"]["warstwy"]["BAYES_EIG"].items():
            print("WARSTWA", w, "n", v["n"], "próby", v["proby_sr_z_kryterium"] and round(v["proby_sr_z_kryterium"], 2), "cenz", round(v["cenzurowane"], 3), "pokrycie", v["indeks_pokrycia_sr"], "| WYCZ", wyn["main"]["warstwy"]["WYCZERPUJACY"][w]["proby_sr_z_kryterium"])
        wyn["warstwy_liczba_praw"] = {str(r): dict(collections.Counter(G.podzial(P, rot=r).values())) for r in range(7)}
        print("WARSTWY liczba praw (rotacja 0):", wyn["warstwy_liczba_praw"]["0"])
    f = LOGI / "generator.json"
    if f.exists():
        Gn = json.loads(f.read_text())
        wyn["generator"] = {}
        for k in sorted({g["komorka"] for g in Gn}):
            x = [g for g in Gn if g["komorka"] == k]
            m = lambda kl, fn=np.mean: None if any(g[kl] is None for g in x) else float(fn([g[kl] for g in x]))
            wyn["generator"][k] = dict(praw=len(x), poprawnych_sr=m("poprawnych_sr"), poprawnych_max=m("poprawnych_max", max), roznych_min=m("roznych_min", min), p_losowy=m("p_losowy"), kryterium_losowy_max=m("kryterium_losowy", max),
                                       p_slepy=m("p_slepy"), kryterium_slepy_sr=m("kryterium_slepy"), kryterium_slepy_max=m("kryterium_slepy", max), asekuracja_liczba_sr=m("asekuracja_liczba_sr"),
                                       asekuracja_liczba_max=m("asekuracja_liczba_max", max), asekuracja_waga_sr=m("asekuracja_waga_sr"), asekuracja_ponad_pol=m("asekuracja_ponad_pol"), zywych_po_1_rundzie=m("zywych_po_1_rundzie"))
            print("GENERATOR", k, {a: (b if b is None else round(b, 5)) for a, b in wyn["generator"][k].items()})
    f = LOGI / "losowy_symulacja.json"
    if f.exists():
        wyn["losowy_symulacja"] = json.loads(f.read_text())
        print("LOSOWY symulacja", wyn["losowy_symulacja"])
    wyn["nowosc"] = nowosc()
    for r, v in wyn["nowosc"].items():
        print("NOWOŚĆ", r, {a: round(b, 3) for a, b in v.items()})
    (LOGI / "analysis_e0.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
