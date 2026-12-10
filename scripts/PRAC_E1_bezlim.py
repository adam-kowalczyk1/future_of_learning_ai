"""Pracownia, Iteracja 106b: model z eliminacją BEZ limitu zapytań wobec wersji z limitem 15 (te same prawa: G⁺, T4, T0; 12 ziaren). Wynik: logs/PRAC/e1_bezlim.json."""
import json

import numpy as np

import PRAC_E1 as M
import PRAC_E1_analyze as A
from PRAC_E1_rozbior import tab

W = ("T0", "T4", "G+")
S = {"bez limitu": A.wczytaj("bezlim")}
main = [s for s in A.wczytaj("main") if s["skad"] in W and s["kanal"] == "brak"]
S |= {n: [s for s in main if s["uczen"] == u] for n, u in (("z limitem 15", "LLM_ELIM"), ("goły model", "LLM_GOLY"), ("BAYES_EIG", "BAYES_EIG"))}
kl = lambda s: (s["seed"], s["para"])
G = lambda s: ([s["A"]] if s["skad"] != "G+" else []) + [s["B"]]  # prawa z gramatyki w sesji (5 na ziarno)
wyn = {}
for n, X in S.items():
    assert len(X) == 36 and [(s["a"], s["b"]) for s in sorted(X, key=kl)] == [(s["a"], s["b"]) for s in sorted(S["bez limitu"], key=kl)], n
    w = dict(pole_G=float(np.mean([x["pole"] for s in X for x in G(s)])), bez_kryterium_G=float(np.mean([x["proby_do_kryterium"] is None for s in X for x in G(s)])),
             warstwy={f"{k} {c}": dict(pole=float(np.mean([s[c]["pole"] for s in X if s["skad"] == k])), z_kryterium=int(sum(s[c]["proby_do_kryterium"] is not None for s in X if s["skad"] == k))) for k in W for c in "AB"},
             g_plus_z_kryterium=int(sum(s["A"]["proby_do_kryterium"] is not None for s in X if s["skad"] == "G+")), usd=float(sum(s[c]["usd"] for s in X for c in "AB")), wywolan_na_prawo=float(np.mean([s[c]["wywolan"] for s in X for c in "AB"])))
    if n in ("bez limitu", "z limitem 15"):
        ost = lambda r: r["rodzaj"] == "gotowe" and r.get("szansa") is None
        for nazwa, wyb in (("wszystkie", lambda s, c: True), ("G", lambda s, c: not (s["skad"] == "G+" and c == "A")), ("G+", lambda s, c: s["skad"] == "G+" and c == "A")):
            r = [x for s in X for c in "AB" if wyb(s, c) for x in s[c]["ruchy"]]
            w[f"na_oslep_{nazwa}"] = dict(ruchow=len(r), na_oslep=sum(map(ost, r)), odsetek=float(np.mean([ost(x) for x in r])))
        p = [(s[c], tab(s[c]["prawo"])) for s in X for c in "AB" if not (s["skad"] == "G+" and c == "A")]
        w["prawda_zaproponowana"] = [int(sum(any(tab(o) == h for o in {o for r in x["ruchy"] for o in r.get("hipotezy", [])}) for x, h in p)), len(p)]
    wyn[n] = w
d = {n: {s: np.mean([x["pole"] for q in X if q["seed"] == s for x in G(q)]) for s in range(12)} for n, X in S.items()}
por = lambda a, b: (lambda r: dict(A.sign_flip_p(r), dodatnie=int((r > 0).sum()), zero=int((r == 0).sum())))(np.array([d[a][s] - d[b][s] for s in range(12)]))
wyn["roznice"] = {f"bez limitu − {b}": por("bez limitu", b) for b in ("z limitem 15", "goły model", "BAYES_EIG")}
x = wyn["roznice"]["bez limitu − z limitem 15"]
wyn["werdykt_106b"] = dict(x, wynik="POTWIERDZONE" if x["srednia"] >= 0.05 and x["p_dwustronne"] < 0.05 else "ODRZUCONE" if x["srednia"] <= 0.025 else "NIEROZSTRZYGNIĘTE")
a, b = ({kl(s): s for s in S[n]} for n in ("bez limitu", "z limitem 15"))
wyn["zmiana_kryterium_na_prawach_G"] = dict(zyskane=sum(x["proby_do_kryterium"] is not None and y["proby_do_kryterium"] is None for k in a for x, y in zip(G(a[k]), G(b[k]))), stracone=sum(x["proby_do_kryterium"] is None and y["proby_do_kryterium"] is not None for k in a for x, y in zip(G(a[k]), G(b[k]))))
wyn["nowe_usd"] = float(sum(map(float, (M.LOGI / "bezlim_usd.txt").read_text().split())))
wyn["G+_sesje"] = [dict(seed=s["seed"], prawo=s["A"]["prawo"], kryterium=s["A"]["proby_do_kryterium"], trafien=s["A"]["trafien"], python_ocalale=sorted({o for r in s["A"]["ruchy"] for o in r.get("hipotezy", []) if o.startswith("python")})[:5]) for s in S["bez limitu"] if s["skad"] == "G+"]
(M.LOGI / "e1_bezlim.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
for n in S:
    print(n, json.dumps(wyn[n], ensure_ascii=False))
for k in ("roznice", "werdykt_106b", "zmiana_kryterium_na_prawach_G", "nowe_usd"):
    print(k, json.dumps(wyn[k], ensure_ascii=False))
for g in wyn["G+_sesje"]:
    print(g)
