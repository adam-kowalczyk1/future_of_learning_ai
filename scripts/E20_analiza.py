"""E20: analiza wg PREREG Iteracja 120. python scripts/E20_analiza.py [--pilot] → logs/E20/analiza_e20.json"""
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


def main(pilot):
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str((KAT / "pilot" if pilot else KAT) / "s*.json")))]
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
             budzet={f"B − A, {b}": rz(f"B{b}", f"A{b}") for b in (200, 500, 1000, 4000)}, blad={w: {q: ci([r["swiaty"][w][q] for r in R]) for q in ("blad_MIX", "blad_najlepsze_c", "blad_c0")} for w in SW}, kontrola={w: sorted({x for r in R for x in r["swiaty"][w]["kontrola"]}) for w in SW},
             korelacja_c={b: ci([r["korelacja_c"][b] for r in R]) for b in R[0]["korelacja_c"]}, min_na_ziarno=float(np.mean([r["czasy"]["calosc"] for r in R])) / 60)
    (KAT / ("analiza_e20" + ("_pilot" if pilot else "") + ".json")).write_text(json.dumps(o, indent=1, ensure_ascii=False))
    print("n", o["n"], "min/ziarno %.1f" % o["min_na_ziarno"], "| PRAWDA nowe światy %.2f" % o["prawda"]["nowe"][0] if G else "")
    print(f"{'':16s}" + " ".join(f"{w[:16]:>17s}" for w in SW))
    if G:
        print(f"{'PRAWDA':16s}" + " ".join(f"{o['prawda']['po_swiatach'][w][0]:17.2f}" for w in SW))
    for a in arms:
        print(f"{a:16s}" + " ".join(f"{o['po_swiatach'][a][w][0]:17.2f}" for w in SW), f"| nowe {o['nowe_swiaty'][a][0]:.3f}")
    for q in ("kryteria", "roznice", "budzet"):
        print(q, {a: (v if isinstance(v, str) else np.round(v, 3).tolist()) for a, v in o[q].items()})


if __name__ == "__main__":
    assert werdykt([.1, .05, .2], [.1, .01, .2], [.1, .01, .2]) == "POTWIERDZONE" and werdykt([0, -.03, .04], [.1, .01, .2], [.1, .01, .2]) == "ODRZUCONE" and werdykt([.05, -.01, .1], [.1, .01, .2], [.1, .01, .2]) == "NIEROZSTRZYGNIĘTE"
    main("--pilot" in sys.argv)
