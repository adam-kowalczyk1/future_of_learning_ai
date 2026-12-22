"""E31 pilotaż: wejścia jednostek 2. poziomu = ruch środka każdej części ciała (z modelu, bez patrzenia na obraz). Czy wagi 2×3 na jednej części przenoszą się między pozami po zmianie kamery?"""
import sys

import numpy as np

import offline3 as O

Q, E, T, torch = O.Q, O.E, O.T, O.torch
W = O.wczytaj("logs/E31/pilot/dane2/s*_B.json"); bl = lambda e, Y: np.linalg.norm(e, axis=1).mean() / np.linalg.norm(Y, axis=1).mean(); D, KN = {}, {}


def czesci(M, EE):
    """[n, 6, 3]: środek chmury punktów niesionych przez pierwsze k = 1..6 przegubów (brak punktów → środek wyższej części)."""
    L = M["L"]; X, k = M["Xr"], M["k"]; w = []
    with torch.no_grad():
        for j in range(1, 7):
            m = k == j; m = m if m.sum() > 5 else k == k.max(); x0 = X[m].median(0).values; w.append(L.ruch(x0.expand(len(EE), 3), T(EE) - T(M["em"]), torch.full((len(EE),), j)).numpy())
    return np.stack(w, 1).astype(float)


for s, OO in W.items():
    M = Q.model(s)["M"]; M = M.get("W5c_wyr", M.get("W5c")); KN[s] = [n for n, _ in E.swiaty(s)[0]] + ["U1"]; D[s] = []
    for o in OO:
        a, b = czesci(M, o["e"]), czesci(M, o["e2"]); D[s].append(dict(dX=(b - a) * 500, dY=o["u2"] - o["u"], z=a[..., 2]))
ks = {s: [i for i in range(1, 5) if KN[s][i].endswith(("K1", "K2"))] for s in D}; f = lambda x, Y, lm=1e3, W0=np.zeros((2, 3)): W0 + np.linalg.solve(x.T @ x + lm * np.eye(3), x.T @ (Y - x @ W0.T)).T
for j in ():
    wd = [bl(D[s][0]["dY"] - D[s][0]["dX"][:, j] @ f(D[s][0]["dX"][:, j], D[s][0]["dY"]).T, D[s][0]["dY"]) for s in D]; r0 = [bl(D[s][5]["dY"] - D[s][5]["dX"][:, j] @ f(D[s][0]["dX"][:, j], D[s][0]["dY"]).T, D[s][5]["dY"]) for s in D]
    kk = [bl(D[s][i]["dY"] - D[s][i]["dX"][:, j] @ f(D[s][i]["dX"][:, j], D[s][i]["dY"]).T, D[s][i]["dY"]) for s in D for i in ks[s]]
    on = [[bl(D[s][i]["dY"][n:] - D[s][i]["dX"][n:, j] @ f(D[s][i]["dX"][:n, j], D[s][i]["dY"][:n], 1e3, f(D[s][0]["dX"][:, j], D[s][0]["dY"])).T, D[s][i]["dY"][n:]) for s in D for i in ks[s]] for n in (1, 2, 3, 4, 6, 12, 20)]
    r1 = [bl(D[s][6]["dY"] - D[s][6]["dX"][:, j] @ f(D[s][1]["dX"][:, j], D[s][1]["dY"]).T, D[s][6]["dY"]) for s in D if 1 in ks[s]]
    x1 = [bl(D[s][7]["dY"] - D[s][7]["dX"][:, j] @ f(D[s][i]["dX"][:, j], D[s][i]["dY"]).T, D[s][7]["dY"]) for s in D for i in ks[s]]
    zly = [bl(D[s][i]["dY"] - D[s][i]["dX"][:, j] @ f(D[s][0]["dX"][:, j], D[s][0]["dY"]).T, D[s][i]["dY"]) for s in D for i in ks[s]]
    print(f"część {j + 1}: dom {np.median(wd):.2f} P0→R0 {np.median(r0):.2f} | kamera dopasowana {np.median(kk):.2f}, z wagami domu {np.median(zly):.2f}, po 1/2/3/4/6/12/20 {[round(float(np.median(o)), 2) for o in on]} | pamięć Z1→R1 {np.round(r1, 2)} | K1,K2→X1 {np.round(np.sort(x1), 2)}")
0 and print(len(D), "robotów; punkty na część", {s: np.bincount(Q.model(s)["M"].get("W5c_wyr", Q.model(s)["M"].get("W5c"))["k"].numpy(), minlength=7).tolist() for s in list(D)[:3]})
