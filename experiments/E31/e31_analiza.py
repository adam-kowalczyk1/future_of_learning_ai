"""E31: analiza według E31_PREREGISTRATION.md (zamrożona przed egzaminem). Jednostka: robot (średnia z zestawów celów); pary po robocie; bootstrap mediany, rng(0), 10 000, przedział 99,6%.
  python e31_analiza.py WYJŚCIE.json KATALOG_IDEAL[,KATALOG...] [KATALOG_RGB]"""
import json
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "experiments/E30"))
from e30_analiza import boot, lepszy, niegorszy  # noqa: E402  (te same reguły werdyktów i DELTA = 0,5 celu co w E30)

ZM = ("Z1", "Z2", "Z3", "Z4", "R0", "R1", "X1", "X2", "U1")
PIERW, PROC = 5, 0.10  # błąd przewidywania w pierwszych 5 ruchach okresu; najmniejszy ważny spadek 10%


def wczytaj(kat):
    D = {}
    for k, K in enumerate(kat.split(",")):
        for f in sorted((R / K).glob("s*_*.json")):
            s, w = f.stem.split("_", 1); D.setdefault(w, {}).setdefault(int(s[1:]), {})[k] = {o["nazwa"].split(":")[0]: o for o in json.load(open(f))["okresy"]}
    return D


def cele(o, do=99): return sum(c["trafiony"] for c in o["cele"] if c["n_po"] <= do)


def blad(o, od=0, do=PIERW):
    """Błąd przewidzianego skutku / długość ruchu, zanim uczeń zobaczył skutek; pojedynczy błąd ucięty na 100 px."""
    k = [k for c in o["cele"] for k in c["kroki"]][od:do]; e = sum(min(np.hypot(*np.subtract(q["pred"], q["u2"])), 100.0) for q in k if q.get("pred") is not None); return e / (sum(np.hypot(*np.subtract(q["u"], q["u2"])) for q in k) + 1e-9)


def na_robota(D, w, okr, f=cele): return {s: float(np.mean([np.mean([f(o[n]) for n in okr if n in o]) for o in Z.values()])) for s, Z in D[w].items()}


def roz(D, a, b, okr, f=cele): x, y = na_robota(D, a, okr, f), na_robota(D, b, okr, f); return [x[s] - y[s] for s in sorted(set(x) & set(y))]


def mniejszy(D, a, b, okr):
    """„Błąd a mniejszy niż b”: iloraz błędów na robota; POTWIERDZONE, gdy przedział < 1 i mediana ≤ 0,9; ODRZUCONE, gdy cały przedział > 0,9; inaczej NIEROZSTRZYGNIĘTE."""
    x, y = na_robota(D, a, okr, blad), na_robota(D, b, okr, blad); q = [x[s] / y[s] for s in sorted(set(x) & set(y))]; c = boot(q); m = float(np.median(q)); return dict(iloraz=round(m, 3), ci996=c, n=len(q), werdykt="POTWIERDZONE" if c[1] < 1 and m <= 1 - PROC else "ODRZUCONE" if c[0] > 1 - PROC else "NIEROZSTRZYGNIĘTE")


def tabela(D, f=cele): return {w: {n: round(float(np.median(list(na_robota(D, w, (n,), f).values()))), 2) for n in ("P0",) + ZM if all(n in o for Z in D[w].values() for o in Z.values())} | dict(zmiany=round(float(np.median(list(na_robota(D, w, ZM, f).values()))), 2), n=len(D[w])) for w in D}


