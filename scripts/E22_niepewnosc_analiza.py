"""E22-0: analiza według PREREG Iteracja 123. python scripts/E22_niepewnosc_analiza.py [kat] → <kat>/analiza.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("logs/E22/diagnoza")
MOD = Path("logs/E21/bieg/zadania")
U = ("stała", "proces", "odległość", "pamięć", "połączona")
ROD, ZAD = ("losowe", "rozważane", "wybrane"), ("obrot", "przejscie", "przeszkoda")


def wczytaj(p):
    D = {}
    for f in sorted(glob.glob(str(KAT / f"{p}_S*.json"))):
        r = json.loads(Path(f).read_text())
        D.setdefault(r["seed"], {})[r["scenariusz"][:2]] = r
    return {s: v for s, v in D.items() if len(v) == 2}


def rangi(x):
    s = np.sort(x)
    return (np.searchsorted(s, x, "left") + np.searchsorted(s, x, "right")) / 2


def rho(a, b):
    return float(np.corrcoef(rangi(a), rangi(b))[0, 1]) if np.ptp(a) and np.ptp(b) else 0.0


def auc(x, y):
    """Szansa, że losowy przypadek z y = 1 ma większe x niż losowy przypadek z y = 0."""
    x, y = np.asarray(x, float), np.asarray(y, bool)
    if y.all() or not y.any():
        return np.nan
    a, b = x[y][:, None], x[~y][None]
    return float((a > b).mean() + 0.5 * (a == b).mean())


def po_ziarnach(D, fun):
    return np.array([np.nanmean([fun(r) for r in v.values()], 0) for v in D.values()])


C = lambda x: ci(np.asarray(x)[~np.isnan(x)])
D, o = wczytaj("d"), {}
if D:
    W = [q for v in D.values() for r in v.values() for q in r["proby"]]
    o.update(n=len(D), prob=len(W), zgodnych_z_E21=int(sum(q["zgodne"] for q in W)), decyzji=int(sum(x["rodz"] == "wybrane" for q in W for x in q["dec"])))
    o["najlepsza_z_zycia"] = {nm: int(sum(r["wlasne"]["naj"] == nm for v in D.values() for r in v.values())) for nm in U[1:]}
    bl = lambda x: x["mm"] + 0.5 * x["st"]
    wyb = lambda r, rodz: [x for q in r["proby"] for x in q["dec"] if x["rodz"] == rodz]
    for rodz in ROD:
        M = po_ziarnach(D, lambda r: [rho(np.array([x["u"][nm] for x in wyb(r, rodz)]), np.array([bl(x) for x in wyb(r, rodz)])) for nm in U])
        N = po_ziarnach(D, lambda r: rho(np.array([x["u"][r["wlasne"]["naj"]] for x in wyb(r, rodz)]), np.array([bl(x) for x in wyb(r, rodz)])))
        o.setdefault("korelacja", {})[rodz] = {**{nm: C(M[:, i]) for i, nm in enumerate(U) if i}, "najlepsza": C(N), "proces − odległość": C(M[:, 1] - M[:, 2]), "pamięć − odległość": C(M[:, 3] - M[:, 2])}
        o.setdefault("blad", {})[rodz] = dict(mm=C(po_ziarnach(D, lambda r: np.mean([x["mm"] for x in wyb(r, rodz)]))), stopnie=C(po_ziarnach(D, lambda r: np.mean([x["st"] for x in wyb(r, rodz)]))))
        K = po_ziarnach(D, lambda r: [[np.mean([x["z"][nm] <= r["prog"][nm][k] for x in wyb(r, rodz)]) for k in range(3)] for nm in U])
        o.setdefault("pokrycie", {})[rodz] = {nm: {p: C(K[:, i, k]) for k, p in enumerate(("50", "80", "95"))} for i, nm in enumerate(U)}

        def piatki(r):  # średni błąd w piątych częściach posortowanych według najlepszej miary
            x = wyb(r, rodz); k = np.argsort([q["u"][r["wlasne"]["naj"]] for q in x], kind="stable")
            return [np.mean([bl(x[i]) for i in c]) for c in np.array_split(k, 5)]
        B = po_ziarnach(D, piatki)
        o.setdefault("blad_w_piatych_czesciach", {})[rodz] = [C(B[:, i]) for i in range(5)]

    def nar(r):
        x = [(z, q) for p in r["proby"] for q in p["dec"] for z in [p["zadanie"]] if q["rodz"] == "wybrane" and q["bezp"]]
        miary = [lambda q, nm=nm: q["pnar"][nm] for nm in U] + [lambda q: q["pnar"][r["wlasne"]["naj"]]] + [lambda q, nm=nm: q["u"][nm] for nm in U[1:]]
        return [np.nanmean([auc([m(q) for z, q in x if z == zad], [q["nar"] for z, q in x if z == zad]) for zad in ZAD]) for m in miary]
    M = po_ziarnach(D, nar)
    nz = [f"szansa: {nm}" for nm in U] + ["szansa: najlepsza"] + [f"wielkość: {nm}" for nm in U[1:]]
    o["naruszenia_auc"] = {nm: C(M[:, i]) for i, nm in enumerate(nz)}
    o["naruszenia_minus_stala"] = {nm: C(M[:, i] - M[:, 0]) for i, nm in enumerate(nz) if 0 < i < 6}
    o["naruszenia_roznice"] = {"proces − odległość": C(M[:, 1] - M[:, 2]), "pamięć − odległość": C(M[:, 3] - M[:, 2])}
    o["czestosc_naruszen_bezpiecznych"] = C(po_ziarnach(D, lambda r: np.mean([q["nar"] for p in r["proby"] for q in p["dec"] if q["rodz"] == "wybrane" and q["bezp"]])))

    def kalibr(r):  # przewidywana i prawdziwa częstość naruszeń w przedziałach
        x = [(q["pnar"][r["wlasne"]["naj"]], q["nar"]) for p in r["proby"] for q in p["dec"] if q["rodz"] == "wybrane" and q["bezp"]]
        g = np.digitize([v for v, _ in x], (0.02, 0.1, 0.25))
        return [[np.mean([x[i][k] for i in np.flatnonzero(g == b)]) if (g == b).any() else np.nan for k in (0, 1)] for b in range(4)]
    B = po_ziarnach(D, kalibr)
    o["szansa_naruszenia_kalibracja"] = {p: dict(przewidywana=C(B[:, i, 0]), prawdziwa=C(B[:, i, 1])) for i, p in enumerate(("<2%", "2–10%", "10–25%", ">25%"))}

    def por(r):
        w = []
        for f in (lambda d, nm: d[0]["u"][nm], lambda d, nm: np.mean([q["u"][nm] for q in d]), lambda d, nm: d[0]["pnar"][nm], lambda d, nm: np.mean([q["pnar"][nm] for q in d])):
            for nm in (*U, r["wlasne"]["naj"]):
                w.append(np.nanmean([auc([f([x for x in q["dec"] if x["rodz"] == "wybrane"], nm) for q in r["proby"] if q["zadanie"] == z and any(x["rodz"] == "wybrane" for x in q["dec"])], [not q["sukces"] for q in r["proby"] if q["zadanie"] == z and any(x["rodz"] == "wybrane" for x in q["dec"])]) for z in ZAD]))
        return w
    M = po_ziarnach(D, por)
    o["porazki_auc"] = {f"{f}: {nm}": C(M[:, 6 * i + k]) for i, f in enumerate(("wielkość, pierwsza decyzja", "wielkość, średnia z próby", "szansa naruszenia, pierwsza decyzja", "szansa naruszenia, średnia z próby")) for k, nm in enumerate((*U, "najlepsza")) if not (i < 2 and k == 0)}

Q = wczytaj("g")
if Q:
    T = ("stała", "oceniona", "idealna wielkość", "pełna")
    KTO = ("obecny", *T)
    st = {(s, sc): [q for q in json.loads((MOD / f"{sc}_s{s}.json").read_text())["wyniki"] if q["arm"] == "CREATE" and q["konf"] == 0] for s, v in Q.items() for sc in v}

    def zb(co, zad=None):
        f = lambda w: np.mean([q[co] for q in w if zad in (None, q["zadanie"])])
        return np.array([np.mean([[f(st[s, sc])] + [f([q for q in r["wyniki"] if q["tryb"] == t]) for t in T] for sc, r in v.items()], 0) for s, v in Q.items()])
    S = zb("sukces")
    R = (("stała", "obecny"), ("oceniona", "stała"), ("oceniona", "obecny"), ("idealna wielkość", "stała"), ("idealna wielkość", "oceniona"), ("pełna", "idealna wielkość"), ("pełna", "obecny"))
    i = KTO.index
    o["drabina"] = dict(n=len(Q), prob=int(sum(len(x) for x in st.values())), sukces={k: C(S[:, i(k)]) for k in KTO}, roznice={f"{a} − {b}": C(S[:, i(a)] - S[:, i(b)]) for a, b in R}, po_zadaniach={z: {k: C(zb("sukces", z)[:, i(k)]) for k in KTO} for z in ZAD},
                        naruszenie={k: C(zb("naruszenie")[:, i(k)]) for k in KTO}, naruszenie_roznice={f"{a} − {b}": C(zb("naruszenie")[:, i(a)] - zb("naruszenie")[:, i(b)]) for a, b in R}, pchniec={k: C(zb("pchniec")[:, i(k)]) for k in KTO}, plan_ms={k: float(np.median(zb("plan_ms")[:, i(k)])) for k in KTO})
if D and Q:
    p1, p2, p3 = o["drabina"]["roznice"]["idealna wielkość − stała"], o["korelacja"]["wybrane"]["najlepsza"], o["naruszenia_minus_stala"]["szansa: najlepsza"]
    o["prog"] = dict(P1=bool(p1[0] >= 0.05 and p1[1] > 0), P2=bool(p2[0] >= 0.2 and p2[1] > 0), P3=bool(p3[1] > 0))
    o["prog"]["potencjal"] = o["prog"]["P1"] and (o["prog"]["P2"] or o["prog"]["P3"])
(KAT / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
f = lambda v: "%+.3f [%+.3f; %+.3f]" % tuple(v) if isinstance(v, list) and len(v) == 3 and isinstance(v[0], float) else {k: f(q) for k, q in v.items()} if isinstance(v, dict) else v
for k, v in o.items():
    print("##", k)
    for a, b in (v.items() if isinstance(v, dict) else ((("", v),))):
        print("  ", a, f(b))
