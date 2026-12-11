"""Podsumowanie logs/PRAC/gplus_analiza.json → logs/PRAC/gplus_podsumowanie.json (tabela do raportu)."""
import collections
import itertools
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import numpy as np  # noqa: E402

import PRAC_E1 as M  # noqa: E402
from src.sim.pracownia import LIT, TR  # noqa: E402

W = json.loads((M.LOGI / "gplus_analiza.json").read_text())
prob = np.random.default_rng(1).permutation(len(TR))[:4096]
L = LIT[:, prob]
g12 = {L[i].tobytes() for i in range(len(L))} | {t.tobytes() for i, j in itertools.combinations(range(len(L)), 2) for t in (L[i] & L[j], L[i] | L[j])}


def w_gramatyce(r):
    """Reguła osobno dla każdej linii, której formuła jest jednym albo dwoma warunkami z listy (głębokość 3 nie sprawdzana → dolna granica)."""
    if not r.get("po_liniach"):
        return False
    h, t = M.HipPython(r["tekst"]), TR[prob]
    f = h.plansze(np.stack([t, t, t], 1) if r["po_liniach"] == "wiersz" else np.stack([t, t, t], 2))
    return f.tobytes() in g12


wyn = {}
for nazwa, wyb in (("z limitem 15 (36 sesji)", lambda w: w["tag"] == "main"), ("bez limitu (12 sesji)", lambda w: w["tag"] == "bezlim")):
    S = [w for w in W if wyb(w)]
    py = [dict(r, sesja=(w["kanal"], w["seed"])) for w in S for r in w["propozycje"] if r["python"]]
    c = collections.Counter()
    for r in py:
        l = r["los"].split(":")[0]
        c[l if l != "ocalała" else "ocalała: sprawdzona próbą i obalona" if r["probowana"] and r["odpadla"] else "ocalała: niesprawdzona (nie dała się zagrać albo skończył się budżet)" if not r["probowana"] else "ocalała: sprawdzona, żywa do końca"] += 1
        r["gram"] = w_gramatyce(r) if "po_liniach" in r else None
    wyn[nazwa] = dict(sesji=len(S), propozycji_wszystkich=sum(len(w["propozycje"]) for w in S), jako_spoza_listy=len(py), sesji_z_taka=len({r["sesja"] for r in py}), w_tym_i_tak_w_gramatyce_co_najmniej=sum(bool(r["gram"]) for r in py),
                      osobno_dla_kazdej_linii=sum(bool(r.get("po_liniach")) for r in py), prawdziwych=sum(bool(r.get("rowna_prawdzie")) for r in py), losy=dict(c), sesji_z_lampa_TAK_w_probie=sum(w["trafien"] > 0 for w in S))
print(json.dumps(wyn, ensure_ascii=False, indent=1))
(M.LOGI / "gplus_podsumowanie.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
for w in W:
    for r in w["propozycje"]:
        if r["python"] and r["los"] == "ocalała" and (not r["probowana"]):
            print("niesprawdzona:", w["tag"], w["kanal"], w["seed"], "ruch", r["ruch"], "odpadła", r["odpadla"], r["tekst"][:150])