def pamiec(D, W, d=""):
    ma = lambda *w: all(x + d in D for x in w); q = lambda a, b, okr: roz(D, a + d, b + d, okr)
    if ma("A", "C"): W["J1 jednostki dwupoziomowe > serwo: C > A, wszystkie zmiany"] = lepszy(q("C", "A", ZM)); W["J3 utrata napędu: C > A, U1"] = lepszy(q("C", "A", ("U1",)))
    if ma("B", "C"): W["J2 jednostki > model + serwo z E30: C > B, wszystkie zmiany"] = lepszy(q("C", "B", ZM))
    if ma("C", "D"): W["M1 przypominanie, cała lista: D > C, R0 i R1"] = lepszy(q("D", "C", ("R0", "R1")))
    if ma("C", "E"):
        W["M2 przypominanie, wybór osobny: E > C, R0 i R1"] = lepszy(q("E", "C", ("R0", "R1"))); W["M3 przypominanie w pierwszych 5 ruchach: błąd E < C, R0 i R1"] = mniejszy(D, "E" + d, "C" + d, ("R0", "R1"))
        W["M5 generalizacja na niewidzianą kombinację: błąd E < C w pierwszych 5 ruchach, X1"] = mniejszy(D, "E" + d, "C" + d, ("X1",)); W["M6 szybsze uczenie całkiem nowego świata: E > C, X2"] = lepszy(q("E", "C", ("X2",))); W["M8 pamięć nie szkodzi: E ≥ C, Z2–Z4, X2, U1"] = niegorszy(q("E", "C", ("Z2", "Z3", "Z4", "X2", "U1")))
    if ma("D", "E"): W["M4 wybór osobny > cała lista: E > D, X1 i U1"] = lepszy(q("E", "D", ("X1", "U1")))
    if ma("E", "Etas"): W["M7 liczy się treść: E > Etas, R0, R1 i X1"] = lepszy(q("E", "Etas", ("R0", "R1", "X1")))
    if ma("C", "Dwyr"): W["M9 sufit pamięci: Dwyr > C, R0, R1, X1 i U1"] = lepszy(q("Dwyr", "C", ("R0", "R1", "X1", "U1")))
    op = lambda x: dict(mediana=round(float(np.median(x)), 3), ci996=boot(x)); P = [(a, b) for a, b in (("D", "C"), ("E", "C"), ("E", "D"), ("D", "Dtas"), ("E", "Etas"), ("Dwyr", "C"), ("C", "A"), ("C", "B"), ("B", "A")) if ma(a, b)]
    W["opisowo cele"] = {f"{a}-{b} {n}": op(q(a, b, (n,))) for a, b in P for n in ("P0",) + ZM}; W["opisowo błąd pierwszych 5 ruchów (iloraz)"] = {f"{a}/{b} {n}": mniejszy(D, a + d, b + d, (n,)) for a, b in P if a != "B" and b not in "AB" for n in ZM}


def widzenie(D, W):
    """D: biegi części W: ten sam uczeń C z różnymi pomiarami, w tym „C@ideal”, wszystkie od okresu Z1."""
    okr = ("Z1", "Z2"); X = D; r = lambda a, b: roz(X, a, b, okr)
    ma = lambda *w: set(w) <= set(D)
    if ma("C@tapir512+", "C@dis"): W["W1 gotowy model poprawia sterowanie: C@tapir512+ > C@dis"] = lepszy(r("C@tapir512+", "C@dis"))
    if ma("C@tapir512+", "C@tapir512"): W["W2 samoocena pomaga: C@tapir512+ > C@tapir512"] = lepszy(r("C@tapir512+", "C@tapir512"))
    if ma("C@tapir512+"): W["W3 widzenie wystarcza: C@tapir512+ ≥ pomiar idealny − 0,5"] = niegorszy(r("C@tapir512+", "C@ideal"))
    W["cele opisowo widzenie"] = {f"{x} - {y}": dict(mediana=round(float(np.median(d)), 3), ci996=boot(d)) for x in D for y in ("C@dis", "C@ideal") if x != y and x.startswith("C@") for d in [r(x, y)]}
    for w in [x for x in D if "@" in x]:
        K = [k for Z in D[w].values() for o in Z.values() for n in okr if n in o for c in o[n]["cele"] for k in c["kroki"]]; e = np.array([np.hypot(*np.subtract(k["m"], k["u2"])) for k in K]); z = np.array([k["zm"] for k in K]); nr = np.array([i for Z in D[w].values() for o in Z.values() for n in okr if n in o for c in o[n]["cele"] for i in range(len(c["kroki"]))]); pw = np.array([k["w"] for k in K]); zl = e > 10
        W.setdefault("widzenie opisowo", {})[w] = dict(n=len(K), cele=round(float(np.median(list(na_robota(D, w, okr).values()))), 2), pokrycie=round(float(z.mean()), 2), blad_med=round(float(np.median(e)), 1), blad_p90=round(float(np.percentile(e, 90)), 1), zmierzone_med=round(float(np.median(e[z])), 1), zmierzone_ponad10=round(float(np.mean(e[z] > 10)), 2), po_ruchu={int(i) + 1: round(float(np.median(e[nr == i])), 1) for i in range(8) if (nr == i).sum() > 10}, auc=None if w.endswith("dis") or not zl.any() or zl.all() else round(float((pw[zl][:, None] < pw[~zl][None]).mean() + 0.5 * (pw[zl][:, None] == pw[~zl][None]).mean()), 2), ms=float(np.median([k["ms"] for k in K])))


if __name__ == "__main__":
    W = {}; D = wczytaj(sys.argv[2]); W["mediany cele/40"], W["mediany błąd 5 ruchów"] = tabela(D), {w: v for w, v in tabela(D, blad).items() if w != "A"}; pamiec(D, W)
    if len(sys.argv) > 3 and (R / sys.argv[3]).exists():
        S = wczytaj(sys.argv[3]); W["RGB mediany"] = tabela(S); widzenie(S, W); V = {}; pamiec(S, V, "@tapir512+"); W["RGB pamięć (tylko opisowo)"] = V
    t = json.dumps(W, ensure_ascii=False, indent=1); (R / sys.argv[1]).write_text(t); print(t if len(t) < 30000 else json.dumps({k: v for k, v in W.items() if not k.startswith("opisowo")}, ensure_ascii=False, indent=1))
