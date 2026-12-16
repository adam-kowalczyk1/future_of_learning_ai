"""E21, etap 1: analiza czułości z etap1.npz → logs/E21/etap1.json. python scripts/E21_etap1_analiza.py"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E21_etap1 as A  # noqa: E402

I = A.I
d = np.load("logs/E21/etap1.npz")
rM, rL, _ = I.blad_modelu()
wyn = dict(nazwy=A.NAZWY, lo=A.LO.tolist(), hi=A.HI.tolist(), warianty={})
for nm, cr, cl in (("sam szum czujników", d["CR"], d["CL"]), ("szum i błąd nauczonego modelu", d["CR"] + I.kow(rM), d["CL"] + I.kow(rL))):
    for zm in ("ruch", "ruch i obciążenie"):
        R, los, nar = [], np.random.default_rng(0), []
        for JR, JL in zip(d["JR"], d["JL"]):
            ok = np.isfinite(JR).all((0, 2, 3)) & np.isfinite(JL).all((0, 2, 3))
            JR, JL = JR[:, ok], JL[:, ok]
            f = lambda a, b: A.info(JR[a], JR[b], np.linalg.inv(cr)) + (A.info(JL[a], JL[b], np.linalg.inv(cl)) if zm != "ruch" else 0)
            F, wyb = f(0, 1), f(2, 2)  # ocena: zestawy 0 i 1; wybór: zestaw 2
            F1 = A.psd(F.mean(0))
            o = dict(losowe={k: A.opis(F1, k) for k in A.KS}, dobrane={})
            for k in (5, 10, 20):
                o["dobrane"][k] = A.opis(A.psd(F[A.zachlannie(wyb, k)].sum(0)))
                o.setdefault("pod_jedna", {})[k] = [A.opis(A.psd(F[A.zachlannie(wyb, k, w)].sum(0)))["usuniete"][w] for w in range(A.NP)]
            o["tylko_ta"] = (1 - np.sqrt(1 / (1 + 20 * np.diag(F1) * A.PRIOR))).tolist()
            V = np.linalg.eigh(F1)
            o["wartosci"], o["najslabszy"] = V[0].tolist(), np.abs(V[1][:, 0]).tolist()
            R.append(o)
        sr = lambda g: np.mean([g(o) for o in R], 0).tolist()
        wyn["warianty"][f"{nm}, {zm}"] = dict(
            losowe={str(k): dict(usuniete=sr(lambda o: o["losowe"][k]["usuniete"]), wymiary=sr(lambda o: o["losowe"][k]["wymiary"])) for k in A.KS},
            korelacja_20=sr(lambda o: np.abs(o["losowe"][20]["korelacja"])), dobrane={str(k): dict(usuniete=sr(lambda o: o["dobrane"][k]["usuniete"]), wymiary=sr(lambda o: o["dobrane"][k]["wymiary"])) for k in (5, 10, 20)},
            pod_jedna={str(k): sr(lambda o: o["pod_jedna"][k]) for k in (5, 10, 20)}, tylko_ta_20=sr(lambda o: o["tylko_ta"]), wartosci=sr(lambda o: o["wartosci"]), najslabszy_kierunek=sr(lambda o: o["najslabszy"]))
# ile osi w ogóle widać w ruchu: wartości własne czułości ważonej zakresem (wariancja skutku między światami)
JR = d["JR"]
wyn["wariancja_skutku_na_wlasciwosc"] = [float(np.nanmean([(b[0, ..., a] * b[1, ..., a]).sum(-1) for b in JR]) * A.PRIOR) for a in range(A.NP)]
Path("logs/E21/etap1.json").write_text(json.dumps(wyn, indent=1, ensure_ascii=False))
pr = lambda v: {n: round(x, 2) for n, x in zip(A.NAZWY, v)}
print("wariancja skutku:", pr(np.array(wyn["wariancja_skutku_na_wlasciwosc"])))
for k, v in wyn["warianty"].items():
    print(k)
    for q in ("5", "20"):
        print("  losowe ", q, pr(v["losowe"][q]["usuniete"]), "wym. %.2f" % v["losowe"][q]["wymiary"])
        print("  dobrane", q, pr(v["dobrane"][q]["usuniete"]), "wym. %.2f" % v["dobrane"][q]["wymiary"])
        print("  pod tę jedną", q, pr(v["pod_jedna"][q]))
    print("  reszta znana, 20", pr(v["tylko_ta_20"]))
    C = np.array(v["korelacja_20"])
    print("  najsilniejsze pary:", [(A.NAZWY[i], A.NAZWY[j], round(C[i, j], 2)) for i, j in sorted(((i, j) for i in range(A.NP) for j in range(i)), key=lambda q: -C[q])[:4]])
