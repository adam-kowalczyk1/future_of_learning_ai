"""E20: sprawdzenia PO wynikach (eksploracyjne; nie zmieniają werdyktu) i zbiorcza część o przewidywaniu (dopisek 2, pkt 3–4).
  python scripts/E20_odpornosc.py → logs/E20/odpornosc_e20.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT, P = Path("logs/E20"), 5 / 3
R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(KAT / "s4*.json")))]
Q = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(KAT / "przewidywanie" / "s*.json")))]
assert len(R) == len(Q) == 24 and all(r["czasy"].get("calosc") for r in R)
SW = list(R[0]["swiaty"])
NOWE = SW[1:]


def s(a, sw=NOWE, konf=range(6)):
    return np.array([np.mean([np.mean([q["sukces"] for q in r["wyniki"][a] if q["swiat"] == w and q["konf"] in konf]) for w in sw]) for r in R])


def znaki(x, n=100_000):
    """Dwustronny test losowych znaków na ziarnach."""
    z = np.random.default_rng(0).choice([-1, 1], size=(n, len(x)))
    return float((np.abs((z * x).mean(1)) >= abs(x.mean()) - 1e-12).mean())


o = {}
for b in (1000, 4000):
    d = s(f"B{b}") - s(f"A{b}")
    loo = [float(np.delete(d, i).mean()) for i in range(len(d))]
    o[f"B − A, {b}"] = dict(
        srednia=ci(d, P), p_znaki=znaki(d), ziarna_dodatnie=int((d > 0).sum()), sukcesy_B_minus_A=int(round(d.sum() * 108)), potrzebne_do_progu=float(0.05 * 24 * 108),
        bez_jednego_ziarna=[min(loo), max(loo)], ile_razy_pod_progiem=int(sum(v < 0.05 for v in loo)), szansa_sredniej_nad_progiem=float(np.mean([d[np.random.default_rng(i).integers(24, size=24)].mean() >= 0.05 for i in range(4000)])),
        bez_swiata={w: ci(s(f"B{b}", [v for v in NOWE if v != w]) - s(f"A{b}", [v for v in NOWE if v != w]), P) for w in NOWE},
        polowy_konfiguracji=[ci(s(f"B{b}", konf=k) - s(f"A{b}", konf=k)) for k in (range(3), range(3, 6))],
        E_A=ci(s(f"E{b}") - s(f"A{b}"), P), zero_shot_A=ci(s(f"B{b} zero-shot") - s(f"A{b}"), P), kontekst=ci(s(f"B{b}") - s(f"B{b} zero-shot"), P),
        po_swiatach={p: {w: ci(s(x, [w]) - s(y, [w])) for w in SW} for p, x, y in (("B − zero-shot", f"B{b}", f"B{b} zero-shot"), ("C − A", f"C{b}", f"A{b}"), ("E − B", f"E{b}", f"B{b}"), ("SPEC − B", "SPEC1000", f"B{b}"))})
o["doswiadczenie_po_swiatach"] = {a: {w: ci(s(f"{a}4000", [w]) - s(f"{a}1000", [w])) for w in SW} for a in "AB"}
o["SPEC1000 − B4000"] = ci(s("SPEC1000") - s("B4000"))

K = (1, 2, 5, 10, 20)
v = lambda q, w: np.array([r["blad"][w][q] for r in Q])
wzgl = lambda a, b, w: ci((v(a, w) - v(b, w)) / v(b, w).mean())  # różnica w częściach średniego błędu b


def sr(a, b, sw=NOWE):
    """Względna różnica błędu, średnia po światach (każdy świat waży tyle samo)."""
    return ci(np.mean([(v(a, w) - v(b, w)) / v(b, w).mean() for w in sw], 0))


o["przewidywanie"] = {str(b): dict(
    nowe_wzgledem_A={q: sr(q, f"A{b}") for q in [f"B{b}|{k}" for k in (0, *K)] + [f"E{b}|{k}" for k in K] + [f"D{b}×{l}|{k}" for l in (0.3, 1.0, 3.0, 10.0) for k in K] + [f"C{b}", "SPEC1000"]},
    D_inne_wobec_x1={f"×{l}|{k}": sr(f"D{b}×{l}|{k}", f"D{b}×1.0|{k}") for l in (0.3, 3.0, 10.0) for k in K},
    po_swiatach={w: {q: wzgl(q, f"A{b}", w) for q in (f"B{b}|0", f"B{b}|5", f"B{b}|20", f"E{b}|5", f"E{b}|20", f"D{b}×1.0|5", f"D{b}×1.0|20", f"C{b}", "SPEC1000")} for w in SW},
    k_wobec_0={k: sr(f"B{b}|{k}", f"B{b}|0") for k in K}, k20_wobec_5=sr(f"B{b}|20", f"B{b}|5")) for b in (1000, 4000)}
# znak c jest umowny w każdym ziarnie: ustawiam go tak, żeby najlepsze c w znanym 14° było dodatnie
zn = lambda r, b: np.sign(r["c"][SW[0]][f"C{b}"]) or 1.0
o["c_wyrownane"] = {str(b): {w: {q: ci([zn(r, b) * r["c"][w][q] for r in Q]) for q in (f"C{b}", f"B{b}|1", f"B{b}|5", f"B{b}|20")} for w in SW} for b in (1000, 4000)}
o["E − B, przewidywanie"] = {str(b): {k: ci(np.mean([(v(f"E{b}|{k}", w) - v(f"B{b}|{k}", w)) / v(f"B{b}|{k}", w).mean() for w in NOWE], 0)) for k in K} for b in (1000, 4000)}
(KAT / "odpornosc_e20.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))


def druk(x, p=""):
    for k, w in x.items():
        if isinstance(w, dict):
            print(p + str(k)); druk(w, p + "  ")
        else:
            print(p + str(k), np.round(w, 3).tolist())


druk(o)
