"""Pracownia, etap 1 — rozbiór po biegu głównym (eksploracyjny, poza prerejestracją): gdzie zatrzymują się uczniowie z modelem. Wynik: logs/PRAC/e1_rozbior.json.
Prawdę uznaję za „zaproponowaną”, gdy ocalała hipoteza ma ten sam zakres i tę samą tablicę prawdy co prawo."""
import collections
import json
import re
import sys

import numpy as np

import PRAC_E1 as M
import PRAC_E1_analyze as A

N2I = {M.nazwa_literalu(i): i for i in range(M.K)}
WZ = re.compile("|".join(re.escape(n) for n in sorted((n for n in N2I if not n.startswith("NIE ")), key=len, reverse=True)))


def tab(opis):
    """(zakres, skrót tablicy prawdy) z opisu prawa w składni gramatyki; None dla wyrażeń Pythona i G⁺."""
    if ": " not in opis or opis.split(":")[0] not in M.ZAKRESY:
        return None
    z, r = opis.split(": ", 1)
    r = WZ.sub(lambda m: f" L[{N2I[m.group(0)]}] ", r)
    r = re.sub(r"\bNIE\b", "~", re.sub(r"\bLUB\b", "|", re.sub(r"\bI\b", "&", r)))
    return z, eval(r, {"L": M.LIT, "__builtins__": {}}).tobytes()


if __name__ == "__main__":
    S = [s for s in A.wczytaj("main") if s["uczen"] in M.Z_MODELEM]
    G = [s for s in S if s["skad"] != "G+"]
    wyn = {}
    for k in ("brak", "slownik", "przemieszane"):
        c = collections.Counter()
        for s in [s for s in G if (s["uczen"], s["kanal"]) == ("LLM_ELIM", k)]:
            for cz in "AB":
                x, h = s[cz], tab(s[cz]["prawo"])
                assert h is not None, s[cz]["prawo"]
                zap = [o for r in x["ruchy"] for o in r.get("hipotezy", [])]
                mial, kryt = any(tab(o) == h for o in dict.fromkeys(zap)), x["proby_do_kryterium"] is not None
                c["praw"] += 1; c["prawda_zaproponowana"] += mial; c["kryterium"] += kryt; c["kryterium_z_prawda"] += kryt and mial; c["kryterium_bez_prawdy"] += kryt and not mial
                c["prawda_a_brak_kryterium"] += mial and not kryt
                c["ruchow"] += len(x["ruchy"]); c["ruchow_na_oslep"] += sum(r["rodzaj"] == "gotowe" and r.get("szansa") is None for r in x["ruchy"])
                c["na_oslep_po_limicie"] += sum(r.get("szansa") is None and r.get("wolan_w_epoce", 0) >= 15 for r in x["ruchy"])
                c["limit_15_wyczerpany"] += max(r.get("wolan_w_epoce", 0) for r in x["ruchy"]) >= 15
                if not kryt:
                    c["ruchow_bez_kryt"] += len(x["ruchy"]); c["na_oslep_bez_kryt"] += sum(r.get("szansa") is None for r in x["ruchy"])
        wyn[f"LLM_ELIM:{k}"] = dict(c)
    E, L = ("LLM_ELIM", "brak"), ("LLM_GOLY", "brak")
    wyn["ELIM−GOLY"] = {cz: A.pary(G, E, L, lambda s, cz=cz: s[cz]["pole"]) for cz in "AB"}
    wyn["GOLY_B−A"] = A.pary([dict(s, uczen=s["uczen"] + cz, A=s[cz]) for s in G for cz in "AB" if s["uczen"] == "LLM_GOLY"], ("LLM_GOLYB", "brak"), ("LLM_GOLYA", "brak"), lambda s: s["A"]["pole"])
    P = M.przestrzen()
    wyn["pole_wg_zakresu"] = {f"{u}:{k}": {z: [len(v), float(np.mean(v))] for zi, z in enumerate(M.ZAKRESY) if (v := [s["A"]["pole"] for s in G if (s["uczen"], s["kanal"]) == (u, k) and s["zakres"] == zi])} for u, k in sorted({(s["uczen"], s["kanal"]) for s in G})}
    r = [(x["pewnosc"], x["przewidywanie"] == ("TAK" if x["lampa"] else "NIE"), x["lampa"]) for s in G if s["uczen"] == "LLM_GOLY" for cz in "AB" for x in s[cz]["ruchy"] if x["rodzaj"] == "gotowe" and x.get("przewidywanie")]
    wyn["GOLY_przewidywania"] = dict(n=len(r), pewnosc=float(np.mean([x[0] for x in r])), trafne=float(np.mean([x[1] for x in r])), lampa_TAK=float(np.mean([bool(x[2]) for x in r])))
    (M.LOGI / "e1_rozbior.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
    print(json.dumps(wyn, ensure_ascii=False, indent=1))
