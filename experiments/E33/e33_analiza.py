"""E33: analiza według E33_PREREGISTRATION.md. Jednostka: robot (mediana po jego zasłoniętych pozach z obu zestawów celów); bootstrap mediany po robotach, rng(0), 10 000, przedział 99%.
  python e33_analiza.py KATALOG WYJŚCIE.json"""
import glob
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E30"))
from e30_analiza import boot  # noqa: E402

PROG, MIN_N = 10.0, 5


def wczytaj(kat):
    D = {}
    for f in sorted(glob.glob(f"{kat}/*.json")):
        for k, v in json.load(open(f)).items():
            p, w = k.split("|"); D.setdefault(w, {}).setdefault(int(re.search(r"s(\d+)_", Path(p).name)[1]), []).append(np.array(v, float))
    return {w: {s: np.concatenate(x) for s, x in d.items()} for w, d in D.items()}


def ponizej(x, prog):
    c = boot(x, 0.5); return dict(mediana=round(float(np.median(x)), 2), ci99=c, n=len(x), roboty=np.round(x, 1).tolist(), werdykt="POTWIERDZONE" if c[1] <= prog else "ODRZUCONE" if c[0] > prog else "NIEROZSTRZYGNIĘTE")


def mniejszy(a, b):
    q = np.array(a) / np.array(b); c = boot(q, 0.5); m = float(np.median(q)); return dict(iloraz=round(m, 3), ci99=c, n=len(q), mediany=[round(float(np.median(a)), 1), round(float(np.median(b)), 1)], werdykt="POTWIERDZONE" if c[1] < 1 and m <= 0.9 else "ODRZUCONE" if c[0] > 0.9 else "NIEROZSTRZYGNIĘTE")


if __name__ == "__main__":
    D = wczytaj(sys.argv[1]); G, G0 = D["G1"], D.get("G0"); R = sorted(G); h3 = lambda A: (A[:, 3] == 0) & (A[:, 2] >= 3); p1 = lambda A: A[:, 6] == 1; W = {}
    r3 = [s for s in R if h3(G[s]).sum() >= MIN_N]; W["H1 zasłonięty punkt po co najmniej 3 widzianych pozach: błąd ≤ 10 px"] = ponizej([np.median(G[s][h3(G[s]), 4]) for s in r3], PROG)
    W["H2 pierwszy raz zasłonięty: geometria < uczeń C z E31"] = mniejszy([np.median(G[s][p1(G[s]), 4]) for s in R], [np.median(G[s][p1(G[s]), 7]) for s in R])
    if G0: W["H3 doszlifowanie modelu ciała w życiu pomaga: G1 < G0, wszystkie zasłonięte"] = mniejszy([np.median(G[s][G[s][:, 3] == 0, 4]) for s in R], [np.median(G0[s][G0[s][:, 3] == 0, 4]) for s in R])
    op = lambda f, c=4, X=G: dict(mediana=round(float(np.median([np.median(X[s][f(X[s]), c]) for s in R if f(X[s]).any()])), 1), n=int(sum(f(X[s]).sum() for s in R)), do10=round(float(np.mean(np.concatenate([X[s][f(X[s]), c] for s in R]) <= 10)), 2))
    W["opisowo"] = {"zasłonięte wszystkie": op(lambda A: A[:, 3] == 0), "zasłonięte ≥3": op(h3), "widoczne": op(lambda A: A[:, 3] == 1), "widoczne, uczeń C": op(lambda A: A[:, 3] == 1, 7), "pierwszy raz zasłonięte": op(p1), "pierwszy raz zasłonięte, uczeń C": op(p1, 7), **{f"zasłonięte po {i} widzianych": op(lambda A, i=i: (A[:, 3] == 0) & (A[:, 2] == i)) for i in range(1, 6)}, **{f"zasłonięte, okres {i}": op(lambda A, i=i: (A[:, 3] == 0) & (A[:, 0] == i)) for i in range(int(max(G[s][:, 0].max() for s in R)) + 1)}, "zasłonięte ≥3, druga połowa życia": op(lambda A: h3(A) & (A[:, 0] >= 5))}
    t = json.dumps(W, ensure_ascii=False, indent=1); Path(sys.argv[2]).write_text(t); print(t)
