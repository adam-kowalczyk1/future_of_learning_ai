"""E22-0, część C: analiza według PREREG Iteracja 123, Dopisek 1. python scripts/E22_wybor_analiza.py [kat] → <kat>/analiza.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT, MOD = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/E22/wybor"), Path("logs/E21/bieg/zadania")
T = ("prosta statystyka", "wielkość oceniona", "wielkość idealna", "kierunek oceniony", "kierunek idealny", "ranking", "pierwszy ruch", "weryfikacja 16")
ZAD, CAP = ("obrot", "przejscie", "przeszkoda"), 200.0


def wczytaj(p):
    D = {}
    for f in sorted(KAT.glob(f"{p}_S*.json")):
        r = json.loads(f.read_text()); D.setdefault(r["seed"], {})[r["scenariusz"][:2]] = r
    return {s: v for s, v in D.items() if len(v) == 2}


rangi = lambda x: (np.searchsorted(np.sort(x), x, "left") + np.searchsorted(np.sort(x), x, "right")) / 2
rho = lambda a, b: float(np.corrcoef(rangi(a), rangi(b))[0, 1]) if np.ptp(a) and np.ptp(b) else np.nan
o = {}
U = wczytaj("u")
if U:  # C1: prawdziwy koszt wszystkich 16 propozycji
    KTO = ("obecny", *T[:-1])

    def pula(r):
        d = [q for p in r["wyniki"] for q in p["dec"]]
        w = []
        for t in KTO:
            x = []
            for q in d:
                J, oc = np.minimum(q["J"], CAP), np.array(q[t]); k = int(np.argmin(oc))
                x.append((J[k] - J.min(), rho(oc, J), J[k] >= CAP))
            w.append(np.nanmean(x, 0))
        los = np.mean([np.minimum(q["J"], CAP).mean() - np.minimum(q["J"], CAP).min() for q in d])
        return np.array(w), los, np.mean([min(q["J"]) >= CAP for q in d])
    R = [[pula(r) for r in v.values()] for v in U.values()]
    A = np.array([np.mean([x[0] for x in v], 0) for v in R])
    o["pula"] = dict(n=len(U), decyzji=sum(len(p["dec"]) for v in U.values() for r in v.values() for p in r["wyniki"]),
                     strata={t: ci(A[:, i, 0]) for i, t in enumerate(KTO)}, strata_minus_obecny={t: ci(A[:, i, 0] - A[:, 0, 0]) for i, t in enumerate(KTO) if i},
                     korelacja_rang={t: ci(A[:, i, 1]) for i, t in enumerate(KTO)}, wybrana_z_kosztem_powyzej_200={t: ci(A[:, i, 2]) for i, t in enumerate(KTO)},
                     strata_losowego_wyboru=ci(np.array([np.mean([x[1] for x in v]) for v in R])), wszystkie_16_zle=ci(np.array([np.mean([x[2] for x in v]) for v in R])))
    o["nauka"] = {k: [float(np.mean(x)), float(np.min(x)), float(np.max(x))] for k in ("r2_rankingu", "zysk_kierunku", "nauka_s", "przyklady") for x in [[r[k] for v in U.values() for r in v.values()]]}
W = wczytaj("w")
if W:  # C2: pełne próby
    KTO = ("obecny", *T)
    st = {(s, sc): [q for q in json.loads((MOD / f"{sc}_s{s}.json").read_text())["wyniki"] if q["arm"] == "CREATE" and q["konf"] == 0 and q["swiat"] < 4] for s, v in W.items() for sc in v}
    assert all(len(x) == 12 for x in st.values()) and all(sum(q["tryb"] == t for q in r["wyniki"]) == 12 for v in W.values() for r in v.values() for t in T)

    def zb(co, zad=None):
        f = lambda w: np.mean([q[co] for q in w if zad in (None, q["zadanie"])])
        return np.array([np.mean([[f(st[s, sc])] + [f([q for q in r["wyniki"] if q["tryb"] == t]) for t in T] for sc, r in v.items()], 0) for s, v in W.items()])
    S, i = zb("sukces"), KTO.index
    d = lambda a, b: ci(S[:, i(a)] - S[:, i(b)])
    o["proby"] = dict(n=len(W), prob_na_wariant=24 * len(W), sukces={t: ci(S[:, i(t)]) for t in KTO}, minus_obecny={t: d(t, "obecny") for t in T}, minus_prosta={t: d(t, "prosta statystyka") for t in T[1:]},
                      po_zadaniach={z: {t: ci(zb("sukces", z)[:, i(t)]) for t in KTO} for z in ZAD}, naruszenie={t: ci(zb("naruszenie")[:, i(t)]) for t in KTO}, pchniec={t: ci(zb("pchniec")[:, i(t)]) for t in KTO})
    pot = lambda t: bool(o["proby"]["minus_obecny"][t][0] >= 0.05 and o["proby"]["minus_obecny"][t][1] > 0)
    # „nie gorsza od prostej statystyki”: przedział różnicy nie leży w całości poniżej zera
    dzis = lambda t: bool(o["proby"]["minus_obecny"][t][1] > 0 and o["proby"]["minus_prosta"][t][2] >= 0)
    o["odczyt"] = {"wielkość": dict(potencjal=pot("wielkość idealna"), osiagalna_dzis=dzis("wielkość oceniona")), "kierunek": dict(potencjal=pot("kierunek idealny"), osiagalna_dzis=dzis("kierunek oceniony")),
                   "ranking": dict(potencjal_weryfikacja_16=pot("weryfikacja 16"), osiagalna_dzis=dzis("ranking"))}
(KAT / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
f = lambda v: "%+.3f [%+.3f; %+.3f]" % tuple(v) if isinstance(v, (list, tuple)) and len(v) == 3 else {k: f(q) for k, q in v.items()} if isinstance(v, dict) else v
for k, v in o.items():
    for a, b in v.items():
        print(k, a, f(b))
