"""E18-0 pełny: analiza wg PREREG Iteracja 118. python scripts/E18_0_analiza.py [--pilot] → logs/E18/analiza_e180.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci, idx, wzgl  # noqa: E402

KAT, KS, SCEN = Path("logs/E18/pelny"), (0, 1, 2, 3, 4, 5, 10, 20), ("slaby", "silny")
OKNO = slice(1, 6)  # k = 1…5
P_TEST = 1.25  # 98,75% (4 testy)


def werdykt(bramka, zysk, reszta):
    """bramka, zysk (ramię wobec ramienia bez dźwięku), reszta: względna zmiana błędu [średnia, dół, góra]; ujemna = dźwięk pomaga."""
    if not bramka[2] <= -0.15:
        return "NIEROZSTRZYGNIĘTE (bramka niespełniona)"
    if zysk[2] < 0 and zysk[0] <= -0.05 and all(v[2] < 0 for v in reszta):
        return "POTWIERDZONE"
    return "ODRZUCONE" if zysk[1] > -0.05 else "NIEROZSTRZYGNIĘTE"


def monot(y):
    """Najbliższa krzywa nierosnąca (PAVA)."""
    b = []
    for v in y:
        b.append([v, 1])
        while len(b) > 1 and b[-2][0] < b[-1][0]:
            v2, n2 = b.pop(); v1, n1 = b.pop()
            b.append([(v1 * n1 + v2 * n2) / (n1 + n2), n1 + n2])
    return np.concatenate([[v] * n for v, n in b])


def ile(y, cel):
    """Najmniejsza (interpolowana) liczba interakcji, przy której krzywa schodzi do celu; 20 = nie osiągnięto wcześniej."""
    y = monot(y)
    if y[0] <= cel:
        return 0.0
    for i in range(1, len(KS)):
        if y[i] <= cel:
            return KS[i - 1] + (KS[i] - KS[i - 1]) * (y[i - 1] - cel) / (y[i - 1] - y[i])
    return float(KS[-1])


def ile_boot(L, arm, odn, k_odn):
    f = lambda i: ile(L[arm][i].mean(0), L[odn][i].mean(0)[KS.index(k_odn)] + 1e-9)
    b = [f(i) for i in idx(len(L[arm]))[:2000]]
    return [f(np.arange(len(L[arm]))), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def main(pilot=False):
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str((KAT / "pilot" if pilot else KAT) / "s*.json")))]
    R = [r for r in R if r["czasy"].get("calosc")]
    krz = lambda pole: {a: np.log(np.mean([r[pole][a] for r in R], -1)) for a in R[0][pole]}  # [ziarno, k], błąd uśredniony po 20 przedmiotach
    L = krz("blad")
    M = {a: v[:, OKNO].mean(1) for a, v in L.items()}
    o = dict(n=len(R), parametry=R[0]["parametry"], krzywe={a: [[float(np.exp(x)) for x in ci(v[:, i])] for i in range(len(KS))] for a, v in L.items()}, sredni_blad_1_5={a: [float(np.exp(x)) for x in ci(v)] for a, v in M.items()})
    o["bramka"] = wzgl(L["ORACLE"][:, 0] - L["A"][:, 0])
    por = lambda a, b, p=5.0: wzgl(M[a] - M[b], p)
    o["testy"] = {}
    for s in SCEN:
        t1 = {x: por(f"B|{s}", y, P_TEST) for x, y in (("A", "A"), ("D", "D"), ("C", f"C|{s}"))}
        t2 = {x: por(f"F|{s}", y, P_TEST) for x, y in (("E", "E"), ("E+", "E+"), ("G", f"G|{s}"))}
        o["testy"][s] = dict(T1=dict(B_wobec=t1, werdykt=werdykt(o["bramka"], t1["A"], [t1["D"], t1["C"]])), T2=dict(F_wobec=t2, werdykt=werdykt(o["bramka"], t2["E"], [t2["E+"], t2["G"]])))
    o["obciazenie"] = dict(E_wobec_A=por("E", "A"), E_wobec_D=por("E", "D"), E_id_wobec_E=por("E_id", "E"), E_id_wobec_A=por("E_id", "A"))
    o["po_k"] = {f"{a}/{b}": [wzgl((L[a] - L[b])[:, i]) for i in range(len(KS))] for a, b in [("E", "A")] + [(f"{x}|{s}", y) for s in SCEN for x, y in (("B", "A"), ("F", "E"))]}
    arms = ["A", "E", "E_id"] + [f"{x}|{s}" for s in SCEN for x in "BF"]
    o["interakcje_do"] = {"blad A po 10": {a: ile_boot(L, a, "A", 10) for a in arms}, "blad E po 5": {a: ile_boot(L, a, "E", 5) for a in arms}}
    od = {}
    for s in SCEN:
        for w in R[0]["odpornosc"]["E"]:
            q = lambda a: np.log(np.mean([r["odpornosc"][a][w] for r in R], -1)).mean(1)
            v = dict(F_wobec_E=wzgl(q(f"F|{s}") - q("E")), B_wobec_A=wzgl(q(f"B|{s}") - M["A"]), F_wobec_F_nominalnie=wzgl(q(f"F|{s}") - M[f"F|{s}"]), E_wobec_E_nominalnie=wzgl(q("E") - M["E"]))
            v["ocena"] = "odporny" if v["F_wobec_E"][2] <= 0.05 else "szkodliwy" if v["F_wobec_E"][1] > 0 else "nierozstrzygnięte"
            od[f"{s}|{w}"] = v
    o["odpornosc"] = od
    if "utrata" in R[0]:
        ut = lambda a, x: np.log(np.mean([r["utrata"][a][x] for r in R], -1))[:, OKNO].mean(1)
        o["utrata_zmyslu"] = {f"{a} bez: {x}": dict(wobec_pelnego=wzgl(ut(a, x) - M[a]), wobec_A=wzgl(ut(a, x) - M["A"])) for a in R[0]["utrata"] for x in R[0]["utrata"][a]}
        for k, v in o["utrata_zmyslu"].items():
            print("utrata", k, "wobec pełnego %+.1f%% [%+.1f; %+.1f]" % tuple(100 * x for x in v["wobec_pelnego"]), "wobec A %+.1f%% [%+.1f; %+.1f]" % tuple(100 * x for x in v["wobec_A"]))
    B = krz("budzet1000")
    Mb = {a: v[:, OKNO].mean(1) for a, v in B.items()}
    o["budzet1000"] = dict(krzywe={a: [[float(np.exp(x)) for x in ci(v[:, i])] for i in range(len(KS))] for a, v in B.items()}, bramka=wzgl(B["ORACLE"][:, 0] - B["A"][:, 0]), E_wobec_A=wzgl(Mb["E"] - Mb["A"]), **{f"F_{s}_wobec_E": wzgl(Mb[f"F|{s}"] - Mb["E"]) for s in SCEN}, wobec_2000={a: wzgl(Mb[a] - M[a]) for a in B})
    o["odczyt"] = {c: {k: {w: ci([r["odczyt"][c][k][w] for r in R]) for w in ("tarcie", "masa")} for k in R[0]["odczyt"][c]} for c in R[0]["odczyt"]}
    o["zasoby"] = dict(godziny_procesow=sum(r["czasy"]["calosc"] for r in R) / 3600, min_na_ziarno=float(np.mean([r["czasy"]["calosc"] for r in R])) / 60, dane_min=float(np.mean([r["czasy"]["dane"] for r in R])) / 60, rss_max_mb=max(r["rss_mb"] for r in R), interakcje_na_ziarno=2000 + 800)
    Path("logs/E18/analiza_e180" + ("_pilot" if pilot else "") + ".json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    f = lambda v: f"{100 * v[0]:+.1f}% [{100 * v[1]:+.1f}; {100 * v[2]:+.1f}]"
    print("n =", o["n"], "bramka ORACLE/A k=0:", f(o["bramka"]))
    for a, v in o["krzywe"].items():
        print(f"{a:9s} par {o['parametry'][a]} ", " ".join(f"k{k}:{x[0]:.3f}" for k, x in zip(KS, v)), f"| średnio k1–5 {o['sredni_blad_1_5'][a][0]:.3f}")
    for s in SCEN:
        for t, w in (("T1", "B_wobec"), ("T2", "F_wobec")):
            print(s, t, o["testy"][s][t]["werdykt"], {x: f(v) for x, v in o["testy"][s][t][w].items()})
    print("obciążenie", {k: f(v) for k, v in o["obciazenie"].items()})
    for c, v in o["interakcje_do"].items():
        print("interakcje do:", c, {a: "%.1f [%.1f; %.1f]" % tuple(x) for a, x in v.items()})
    for k, v in od.items():
        print(f"odporność {k:26s} {v['ocena']:18s} F/E {f(v['F_wobec_E'])}  F/F nominalnie {f(v['F_wobec_F_nominalnie'])}")
    print("budżet 1000", {k: (f(v) if isinstance(v, list) else {a: f(x) for a, x in v.items()}) for k, v in o["budzet1000"].items() if k != "krzywe"})
    print("odczyt", {c: {k: (round(v["tarcie"][0], 2), round(v["masa"][0], 2)) for k, v in q.items()} for c, q in o["odczyt"].items()})
    print(o["zasoby"])


def test():
    b, z = [-0.3, -0.35, -0.2], [-0.08, -0.12, -0.03]
    assert werdykt(b, z, [z, z]) == "POTWIERDZONE" and werdykt(b, z, [z, [-0.02, -0.06, 0.01]]) == "NIEROZSTRZYGNIĘTE"
    assert werdykt(b, [-0.01, -0.04, 0.02], [z, z]) == "ODRZUCONE" and werdykt(b, [-0.03, -0.07, -0.01], [z, z]) == "NIEROZSTRZYGNIĘTE" and werdykt([-0.1, -0.2, 0], z, [z]).startswith("NIEROZSTRZYGNIĘTE (")
    assert np.allclose(monot([3, 1, 2, 0]), [3, 1.5, 1.5, 0]) and ile([4, 3, 2, 1, 1, 1, 1, 0], 2.5) == 1.5 and ile([4] * 8, 1) == 20 and ile([1] * 8, 2) == 0


if __name__ == "__main__":
    test()
    main("--pilot" in sys.argv)
