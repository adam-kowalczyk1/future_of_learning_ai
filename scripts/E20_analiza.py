"""E20: analiza wg PREREG Iteracja 120 i dopisek 2. python scripts/E20_analiza.py [--pilot] → logs/E20/analiza_e20.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT, P = Path("logs/E20"), 5 / 3


def werdykt(a, d, f):
    if a[1] > 0 and a[0] >= 0.05 and d[1] > 0 and f[1] > 0:
        return "POTWIERDZONE"
    return "ODRZUCONE" if a[2] < 0.05 else "NIEROZSTRZYGNIĘTE"


BUD = (200, 500, 1000, 4000)


def dopisek2(R, M, s, rz, NOWE, SW, ZAD):
    """Drugorzędne z dopisku 2: test 4000, 0/1/2/5 pchnięć diagnostycznych, jedna zmienna, znane a nieznane światy, rozbicie świat × czynność, koszty."""
    k4 = dict(B_A=rz("B4000", "A4000", P), B_D=rz("B4000", "D4000", P), B_F=rz("B4000", "F4000", P))
    zn = {a: np.array([s(r, a, SW[:1]) for r in R]) for a in M}
    dz = lambda a: (M[f"{a}4000"] - M[f"{a}1000"], zn[f"{a}4000"] - zn[f"{a}1000"])
    od = lambda r, w, q: r["swiaty"][w][q]
    poj = {}
    for w in NOWE:
        m, c, sp = (np.array([od(r, w, q) for r in R]) for q in ("blad_MIX", "blad_najlepsze_c", "blad_SPEC"))
        i = np.random.default_rng(0).integers(len(R), size=(10000, len(R)))
        f = lambda m, c, sp: (m - c) / (m - sp)
        v = f(m[i].mean(1), c[i].mean(1), sp[i].mean(1))
        lo, hi = np.percentile(v, [2.5, 97.5])
        poj[w] = dict(odzysk=[float(f(m.mean(), c.mean(), sp.mean())), float(lo), float(hi)], luka=ci(m - sp), odczyt="wystarcza" if lo >= 0.7 else "nie wystarcza" if hi < 0.7 else "nierozstrzygnięte")
    kosz = lambda a, q: float(np.mean([x[q] for r in R for x in r["wyniki"].get(a, []) if q in x and x["swiat"] in NOWE] or [float("nan")]))
    return dict(kryteria_4000=dict(**k4, werdykt=werdykt(k4["B_A"], k4["B_D"], k4["B_F"])),
                diagnostyka={"k1 − k0": rz("B1000 k1", "B1000 k0"), "k2 − k0": rz("B1000 k2", "B1000 k0"), "k5 − k0": rz("B1000", "B1000 k0"), "k0 − zero-shot": rz("B1000 k0", "B1000 zero-shot"), "k0 − A": rz("B1000 k0", "A1000")},
                roznice_4000={"B − zero-shot": rz("B4000", "B4000 zero-shot"), "C − B": rz("C4000", "B4000"), "E − B": rz("E4000", "B4000"), "D − A": rz("D4000", "A4000")},
                specjalista={"SPEC − C1000": rz("SPEC1000", "C1000"), "SPEC − B1000": rz("SPEC1000", "B1000"), "SPEC − A1000": rz("SPEC1000", "A1000")}, jedna_zmienna=poj,
                doswiadczenie={a: dict(nowe=ci(dz(a)[0]), znany=ci(dz(a)[1]), znany_minus_nowe=ci(dz(a)[1] - dz(a)[0])) for a in "AB"},
                macierz={a: {w: {z_: ci([s(r, a, [w], (z_,)) for r in R]) for z_ in ZAD} for w in SW} for a in M}, B_A_po_swiatach={b: {w: ci([s(r, f"B{b}", [w]) - s(r, f"A{b}", [w]) for r in R]) for w in SW} for b in BUD},
                B_A_po_zadaniach={b: {z_: ci([s(r, f"B{b}", NOWE, (z_,)) - s(r, f"A{b}", NOWE, (z_,)) for r in R]) for z_ in ZAD} for b in BUD},
                koszt={a: dict(diag=kosz(a, "diag"), prob_diag=kosz(a, "prob_diag"), pchniec_w_zadaniu=kosz(a, "pchniec"), naruszenie=kosz(a, "naruszenie")) for a in M})


def main(pilot):
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str((KAT / "pilot2" if pilot else KAT) / "s*.json")))]
    R = [r for r in R if r["czasy"].get("calosc")]
    SW, ZAD = list(R[0]["swiaty"]), ("obrot", "przejscie", "przeszkoda")
    NOWE, arms = SW[1:], [a for a in R[0]["wyniki"] if a != "PRAWDA"]
    s = lambda r, a, sw=NOWE, zad=ZAD, konf=99: float(np.mean([np.mean([q["sukces"] for q in r["wyniki"][a] if q["swiat"] == w and q["zadanie"] == z and q["konf"] < konf]) for w in sw for z in zad]))
    M = {a: np.array([s(r, a) for r in R]) for a in arms}
    G = [r for r in R if "PRAWDA" in r["wyniki"]]
    rz = lambda a, b, p=5.0: ci(M[a] - M[b], p)
    k = dict(B_A=rz("B1000", "A1000", P), B_D=rz("B1000", "D1000", P), B_F=rz("B1000", "F1000", P))
    o = dict(n=len(R), nowe_swiaty={a: ci(v) for a, v in M.items()}, prawda=dict(n=len(G), nowe=ci([s(r, "PRAWDA") for r in G]), po_swiatach={w: ci([s(r, "PRAWDA", [w]) for r in G]) for w in SW}), po_swiatach={a: {w: ci([s(r, a, [w]) for r in R]) for w in SW} for a in arms},
             po_zadaniach={a: {z: ci([s(r, a, NOWE, (z,)) for r in R]) for z in ZAD} for a in arms}, kryteria=dict(**k, werdykt=werdykt(k["B_A"], k["B_D"], k["B_F"])), roznice={"B − zero-shot": rz("B1000", "B1000 zero-shot"), "C − B": rz("C1000", "B1000"), "C − A": rz("C1000", "A1000"), "E − B": rz("E1000", "B1000"), "D − A": rz("D1000", "A1000")},
             budzet={f"B − A, {b}": rz(f"B{b}", f"A{b}") for b in BUD}, blad={w: {q: ci([r["swiaty"][w][q] for r in R]) for q in ("blad_MIX", "blad_najlepsze_c", "blad_c0")} for w in SW}, kontrola={w: sorted({x for r in R for x in r["swiaty"][w]["kontrola"]}) for w in SW},
             korelacja_c={b: ci([r["korelacja_c"][b] for r in R]) for b in R[0]["korelacja_c"]}, min_na_ziarno=float(np.mean([r["czasy"]["calosc"] for r in R])) / 60)
    o.update(dopisek2(R, M, s, rz, NOWE, SW, ZAD))
    (KAT / ("analiza_e20" + ("_pilot" if pilot else "") + ".json")).write_text(json.dumps(o, indent=1, ensure_ascii=False))
    print("n", o["n"], "min/ziarno %.1f" % o["min_na_ziarno"], "| PRAWDA nowe światy %.2f" % o["prawda"]["nowe"][0] if G else "")
    print(f"{'':16s}" + " ".join(f"{w[:16]:>17s}" for w in SW))
    if G:
        print(f"{'PRAWDA':16s}" + " ".join(f"{o['prawda']['po_swiatach'][w][0]:17.2f}" for w in SW))
    for a in arms:
        print(f"{a:16s}" + " ".join(f"{o['po_swiatach'][a][w][0]:17.2f}" for w in SW), f"| nowe {o['nowe_swiaty'][a][0]:.3f}")
    for w, v in o["jedna_zmienna"].items():
        print("jedna zmienna:", w, np.round(v["odzysk"], 2).tolist(), v["odczyt"])
    for a, v in o["doswiadczenie"].items():
        print("4000 − 1000,", a, {q: np.round(x, 3).tolist() for q, x in v.items()})
    for q in ("kryteria", "kryteria_4000", "roznice", "roznice_4000", "diagnostyka", "specjalista", "budzet"):
        print(q, {a: (v if isinstance(v, str) else np.round(v, 3).tolist()) for a, v in o[q].items()})


if __name__ == "__main__":
    assert werdykt([.1, .05, .2], [.1, .01, .2], [.1, .01, .2]) == "POTWIERDZONE" and werdykt([0, -.03, .04], [.1, .01, .2], [.1, .01, .2]) == "ODRZUCONE" and werdykt([.05, -.01, .1], [.1, .01, .2], [.1, .01, .2]) == "NIEROZSTRZYGNIĘTE"
    main("--pilot" in sys.argv)
