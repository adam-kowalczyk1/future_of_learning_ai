"""Pracownia, etap 2 — analiza. Użycie: .venv/bin/python scripts/PRAC_E2_analyze.py <tag> → logs/PRAC/analysis_e2_<tag>.json
Gra × świat × uczeń: pole, bez kryterium, ruchy niewykonane przez ramię, porażki przez wykonanie (lampa byłaby zielona, gdyby ruch się udał); zgodność trybu idealnego z tekstem."""
import collections
import json
import sys

import numpy as np

import PRAC_E2 as E

tag = sys.argv[1]
S = [json.loads(f.read_text()) for f in sorted(E.OUT.glob(f"{tag}_*.json"))]
R = {(s["gra"], s["swiat"], s["uczen"], s["seed"], s["para"]): s for s in S}
slad = lambda s: [[(r["rodzaj"], r["osiagniete"], r["odpowiedz"]) for r in s[c]["ruchy"]] for c in "AB"]
zg = collections.Counter((k[0], slad(R[k]) == slad(R[(k[0], "tekst", *k[2:])])) for k in R if k[1] == "idealny")
wyn = dict(tag=tag, sesji=len(S), ziarna=sorted({s["seed"] for s in S}), idealny_jak_tekst={g: [zg[g, True], zg[g, True] + zg[g, False]] for g in ("pracownia", "lampa")}, warunki={})
for g, sw, u in sorted({k[:3] for k in R}):
    X = [s for s in S if (s["gra"], s["swiat"], s["uczen"]) == (g, sw, u)]
    n, p = [x for s in X if s["skad"] != "G+" for x in (s["A"], s["B"])], [s["A"] for s in X if s["skad"] == "G+"]
    x = n + [s["B"] for s in X if s["skad"] == "G+"] + p
    l = collections.Counter()
    for y in x:
        l.update(y["liczniki"])
    pr = [y for s in X for c in "AB" for y in [s[c]]]
    wyn["warunki"][f"{g}:{sw}:{u}"] = o = dict(praw_G=len(n), pole_G=float(np.mean([y["pole"] for y in n])), bez_kryterium_G=float(np.mean([y["proby_do_kryterium"] is None for y in n])), g_plus_z_kryterium=[sum(y["proby_do_kryterium"] is not None for y in p), len(p)],
                                              pytan=float(np.mean([y["pytan"] for y in n])), wazen=float(np.mean([y["wazen"] for y in n])), ruchow=sum(len(y["ruchy"]) for y in x), niewykonanych=sum(y["ruchow_niewykonanych"] for y in x),
                                              nieudanych_prob=sum(y["nieudane_proby"] for y in x), przez_wykonanie=sum(y["nieudane_przez_wykonanie"] for y in x), pick=l["pick"], nieudane_pick=l["nieudane_pick"], nieudane_place=l["nieudane_place"],
                                              czas_symulacji_h=sum(y["czas_symulacji_s"] for y in x) / 3600, czas_zegara_min=sum(y["czas_s"] for y in x) / 60)
    print(f"{g:9s} {sw:8s} {u:13s} pole {o['pole_G']:.3f} bez {o['bez_kryterium_G']:.2f} | G+ {o['g_plus_z_kryterium']} | pyt {o['pytan']:.1f} waga {o['wazen']:.1f} | niewykonane {o['niewykonanych']}/{o['ruchow']} | porażki {o['nieudanych_prob']}, przez wykonanie {o['przez_wykonanie']} | pick {o['nieudane_pick']}/{o['pick']} place {o['nieudane_place']} | sym {o['czas_symulacji_h']:.1f} h, zegar {o['czas_zegara_min']:.0f} min")
print("tryb idealny = tekst:", wyn["idealny_jak_tekst"])
(E.M.LOGI / f"analysis_e2_{tag}.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
