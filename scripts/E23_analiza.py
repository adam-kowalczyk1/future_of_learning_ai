"""E23: analiza według PREREG Iteracja 124 i Dopisku 1. python scripts/E23_analiza.py [kat] → <kat>/analiza.json. Przedziały: pytania główne 98,75%, reszta 95%."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from E17_4_analiza import ci  # noqa: E402
from E21 import *  # noqa: E402,F401,F403  (klasy do odczytu modeli)

KAT = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/E23/bieg")
J = lambda f: json.loads(Path(f).read_text())
S_ = sorted(p.parent for p in KAT.glob("s*/gotowe.json"))
A_G, o = 1.25, dict(n=len(S_), ziarna=[p.name for p in S_])
C = lambda x, a=5.0: ci(np.asarray(x, float), a)
Cn = lambda x: C(np.asarray(x, float)[~np.isnan(np.asarray(x, float))]) if (~np.isnan(np.asarray(x, float))).sum() > 1 else None
nm = lambda s: s.replace(" ", "_")


def werdykt(v, prog, tak, nie):
    return "POTWIERDZONE" if tak(v) else "ODRZUCONE" if nie(v) else "NIEROZSTRZYGNIĘTE"


# próby: [ziarno][komórka|ramię] → lista
PR_ = [{f.stem[6:].replace("_", " ", 1).replace("_", " "): J(f)["wyniki"] for f in p.glob("proby_*.json")} for p in S_]
m = lambda k, co, sw=None: np.array([np.mean([q[co] for q in p[k] if sw is None or q["swiat"] < sw]) for p in PR_])
RAM = sorted(PR_[0])
o["sukces"] = {k: C(m(k, "sukces", 8)) for k in RAM}
o["naruszenie"] = {k: C(m(k, "naruszenie", 8)) for k in RAM}
o["pchniec"] = {k: C(m(k, "pchniec", 8)) for k in RAM}
o["proby_z_niewidocznym_klockiem"] = {k: C([np.mean([q.get("brak", 0) > 0 for q in p[k] if q["swiat"] < 8]) for p in PR_]) for k in RAM}
o["czas_ms"] = {k: dict(plan=float(np.median([q["plan_ms"] for p in PR_ for q in p[k]])), oczy=float(np.median([q.get("oczy_ms", 0) for p in PR_ for q in p[k]]))) for k in RAM}
roz = lambda a, b, sw=8: C(m(a, "sukces", sw) - m(b, "sukces", sw))
o["roznice_sukcesu"] = {f"{a} − {b}": roz(a, b) for a, b in [("D V3", f"D {r}") for r in ("V0s", "V1", "V1s", "V2", "V3S", "V2N", "V3 bez")] + [("D V0", "D V0s"), ("D V1", "D V1 bez")]
                        + [("N V3", f"N {r}") for r in ("V1", "V1s", "V2", "V3S", "V2N", "V3 bez")] + [("N V3S", "N V1s"), ("N V3", "D V3"), ("N V1s", "D V1s"), ("N V3S", "D V3S"), ("K V3", "K V3 bez"), ("K V1", "K V1 bez"), ("K V3", "D V3"), ("K V3 bez", "D V3 bez")]}
o["zadania"] = {k: {z: float(np.mean([q["sukces"] for p in PR_ for q in p[k] if q["zadanie"] == z and q["swiat"] < 8])) for z in ("obrot", "przejscie", "przeszkoda")} for k in RAM}


def po_ksztalcie(k, ks):
    w = []
    for p in PR_:
        sw = {q["swiat"] for q in p[k] if q.get("warunki", {}).get("ksztalt") == ks}; x = [q["sukces"] for q in p[k] if q["swiat"] in sw]; w.append(np.mean(x) if x else np.nan)
    return Cn(w)


o["nowy_wyglad_po_ksztalcie"] = {k: {ks: po_ksztalcie(k, ks) for ks in ("box", "owal")} for k in RAM if k.startswith("N")}
v = C(m("D V3", "sukces") - m("D V0", "sukces"), A_G)
o["W1"] = dict(prob_na_ramie=int(sum(len(p["D V3"]) for p in PR_)), V3=C(m("D V3", "sukces")), V0=C(m("D V0", "sukces")), roznica=v, werdykt=werdykt(v, None, lambda v: v[1] > -0.05, lambda v: v[2] < -0.05))
# odczyt pozy
OD = [J(p / "odczyt.json") for p in S_]
dobrze = lambda e: e is not None and e[0] < 5 and e[1] < 10
O_R, O_Z = list(OD[0][0]["blad"]), list(dict.fromkeys(q["zest"] for q in OD[0]))
d = lambda z, r: np.array([np.mean([dobrze(q["blad"][r]) for q in w if q["zest"] == z]) for w in OD])
md = lambda z, r, i: [float(np.median(x)) if (x := [q["blad"][r][i] for w in OD for q in w if q["zest"] == z and q["blad"][r] is not None]) else None][0]
o["odczyt_dobrze"] = {z: {r: C(d(z, r)) for r in O_R} for z in O_Z}
o["odczyt_mediana_mm_st"] = {z: {r: [md(z, r, 0), md(z, r, 1)] for r in O_R} for z in O_Z}
o["odczyt_brak"] = {z: {r: float(np.mean([q["blad"][r] is None for w in OD for q in w if q["zest"] == z])) for r in O_R} for z in O_Z}
o["odczyt_roznice"] = {z: {f"{a} − {b}": C(d(z, a) - d(z, b)) for a, b in (("V3", "V1s"), ("V3S", "V1s"), ("V3", "V1"), ("V3", "V3S"), ("V3", "V2"), ("V1s", "V1"))} for z in O_Z}
kon = lambda q: float(np.linalg.norm(np.array(q["klocek_rgb"]) - np.array(q["stol_rgb"])))  # jak bardzo barwa klocka różni się od stołu
o["odczyt_a_kontrast"] = {r: [float(np.mean([dobrze(q["blad"][r]) for w in OD for q in w if q["zest"] == "barwa" and a <= kon(q) < b])) for a, b in ((0, .2), (.2, .4), (.4, .6), (.6, 2))] for r in O_R}
o["odczyt_ksztalt"] = {k: {r: float(np.mean([dobrze(q["blad"][r]) for w in OD for q in w if q["zest"] == "kształt" and q["ksztalt"] == k])) for r in O_R} for k in ("owal", "trojkat", "szesciokat")}
v = C(d("N", "V3") - d("N", "V1s"), A_G)
o["W2"] = dict(V3=C(d("N", "V3")), V1s=C(d("N", "V1s")), roznica=v, werdykt=werdykt(v, None, lambda v: v[0] >= 0.10 and v[1] > 0, lambda v: v[2] < 0.10))
# fałszywe osie
PW = [J(p / "przewidywanie.json") for p in S_]
os_ = lambda z: np.array([float(len(p[z]["zdarz"]) > 0) for p in PW])
v = C(os_("S1 ruch bez") - os_("S1 ruch z"), A_G)
o["W3"] = dict(zycia_z_osia={z: C(os_(z)) for z in PW[0]}, roznica=v, werdykt=werdykt(v, None, lambda v: v[0] >= 0.20 and v[1] > 0, lambda v: v[2] < 0.20), pchniec={z: float(np.mean([p[z]["pchniec"] for p in PW])) for z in PW[0]},
               bez_samokalibracji_ucieta_do_tej_samej_liczby_pchniec=C([float(any(t <= p["S1 ruch z"]["pchniec"] for t in p["S1 ruch bez"]["zdarz"])) for p in PW]), ruch_minus_stala_kamera_bez=C(os_("S1 ruch bez") - os_("S1 bez")))
o["przewidywanie"] = {z: dict(osi=float(np.mean([p[z]["K"] for p in PW])), blad=C([p[z]["blad"] for p in PW])) for z in PW[0]}
L = lambda a, b: [100 * (np.exp(x) - 1) for x in C([np.log(p[a]["blad"] / p[b]["blad"]) for p in PW])]
o["przewidywanie_roznice_proc"] = {f"{a} wobec {b}": L(a, b) for a, b in (("S3 z", "S3 V0"), ("S3 bez", "S3 V0"), ("S3 z", "S3 bez"), ("S3 V0s", "S3 V0"), ("S1 ruch bez", "S1 bez"), ("S1 ruch z", "S1 z"), ("S1 ruch bez", "S1 ruch z"))}
# rozpoznanie zmian
ZM = [J(p / "zmiany.json")["wyniki"] for p in S_]
RO, ZN = ("kamera", "ramię", "przedmiot", "fizyka"), lambda q: q["zmiana"][0] not in ("zgięty chwytak", "zero serwa") if q["zmiana"] else True
traf = lambda q: (not q["nie_wiem"]) and all(q["wniosek"][a] == (a in q["zmiana"]) for a in RO)
v = C([np.mean([traf(q) for q in w if ZN(q)]) for w in ZM], A_G)
o["W4"] = dict(trafnie=v, werdykt=werdykt(v, None, lambda v: v[1] >= 0.70, lambda v: v[2] < 0.70), wg_zmiany={"+".join(k) or "nic": dict(trafnie=float(np.mean([traf(q) for w in ZM for q in w if tuple(q["zmiana"]) == k])), nie_wiem=float(np.mean([q["nie_wiem"] for w in ZM for q in w if tuple(q["zmiana"]) == k])), **{a: float(np.mean([q["wniosek"][a] for w in ZM for q in w if tuple(q["zmiana"]) == k])) for a in RO}) for k in dict.fromkeys(tuple(q["zmiana"]) for q in ZM[0])})
# koszt i kontrole
Y = [{z: pickle.load(open(p / f"{nm(z)}.pkl", "rb")) for z in PW[0]} for p in S_]
D3 = [np.load(p / "S3_z.npz") for p in S_]
o["kontrole"] = dict(interakcji_najwiecej=max(q["zuzyte"] for y in Y for q in y.values()), interakcji_najmniej=min(q["zuzyte"] for y in Y for q in y.values()), najwieksze_przesuniecie_m=float(max(np.hypot(*(np.load(p / f"{nm(z)}.npz")["Y"] * SK)[:, :2].T).max() for p in S_ for z in PW[0])),
                     blad_oczu_mm={z: float(np.median([np.median(np.hypot(*np.load(p / f"{nm(z)}.npz")["E"][:, :2].T)) for p in S_])) for z in PW[0]}, dostrojenie_V1s=[[round(y["S3 z"]["par"][0], 3), y["S3 z"]["par"][1]] for y in Y])
o["koszt"] = dict(nauka_sieci_s={k: float(np.median([J(p / f"siec_{nm(k)}.json")["nauka_s"] for p in S_])) for k in ("V3", "V3 bez", "V2", "V2N")}, zdjec=float(np.median([J(p / "siec_V3.json")["zdjec"] for p in S_])), siec_MB=0.521876, model_MB=float(np.median([(y["S3 z"]["mod"].P.X.nbytes + y["S3 z"]["mod"].C.nbytes + y["S3 z"]["mod"].al.nbytes) / 1e6 for y in Y])))
KR = {}
for f in KAT.glob("s*/krzywa_*.json"):
    if len(list(f.parent.glob("krzywa_*.json"))) < 12:  # tylko pełne ziarna: w każdym punkcie te same roboty
        continue
    q = J(f); w = {f"{z} {r}": np.mean([dobrze(x["blad"][r]) for x in q["odczyt"] if x["zest"] == z]) for z in ("D", "N") for r in ("V3", "V3S")}; KR.setdefault(f.stem[7:], []).append(w)
o["krzywa"] = {k: dict(n=len(v), **{a: (C([q[a] for q in v]) if len(v) > 1 else [v[0][a]] * 3) for a in v[0]}) for k, v in sorted(KR.items(), key=lambda q: [int(x) for x in q[0].split("x")])}
(KAT / "analiza.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
fm = lambda v: "%+.3f [%+.3f; %+.3f]" % tuple(v) if isinstance(v, (list, tuple)) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v) else {k: fm(q) for k, q in v.items()} if isinstance(v, dict) else v
for k, v in o.items():
    print("##", k)
    for a, b in (v.items() if isinstance(v, dict) else [("", v)]):
        print("  ", a, fm(b))
