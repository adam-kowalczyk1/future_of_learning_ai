"""E21, diagnostyka rozwoju reprezentacji: analiza według Dopisku 5. python scripts/E21_rozwoj_analiza.py → logs/E21/bieg/rozwoj/analiza.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT = Path("logs/E21/bieg"); WY = KAT / "rozwoj"
WL = ["nachylenie x", "nachylenie y", "tarcie", "masa", "długość", "napęd"]
J = lambda f: json.loads(Path(f).read_text())
lista = lambda w: [J(f) for f in sorted(glob.glob(str(WY / w)))]
pr = lambda x: [100 * (np.exp(v) - 1) for v in x]
C = lambda x: ci(np.asarray(x, float)[~np.isnan(np.asarray(x, float))]) if np.sum(~np.isnan(np.asarray(x, float))) > 1 else None
o = {}

# 1. krzywa liczby osi
o["krzywa"] = {}
for n, krok in ((1000, 25), (4000, 50)):
    for s in ("S1", "S2", "S3", "S4"):
        R = [J(f) for f in sorted(glob.glob(str(KAT / f"{s}_{n}_s*.json")))]
        if R:
            t = np.arange(0, n + 1, krok)
            M = np.array([[sum(z < v for z in r["zdarzenia"]) for v in t] for r in R])
            o["krzywa"][f"{s}_{n}"] = dict(n=len(R), t=t.tolist(), srednia=M.mean(0).tolist(), zycia=M.tolist(), koniec=C(M[:, -1].astype(float)), czas_osi={str(k + 1): dict(zyc=int(sum(len(r["zdarzenia"]) > k for r in R)), mediana=float(np.median([r["zdarzenia"][k] for r in R if len(r["zdarzenia"]) > k]))) for k in range(6) if sum(len(r["zdarzenia"]) > k for r in R)})


# 2. przestrzeń ukryta
def r2(c, u):
    """Odczyt liniowy u ze wszystkich c, walidacja pięciokrotna po światach."""
    c, p = np.column_stack([np.ones(len(c)), c]), np.empty(len(u))
    for k in range(5):
        q = np.arange(len(u)) % 5 == k
        p[q] = c[q] @ np.linalg.lstsq(c[~q], u[~q], rcond=None)[0]
    return 1 - ((u - p) ** 2).sum() / ((u - u.mean()) ** 2).sum()


o["przestrzen"] = {}
for n in (1000, 4000):
    for s in ("S3", "S4"):
        R = lista(f"prz_{s}_{n}_s*.json")
        for nm in ("CREATE", "K2", "K3", "K4", "H"):
            Q, cz, pk, osi = [], [], [], []
            for r in R:
                U = np.array(r["U"])
                if nm not in r["modele"]:
                    Q.append(np.zeros(U.shape[1])); pk.append(np.zeros(U.shape[1])); osi.append(0)
                    continue
                c = np.array(r["modele"][nm]["c"]); osi.append(c.shape[1])
                Q.append([max(0.0, r2(c, U[:, i])) for i in range(U.shape[1])]); pk.append(r["modele"][nm]["pokryty_wplyw"])
                K2_ = np.array([[np.corrcoef(c[:, k], U[:, i])[0, 1] ** 2 if np.ptp(c[:, k]) else 0 for i in range(U.shape[1])] for k in range(c.shape[1])])
                cz += [(float(v.max() / v.sum()), int(v.argmax())) for v in K2_ if v.sum() > 0.05]
            if Q:
                Q, pk, zm = np.array(Q), np.array(pk), R[0]["zm"]
                o["przestrzen"][f"{s}_{n}_{nm}"] = dict(n=len(Q), osi=float(np.mean(osi)), odczyt={WL[i]: C(Q[:, k]) for k, i in enumerate(zm)}, odczyt_srednio=C(Q.mean(1)), pokryty_wplyw={WL[i]: C(pk[:, k]) for k, i in enumerate(zm)}, czystosc=dict(osi=len(cz), srednia=float(np.mean([v for v, _ in cz])), co_najmniej_0_8=float(np.mean([v >= 0.8 for v, _ in cz])), dominuje={WL[i]: sum(k == m for _, m in cz) for k, i in enumerate(zm)}))
for s in ("S3", "S4"):  # interwencje: zmiana osi po przestawieniu jednej właściwości z −0,8 na +0,8
    R = [J(f) for f in sorted(glob.glob(str(KAT / f"{s}_4000_s*.json")))]
    q = []
    for r in R:
        if "CREATE" in r["interwencje"]:
            c = np.array(r["interwencje"]["CREATE"]["c"])
            d = np.array([np.abs(c[2 + 2 * i] - c[1 + 2 * i]) for i in range(len(r["zm"]))])
            q += [dict(seed=r["seed"], os=k + 1, przesuniecie=d[:, k].round(2).tolist(), udzial=float(d[:, k].max() / d[:, k].sum()), wlasciwosc=WL[r["zm"][int(d[:, k].argmax())]]) for k in range(d.shape[1])]
    if q:
        o.setdefault("interwencje_4000", {})[s] = dict(zm=[WL[i] for i in R[0]["zm"]], osi=len(q), sredni_udzial=float(np.mean([v["udzial"] for v in q])), udzial_0_8=float(np.mean([v["udzial"] >= 0.8 for v in q])), dominuje={w: sum(v["wlasciwosc"] == w for v in q) for w in WL if any(v["wlasciwosc"] == w for v in q)}, wszystkie=q)

# 3. bliźniacze życia
B = lista("bliz_*.json")
if B:
    cz = lambda r, k: r[k]["czas"] if r[k]["czas"] is not None else 1200
    o["blizniaki"] = {}
    for nm, w in (("obie kolejności", None), ("najpierw nachylenie, potem napęd", 0), ("najpierw napęd, potem nachylenie", 5)):
        q = {}
        for r in B:
            if w is None or r["A"] == w:
                q.setdefault(r["seed"], []).append((cz(r, "ma zmienną"), cz(r, "nie ma"), r["ma zmienną"]["czas"] is not None, r["nie ma"]["czas"] is not None))
        M = np.array([np.mean(v, 0) for v in q.values()])
        x = [r for r in B if w is None or r["A"] == w]
        o["blizniaki"][nm] = dict(n=len(M), ma=C(M[:, 0]), nie_ma=C(M[:, 1]), roznica=C(M[:, 0] - M[:, 1]), odkrylo_ma=float(M[:, 2].mean()), odkrylo_nie_ma=float(M[:, 3].mean()), nowa_os_to_B=float(np.mean([r["ma zmienną"]["nowa_B"] > r["ma zmienną"]["nowa_A"] for r in x if r["ma zmienną"]["czas"] is not None])), pierwsza_os_zgodna_z_A=float(np.mean([r["ma zmienną"]["pierwsza_A"] for r in x])))

# 4. informacja a potwierdzenie
o["czekanie"], zg = {}, []
for n, S in ((1000, ("S2", "S3", "S4")), (4000, ("S3", "S4"))):
    for s in S:
        R = lista(f"powt_{s}_{n}_s*.json")
        zg += [r["zgodne"] for r in R]
        w = []
        for r in R:
            P, od, zd = r["przebieg"], 0, r["zdarzenia"]
            for k in range(len(zd) + 1):
                kon = zd[k] if k < len(zd) else n
                q = [p for p in P if p["K"] == k and od <= p["t"] <= kon and "kandydat 1" in p["blad"]]
                zysk = [p["blad"]["kandydat 1"] / p["blad"]["model"] for p in q]
                got = next((q[i]["t"] for i in range(len(q)) if zysk[i] <= 0.98 and (i + 1 == len(q) or zysk[i + 1] <= 0.98)), None)
                w.append(dict(os=k + 1, od=od, przyjeta=k < len(zd), kon=kon, gotowa=got, strata=float(np.mean([1 - z for p, z in zip(q, zysk) if got and p["t"] >= got])) if got else None))
                od = kon
        for k in (1, 2, 3):
            q = [v for v in w if v["os"] == k]
            a = [v for v in q if v["przyjeta"]]; g = [v for v in a if v["gotowa"] is not None]
            if a:
                o["czekanie"][f"{s}_{n}_os{k}"] = dict(szukalo=len(q), przyjelo=len(a), z_gotowa_informacja=len(g), informacja=float(np.median([v["gotowa"] - v["od"] for v in g])) if g else None, potwierdzenie=float(np.median([v["kon"] - v["gotowa"] for v in g])) if g else None, potwierdzenie_srednio=C([v["kon"] - v["gotowa"] for v in g]), informacja_srednio=C([v["gotowa"] - v["od"] for v in g]), tracony_zysk=C([v["strata"] for v in g]),
                                                        nigdy_nie_przyjeta_mimo_informacji=sum(v["gotowa"] is not None and not v["przyjeta"] for v in q), bez_informacji_i_bez_osi=sum(v["gotowa"] is None and not v["przyjeta"] for v in q), przyjeta_bez_informacji=len(a) - len(g))
        if R:
            o["czekanie"][f"{s}_{n}_czas_create_s"] = float(np.mean([r["czas_create_s"] for r in R]))
o["powtorki_zgodne"] = [int(sum(zg)), len(zg)]
for al in (0.5, 1.0):
    W = {s: {r["seed"]: r for r in lista(f"war_{s}_a{al}_s*.json")} for s in ("S1", "S3", "S4", "S5a")}
    if all(W.values()):
        z = sorted(set.intersection(*[set(v) for v in W.values()]))
        l = lambda s, t, k: np.array([np.log(W[s][q]["blad"][t] / W[s][q][k][t]) for q in z])
        o.setdefault("lagodniejszy_prog", {})[str(al)] = dict(n=len(z), osi={s: float(np.mean([W[s][q]["K"] for q in z])) for s in W}, zbedne=float(np.mean([W[s][q]["K"] > 0 for s in ("S1", "S5a") for q in z])), wobec_CREATE={t: pr(ci((l("S3", t, "CREATE") + l("S4", t, "CREATE")) / 2)) for t in ("200", "500", "1000")}, wobec_K0={t: pr(ci((l("S3", t, "K0") + l("S4", t, "K0")) / 2)) for t in ("200", "500", "1000")}, S1_S5a_wobec_K0=pr(ci((l("S1", "1000", "K0") + l("S5a", "1000", "K0")) / 2)))

# 5. działanie po 4000
Z = {}
for f in sorted(glob.glob(str(KAT / "zadania_4000" / "S*_s*.json"))):
    r = J(f); Z.setdefault(r["seed"], {})[r["scenariusz"][:2]] = (r["wyniki"], J(KAT / "zadania" / Path(f).name)["wyniki"])
Z = {s: v for s, v in Z.items() if len(v) == 2}
if Z:
    m = lambda a, i: np.array([np.mean([np.mean([q["sukces"] for q in w[i] if q["arm"] == a]) for w in v.values()]) for v in Z.values()])
    A = ("K0", "K2", "K3", "K4", "CREATE", "H")
    o["zadania_4000"] = dict(n=len(Z), sukces={a: C(m(a, 0)) for a in A}, CREATE_minus={a: C(m("CREATE", 0) - m(a, 0)) for a in A if a != "CREATE"}, K_minus_K0={a: C(m(a, 0) - m("K0", 0)) for a in A if a != "K0"}, zysk_z_4000={a: C(m(a, 0) - m(a, 1)) for a in A if a != "K3"})
(WY / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
f = lambda v: "%+.3f [%+.3f; %+.3f]" % tuple(v) if isinstance(v, list) and len(v) == 3 and isinstance(v[0], float) else {k: f(q) for k, q in v.items() if k not in ("zycia", "t", "srednia", "wszystkie")} if isinstance(v, dict) else v
for k, v in o.items():
    print("##", k)
    for a, b in (v.items() if isinstance(v, dict) else ((("", v),))):
        print("  ", a, f(b))
