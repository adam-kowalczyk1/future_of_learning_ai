"""E31: ocena zapisanych torów (porownaj31.py, odniesienie.py) na końcach ruchów. Prawda tylko tutaj.
Dla modeli wielopunktowych także: grupa = położenie wyliczone z sąsiadów (lokalna afiniczność, RANSAC), niezg = odległość toru punktu od grupy (samoocena bez prawdy).
  python ocena.py KATALOG"""
import re
import sys
from pathlib import Path

import cv2
import numpy as np


def grupa(P0, P, w, u0):
    """Położenie punktu z ruchu sąsiadów; zwraca też udział sąsiadów zgodnych z jedną afinicznością."""
    ok = w > 0.3; ok = ok if ok.sum() >= 6 else np.ones(len(w), bool); M, q = cv2.estimateAffine2D(P0[ok].astype(np.float32), P[ok].astype(np.float32), method=cv2.RANSAC, ransacReprojThreshold=3.0)
    return (P.mean(0), 0.0) if M is None else (M[:, :2] @ u0 + M[:, 2], float(q.mean()))


def auc(z, zly):
    """P(samoocena gorsza dla błędnego niż dla dobrego); 0,5 = nic nie mówi."""
    a, b = z[zly], z[~zly]; return float("nan") if not len(a) or not len(b) else float((a[:, None] > b[None]).mean() + 0.5 * (a[:, None] == b[None]).mean())


def wczytaj(kat, pasuje=""):
    D = {}
    for f in sorted(Path(kat).glob("*.npz")):
        c, m = re.match(r"(.*?_\d+)_([a-z]+\d*_k\d)$", f.stem).groups()
        if pasuje in m: D.setdefault(m, {})[c] = dict(np.load(f))
    return D


def cechy(Z):
    n = len(Z["uv"]); K = Z["KP"][:, 0]; r = dict(p=K, w=Z["KW"][:, 0], uv=Z["uv"], vis=Z["vis"].astype(bool), nr=np.arange(n))
    if Z["KP"].shape[1] > 6:
        G = [grupa(Z["P0"][1:], Z["KP"][j, 1:], Z["KW"][j, 1:], Z["P0"][0]) for j in range(n)]; r["gr"], r["zg"] = np.array([g[0] for g in G]), np.array([g[1] for g in G]); r["niezg"] = np.linalg.norm(r["gr"] - K, axis=1)
    return r


if __name__ == "__main__":
    D = {m: {c: cechy(Z) for c, Z in d.items()} for m, d in wczytaj(sys.argv[1]).items()}; wsp = set.intersection(*[set(d) for d in D.values() if len(d) >= max(map(len, D.values())) - 0]); T = wczytaj(sys.argv[1])
    print("wspólne nagrania:", len(wsp), "| końce ruchów, wszystkie / tylko widoczne w chwili pomiaru")
    for m, d in D.items():
        if not wsp <= set(d):
            print(m, "niepełne:", len(d)); continue
        X = [d[c] for c in sorted(wsp)]; J = lambda k: np.concatenate([x[k] for x in X]); v, nr = J("vis"), J("nr"); t = np.concatenate([T[m][c]["T"] for c in wsp]); k = int(m[-1]); mr = 1e3 * np.mean(t) * (36 // k if "P0" and T[m][sorted(wsp)[0]]["KP"].shape[1] > 6 else 1)
        for co in ("p",) + (("gr",) if "gr" in X[0] else ()):
            e = np.linalg.norm(J(co) - J("uv"), axis=1); q = lambda x: f"med {np.median(x):5.1f} p75 {np.percentile(x, 75):6.1f} ≤5 {np.mean(x <= 5):.2f} ≤10 {np.mean(x <= 10):.2f}"; zly = e > 10
            d = np.concatenate([np.linalg.norm(np.diff(np.vstack([T[m][c]["P0"][:1], T[m][c]["uv"]]), axis=0), axis=1) for c in sorted(wsp)]); print(f"{m:12s}{co:3s} n={len(e)} {q(e)} | wid. n={v.sum()} {q(e[v])} | med po ruchu 1/3/5: {np.median(e[nr == 0]):.1f}/{np.median(e[nr == 2]):.1f}/{np.median(e[nr == 4]):.1f} | AUC pewność {auc(-J('w'), zly):.2f}" + (f" niezgoda {auc(J('niezg'), zly):.2f} udział zgodnych {auc(-J('zg'), zly):.2f}" if "gr" in X[0] else "") + f" | ≤10 px dla ruchów <50/50–120/>120 px: {np.mean(e[d < 50] <= 10):.2f}/{np.mean(e[(d >= 50) & (d < 120)] <= 10):.2f}/{np.mean(e[d >= 120] <= 10):.2f} | {mr:.0f} ms/ruch")
