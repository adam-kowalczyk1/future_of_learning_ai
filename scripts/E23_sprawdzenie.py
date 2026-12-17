"""E23: niezależne przeliczenie czterech pytań głównych z plików surowych, bez numpy i bez kodu analizy.
python scripts/E23_sprawdzenie.py [kat] → <kat>/sprawdzenie.json. Napisane przed obejrzeniem wyników."""
import json
import random
import statistics as st
import sys
from pathlib import Path

KAT = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/E23/bieg")
Z = sorted(p.parent for p in KAT.glob("s*/gotowe.json"))
R = lambda p, n: json.loads((p / n).read_text())
sr = lambda x: sum(x) / len(x)
random.seed(7)


def przedzial(x, alfa=1.25, n=20000):
    if len(x) < 2:
        return [x[0]] * 3
    b = sorted(sr(random.choices(x, k=len(x))) for _ in range(n))
    return [round(v, 4) for v in (sr(x), b[int(n * alfa / 200)], b[int(n * (1 - alfa / 200)) - 1])]


dob = lambda b: bool(b) and b[0] < 5 and b[1] < 10
suk = lambda p, r: sr([q["sukces"] for q in R(p, f"proby_D_{r}.json")["wyniki"]])
odc = lambda p, r: sr([dob(q["blad"][r]) for q in R(p, "odczyt.json") if q["zest"] == "N"])
os_ = lambda p, z: float(bool(R(p, "przewidywanie.json")[z]["zdarz"]))


def zmiany(p):
    w = []
    for q in R(p, "zmiany.json")["wyniki"]:
        if q["zmiana"] and q["zmiana"][0] in ("zgięty chwytak", "zero serwa"):
            continue
        wsk = {k for k, v in q["wniosek"].items() if v}
        w.append(wsk == set(q["zmiana"]) and not q["nie_wiem"])
    return sr(w)


o = dict(ziaren=len(Z), prob_D=sum(len(R(p, f"proby_D_{r}.json")["wyniki"]) for p in Z for r in ("V3", "V0")),
         W1=przedzial([suk(p, "V3") - suk(p, "V0") for p in Z]), W2=przedzial([odc(p, "V3") - odc(p, "V1s") for p in Z]),
         W3=przedzial([os_(p, "S1 ruch bez") - os_(p, "S1 ruch z") for p in Z]), W4=przedzial([zmiany(p) for p in Z]))
if (KAT / "analiza.json").exists():
    A = R(KAT, "analiza.json"); B = dict(W1=A["W1"]["roznica"], W2=A["W2"]["roznica"], W3=A["W3"]["roznica"], W4=A["W4"]["trafnie"])
    o["zgodne_srednie"] = all(abs(o[k][0] - B[k][0]) < 1e-3 for k in B); o["najwieksza_roznica_granic"] = max(abs(a - b) for k in B for a, b in zip(o[k], B[k]))
(KAT / "sprawdzenie.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
print(json.dumps(o, ensure_ascii=False))
