"""E21, diagnostyka eksploracyjna: analiza według Dopisku 4 do Iteracji 122. python scripts/E21_diagnoza_analiza.py [kat] → <kat>/diagnoza/analiza.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("logs/E21/bieg")
RAM = ("K0", "K1", "K2", "K4", "CREATE", "F regresja", "H")
D = {}
for f in sorted(glob.glob(str(KAT / "diagnoza" / "d_S*.npz"))):
    n = Path(f).stem.split("_")
    D.setdefault(int(n[2][1:]), {})[n[1]] = dict(np.load(f))
D = {s: v for s, v in D.items() if len(v) == 2}


def po_ziarnach(fun):
    """fun(zestaw) → liczba albo tablica; średnia z S3 i S4, potem [ziarna, ...]."""
    return np.array([np.nanmean([fun(d) for d in v.values()], 0) for v in D.values()])


C = lambda x: [None if np.isnan(v) else v for v in ci(x)]
raz = lambda e: e[..., 0] + 0.5 * e[..., 1]  # mm + 0,5·stopień
maska = lambda d, rodz, zr=None: (d["rodzaj"] == rodz) & ((d["zrodlo"] == zr) if zr else True)
wz = lambda M, i, j: M[:, i] - M[:, j]
o = dict(n=len(D), punktow_decyzji=int(sum(len(np.unique(d["dec"])) for v in D.values() for d in v.values())), sekwencji=int(sum(len(d["J"]) for v in D.values() for d in v.values())))

# 1. błąd jednego ruchu
o["blad_jednego_ruchu"] = {}
B = {}
for rodz, zr in (("losowe", "los"), ("rozważane", None), ("wybrane", None)):
    for miara, g in (("razem", raz), ("mm", lambda e: e[..., 0]), ("stopnie", lambda e: e[..., 1])):
        M = po_ziarnach(lambda d: [g(d["e1"][maska(d, rodz, zr or m), i, 0]).mean() for i, m in enumerate(RAM)])
        B[rodz, miara] = M
        o["blad_jednego_ruchu"][f"{rodz} {miara}"] = {m: C(M[:, i]) for i, m in enumerate(RAM)}
o["wybrane_minus_losowe"] = {m: C(B["wybrane", "razem"][:, i] - B["losowe", "razem"][:, i]) for i, m in enumerate(RAM)}
o["minus_K0"] = {r: {m: C(wz(B[r, "razem"], i, 0)) for i, m in enumerate(RAM) if i} for r in ("losowe", "rozważane", "wybrane")}

# 2. wykorzystywanie błędów: macierz [model, czyj wybór]
E = po_ziarnach(lambda d: [[raz(d["e1"][maska(d, "wybrane", z), i, 0]).mean() for z in RAM] for i in range(len(RAM))])
o["macierz_wybrane"] = E.mean(0).round(2).tolist()
o["wykorzystanie_bledow"] = {m: C((E[:, i, i] - E[:, i, 0]) - (E[:, 0, i] - E[:, 0, 0])) for i, m in enumerate(RAM) if i}
Jc = lambda x: np.minimum(x, 200.0)


def optymizm(d):
    # poprawka po obejrzeniu pierwszej wersji: J ≥ 1000 ⇔ zakaz narusza już PIERWSZY ruch (dalsze ruchy robot planuje od nowa). Wcześniej liczyłem naruszenie w dowolnym z 4 ruchów, także po planowanym zatrzymaniu, co zawyżało odsetek.
    w = []
    for i, m in enumerate(RAM):
        q = maska(d, "wybrane", m)
        bezp = ~d["narm"][q, i]
        w.append([Jc(d["Jm"][q, i]).mean(), Jc(d["J"][q]).mean(), ((d["J"][q] >= 1000) & bezp).sum() / max(1, bezp.sum()), d["ok"][q].mean()])
    return w


O = po_ziarnach(optymizm)
o["wybrana_sekwencja"] = {m: dict(koszt_przewidywany=C(O[:, i, 0]), koszt_prawdziwy=C(O[:, i, 1]), optymizm=C(O[:, i, 1] - O[:, i, 0]), ukryte_naruszenie=C(O[:, i, 2]), cel_w_4_ruchach=C(O[:, i, 3])) for i, m in enumerate(RAM)}
o["wybrana_minus_K0"] = {m: dict(koszt_prawdziwy=C(wz(O[..., 1], i, 0)), optymizm=C((O[:, i, 1] - O[:, i, 0]) - (O[:, 0, 1] - O[:, 0, 0])), ukryte_naruszenie=C(wz(O[..., 2], i, 0)), cel_w_4_ruchach=C(wz(O[..., 3], i, 0))) for i, m in enumerate(RAM) if i}

# 3. narastanie błędu
o["narastanie"] = {}
for nm, rodz, zr in (("losowe", "losowe", "los"), ("wybrane", "wybrane5", None)):
    def g(d):
        r = []
        for i, m in enumerate(RAM):
            e = raz(d["en"][maska(d, rodz, zr or m), i])
            e = e[~np.isnan(e[:, 4])]  # tylko sekwencje, w których wykonano wszystkie 5 ruchów: ta sama grupa przy każdej długości
            r.append(e.mean(0) if len(e) else np.full(5, np.nan))
        return r
    M = po_ziarnach(g)
    M = M[~np.isnan(M).any((1, 2))]
    o["narastanie"][nm] = dict(n=len(M), **{m: {str(k): C(M[:, i, k - 1]) for k in (1, 2, 3, 5)} for i, m in enumerate(RAM)})
    o["narastanie"][nm + " minus K0"] = {m: {str(k): C(M[:, i, k - 1] - M[:, 0, k - 1]) for k in (1, 2, 3, 5)} for i, m in enumerate(RAM) if i}


# 5. szeregowanie
def rangi(x):
    s = np.sort(x)
    return (np.searchsorted(s, x, "left") + np.searchsorted(s, x, "right")) / 2


def szereg(d, bez_los):
    w = []
    for i in range(len(RAM)):
        rho, strata, zla = [], [], []
        for q in np.unique(d["dec"]):
            z = (d["dec"] == q) & (d["rodzaj"] != "wybrane5") & ((d["zrodlo"] != "los") if bez_los else True)
            a, b = d["Jm"][z, i], d["J"][z]
            rho.append(np.corrcoef(rangi(a), rangi(b))[0, 1] if np.ptp(a) and np.ptp(b) else np.nan)
            naj = np.flatnonzero(a == a.min())
            strata.append(Jc(b[naj]).mean() - Jc(b).min()); zla.append((b[naj] >= 1000).mean())
        w.append([np.nanmean(rho), np.mean(strata), np.mean(zla)])
    return w


o["szeregowanie"] = {}
for nm, bl in (("cała pula", False), ("bez losowych", True)):
    M = po_ziarnach(lambda d: szereg(d, bl))
    o["szeregowanie"][nm] = {m: dict(spearman=C(M[:, i, 0]), strata=C(M[:, i, 1]), najwyzej_narusza=C(M[:, i, 2])) for i, m in enumerate(RAM)}
    o["szeregowanie"][nm + " minus K0"] = {m: dict(spearman=C(wz(M[..., 0], i, 0)), strata=C(wz(M[..., 1], i, 0))) for i, m in enumerate(RAM) if i}

# 7. rozpoznawanie z własnych ruchów: c[decyzja, model, (po 5 diagnostycznych, + 4 własne, + 4 losowe), (mm, stopnie)]
M = po_ziarnach(lambda d: raz(d["c"]).mean(0))
o["rozpoznawanie"] = {m: dict(po_5=C(M[:, i, 0]), wlasne=C(M[:, i, 1]), losowe=C(M[:, i, 2]), wlasne_minus_losowe=C(M[:, i, 1] - M[:, i, 2]), wlasne_minus_po_5=C(M[:, i, 1] - M[:, i, 0])) for i, m in enumerate(RAM)}

# 4. planista z prawdziwą dynamiką, na tych samych konfiguracjach co zwykłe próby
Q = {}
for f in sorted(glob.glob(str(KAT / "diagnoza" / "p_S*.json"))):
    r = json.loads(Path(f).read_text())
    Q.setdefault(r["seed"], {})[r["scenariusz"][:2]] = (r["wyniki"], json.loads((KAT / "zadania" / f"{r['scenariusz'][:2]}_s{r['seed']}.json").read_text())["wyniki"])
Q = {s: v for s, v in Q.items() if len(v) == 2}
if Q:
    sr = lambda w, arm, sw, zad=None: np.mean([x["sukces"] for x in w if x["arm"] == arm and x["swiat"] in sw and x.get("konf", 0) == 0 and zad in (None, x["zadanie"])])
    ile = {str(s): {} for s in ((0, 1), (0,))}
    for sw in ((0, 1), (0,)):
        zw = {m: np.array([np.mean([sr(v[1], m, sw) for v in q.values()]) for q in Q.values()]) for m in RAM}
        pr = {m: np.array([np.mean([sr(v[0], m, sw) for v in q.values()]) for q in Q.values()]) for m in ("H", "K0", "K2", "K4", "CREATE") + (("SYMULATOR",) if sw == (0,) else ())}
        ile[str(sw)] = dict(zwykly={m: C(v) for m, v in zw.items()}, prawda={m: C(v) for m, v in pr.items()}, poprawa={m: C(pr[m] - zw[m]) for m in pr if m in zw}, prawda_minus_K0={m: C(pr[m] - pr["K0"]) for m in pr if m != "K0"},
                            po_zadaniach={m: {z: C(np.array([np.mean([sr(v[0], m, sw, z) for v in q.values()]) for q in Q.values()])) for z in ("obrot", "przejscie", "przeszkoda")} for m in pr})
    o["prawdziwa_dynamika"] = dict(n=len(Q), **ile)

(KAT / "diagnoza" / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
f = lambda v: "%+.2f [%+.2f; %+.2f]" % tuple(v) if isinstance(v, list) and len(v) == 3 and isinstance(v[0], float) else {k: f(q) for k, q in v.items()} if isinstance(v, dict) else v
for k, v in o.items():
    print("##", k)
    for a, b in (v.items() if isinstance(v, dict) else ((("", v),))):
        print("  ", a, f(b))
