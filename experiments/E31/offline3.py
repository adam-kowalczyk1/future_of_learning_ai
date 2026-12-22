"""E31 pilotaż: relacje warstwowe. Warstwa 1: komenda → enkoder (kanał po kanale). Warstwa 2: ruch punktu w wewnętrznej przestrzeni modelu (3 liczby, W5c) → ruch w obrazie (wagi 2×3).
Pytanie: czy te małe listy relacji przenoszą się między pozami (warte pamiętania) i czy składają się przy zmianach łączonych."""
import glob
import json
import os
import sys

import numpy as np
import torch

os.chdir("/Users/admin/future_of_learning_ai"); sys.path.insert(0, "experiments/E31")
import e31 as Q  # noqa: E402

E, T = Q.E, Q.E.T


def wczytaj(wz):
    W = {}
    for f in sorted(glob.glob(wz)):
        J = json.load(open(f)); W[J["robot"]] = [{**{q: np.array([k[q] for x in o["cele"] for k in x["kroki"]]) for q in ("c", "cn", "e", "e2", "u", "u2")}, "gi": np.array([x["gi"] for x in o["cele"] for _ in x["kroki"]])} for o in J["okresy"]]
    return W


def X3(M, u, e, E1):
    """Położenia punktu w przestrzeni modelu przy e i E1 (punkt wybrany jak w W5c)."""
    L = M["L"]; kk, zz = E.wybierz(M, u, e); kq = torch.tensor([kk])
    with torch.no_grad():
        Xq = L.ruch(L.wstecz(T(np.asarray(u)[None]), torch.tensor([zz])), T((e - M["em"])[None]), kq, True); X = L.ruch(Xq.expand(len(E1), 3), T(np.asarray(E1)) - T(M["em"]), kq.expand(len(E1)))
        return X.numpy().astype(float), L.rzut(X).numpy().astype(float)


def rls(X, Y, W0, lm): return W0 + np.linalg.solve(X.T @ X + lm * np.eye(X.shape[1]), X.T @ (Y - X @ W0.T)).T


if __name__ == "__main__":
    W = wczytaj("logs/E31/pilot/dane2/s*_B.json"); bl = lambda e, Y: np.linalg.norm(e, axis=1).mean() / np.linalg.norm(Y, axis=1).mean(); D = {}; KN = {}
    for s, OO in W.items():
        M = Q.model(s)["M"]; M = M.get("W5c_wyr", M.get("W5c")); D[s] = []; KN[s] = [n for n, _ in E.swiaty(s)[0]]
        for o in OO:
            Z = [X3(M, u, e, np.stack([e, e2])) for u, e, e2 in zip(o["u"], o["e"], o["e2"])]; D[s].append(dict(dX=np.array([z[0][1] - z[0][0] for z in Z]), dn=np.array([z[1][1] - z[1][0] for z in Z]), dY=o["u2"] - o["u"], z=np.array([z[0][0, 2] for z in Z]), a=o["cn"] - o["c"], de=o["e2"] - o["e"], c=o["cn"], e2=o["e2"]))
    ks = {s: [i for i in range(1, 5) if KN[s][i].endswith(("K1", "K2"))] for s in D}; ns = {s: [i for i in range(1, 5) if i not in ks[s]] for s in D}
    med = lambda f, idx: round(float(np.median([f(D[s], i) for s in D for i in idx(s)])), 2)
    nom = lambda d, i: bl(d[i]["dY"] - d[i]["dn"], d[i]["dY"])
    print("model przy PRAWDZIWYCH enkoderach: dom", med(nom, lambda s: [0]), "R0", med(nom, lambda s: [5]), "napędy", med(nom, lambda s: ns[s]), "kamera", med(nom, lambda s: ks[s]), "U1", med(nom, lambda s: [9]))
    x = lambda q: q["dX"] / q["z"][:, None] * 500
    P0 = {s: rls(x(D[s][0]), D[s][0]["dY"], np.zeros((2, 3)), 1e2) for s in D}
    for lm in (1e3, 1e4, 1e5):
        fit = lambda d, i, s, n=None: rls(x(d[i])[:n], d[i]["dY"][:n], P0[s], lm); sid = {id(D[s]): s for s in D}
        wl = lambda d, i: bl(d[i]["dY"] - x(d[i]) @ fit(d, i, sid[id(d)]).T, d[i]["dY"]); on = lambda n: (lambda d, i: bl(d[i]["dY"][n:] - x(d[i])[n:] @ fit(d, i, sid[id(d)], n).T, d[i]["dY"][n:]))
        print("wagi 2×3, lm", lm, "| kamera dopasowane", med(wl, lambda s: ks[s]), "napędy", med(wl, lambda s: ns[s]), "| kamera po 3/6/12/20", [med(on(n), lambda s: ks[s]) for n in (3, 6, 12, 20)])
        r1 = [bl(D[s][6]["dY"] - x(D[s][6]) @ fit(D[s], 1, s).T, D[s][6]["dY"]) for s in D if 1 in ks[s]]; print("   pamięć Z1→R1 (kamera)", np.round(r1, 2))
    h = [np.abs(d["e2"] - d["c"]) for s in D for d in D[s][:1]]; print("enkoder − komenda w domu, mediana na kanał", np.median(np.vstack(h), 0).round(3))
    print("warstwa 1: de/da, robot", list(D)[0], {i: np.round([np.median((D[list(D)[0]][i]["de"] / np.where(np.abs(D[list(D)[0]][i]["a"]) > .03, D[list(D)[0]][i]["a"], np.nan))[:, j][~np.isnan((D[list(D)[0]][i]["de"] / np.where(np.abs(D[list(D)[0]][i]["a"]) > .03, D[list(D)[0]][i]["a"], np.nan))[:, j])]) for j in range(6)], 2).tolist() for i in (0, ns[list(D)[0]][0], 9)})
