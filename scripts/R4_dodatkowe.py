"""R4: opis obok kryteriów (NIEZAREJESTROWANE, tylko opisowo) → logs/R4/dodatkowe_<etap>.json.
(a) pole pod krzywą liczone względem własnego poziomu sprzed zmiany, (b) zysk od oceny 0 do 300, (c) pole osobno dla każdej zmiany."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("R4a", Path(__file__).with_name("R4_analyze.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

PARY = (("C_PIEC", "BK_ZAMR"), ("C_PIEC", "B_JEDEN"), ("C_PIEC", "A_KOREKTA"), ("C_PIEC", "C_LOS"), ("C_SZUM", "C_PIEC"), ("C_SZUM", "C_LOS"), ("C_LOS", "B_JEDEN"), ("B_JEDEN", "BK_ZAMR"), ("C_PIEC", "POMIESZANE"))
MIARY = dict(pole=A.pole, pole_wzgledem_wlasnego_przed=lambda o: A.pole(o) - o["przed"]["sukces"], zysk_0_do_300=lambda o: o["po"][str(o["oceny"][-1])]["sukces"] - o["po"]["0"]["sukces"],
             przed=lambda o: o["przed"]["sukces"], zaraz_po=lambda o: o["po"]["0"]["sukces"], po_300=lambda o: o["po"][str(o["oceny"][-1])]["sukces"])
etap = sys.argv[1] if len(sys.argv) > 1 else "main"
out = {}
for b in A.BODIES:
    R = {u: {zm: [A.wczytaj(etap, b, zm, u, s) for s in A.ZIARNA[etap]] for zm in A.ZMIANY} for u in A.UCZNIOWIE}
    assert all(o is not None for u in R for zm in R[u] for o in R[u][zm]), f"{b}: brak wyników"
    ob = out[b] = dict(srednie={}, testy={}, odch_miedzy_ziarnami={})
    V = {m: {u: {zm: np.array([f(o) for o in R[u][zm]]) for zm in A.ZMIANY} for u in A.UCZNIOWIE} for m, f in MIARY.items()}
    for m in MIARY:
        ob["srednie"][m] = {u: {str(zm): round(float(V[m][u][zm].mean()), 4) for zm in A.ZMIANY} | {"obie": round(float(np.mean([V[m][u][zm] for zm in A.ZMIANY])), 4)} for u in A.UCZNIOWIE}
    ob["odch_miedzy_ziarnami"] = {u: round(float(np.std(np.mean([V["pole"][u][zm] for zm in A.ZMIANY], 0), ddof=1)), 4) for u in A.UCZNIOWIE}
    for m in ("pole", "pole_wzgledem_wlasnego_przed", "zysk_0_do_300"):
        for a_, b_ in PARY:
            for zm in A.ZMIANY + ("obie",):
                if m == "pole" and zm == "obie":
                    continue  # to jest test zarejestrowany (analysis_<etap>.json)
                d = np.mean([V[m][a_][z] - V[m][b_][z] for z in A.ZMIANY], 0) if zm == "obie" else V[m][a_][zm] - V[m][b_][zm]
                t = A.sign_flip_p(d)
                ob["testy"][f"{m}: {a_} - {b_} (zmiana {zm})"] = dict(srednia=round(float(d.mean()), 4), p_jednostronne=t["p_jednostronne"], dodatnie=int((d > 0).sum()), n=len(d))
    ob["czas_h"] = round(sum(o["czas_s"] for u in R for zm in R[u] for o in R[u][zm]) / 3600, 2)
(A.D / f"dodatkowe_{etap}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
for b in out:
    print("---", b, "czas", out[b]["czas_h"], "h")
    for m in ("przed", "zaraz_po", "po_300", "pole", "pole_wzgledem_wlasnego_przed", "zysk_0_do_300"):
        print(f"  {m}: " + ", ".join(f"{u} {v['0.5']:.3f}/{v['2.0']:.3f}" for u, v in out[b]["srednie"][m].items()))
    for k, t in out[b]["testy"].items():
        if "obie" in k or k.startswith("pole:"):
            print(f"  {k}: {t['srednia']:+.3f} p={t['p_jednostronne']:.4f} ({t['dodatnie']}/{t['n']})")
