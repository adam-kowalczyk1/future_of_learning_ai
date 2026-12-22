"""E31 pilotaż: górna granica pamięci kamery: 6 liczb sztywnego obrotu i przesunięcia (wiedza o geometrii) wobec wag 2×3 bez geometrii; ta sama część ciała (5)."""
import numpy as np

import offline4 as F

O, E, Q, W, bl = F.O, F.E, F.Q, F.W, F.bl
S = {}
for s, OO in W.items():
    M = Q.model(s)["M"]; M = M.get("W5c_wyr", M.get("W5c")); L = M["L"]; X = M["Xr"].numpy(); S[s] = dict(f=float(L.lf.exp()), sr=np.median(X[(M["k"] >= 3).numpy()], 0), d=[(F.czesci(M, o["e"])[:, 4], F.czesci(M, o["e2"])[:, 4], o["u"], o["u2"]) for o in OO])


def rot(r):
    t = np.linalg.norm(r) + 1e-12; k = r / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def pr(q, X, f, sr): Y = (X - sr) @ rot(q[:3]).T + sr + q[3:]; return f * Y[:, :2] / np.maximum(Y[:, 2:], 0.05) + [320, 240]


def gn(q0, X1, X2, u, u2, f, sr, it=12, sq=(0.5, 0.5, 0.5, .15, .15, .15), sp=25.0, delta=30.0):
    """MAP: różnice położeń (12 px szumu) + słabo położenie bezwzględne (punkt jest gdzieś na części: sp px); kilka startów."""
    naj = (1e18, q0); d = u2 - u; Y = np.r_[(d / 12).ravel(), (u / sp).ravel()]; sq = np.array(sq); g = lambda q: (lambda a, b: np.r_[((b - a) / 12).ravel(), (a / sp).ravel()])(pr(q, X1, f, sr), pr(q, X2, f, sr))
    for st in [np.zeros(6)] + [np.r_[v, 0, 0, 0] for v in np.vstack([np.eye(3), -np.eye(3)]) * 0.4]:
        q = q0 + st
        for _ in range(it):
            r = Y - g(q); w = 1 / (1 + (r / 3) ** 2); J = np.stack([(g(q + h) - g(q - h)) / 2e-3 for h in np.eye(6) * 1e-3], 1); q = q + np.clip(np.linalg.solve((J * w[:, None]).T @ J + np.diag(1 / sq ** 2), (J * w[:, None]).T @ r - (q - q0) / sq ** 2), -.3, .3)
        r = Y - g(q); c = (np.log1p((r / 3) ** 2) * 9).sum() + (((q - q0) / sq) ** 2).sum(); naj = min(naj, (c, q), key=lambda x: x[0])
    return naj[1]


if __name__ == "__main__":
    bw = lambda s, i, q, a=0, b=None: (lambda X1, X2, u, u2: bl((u2 - u)[a:b] - (pr(q, X2, S[s]["f"], S[s]["sr"]) - pr(q, X1, S[s]["f"], S[s]["sr"]))[a:b], (u2 - u)[a:b]))(*S[s]["d"][i]); fit = lambda s, i, n=None, q0=np.zeros(6): gn(q0, *[z[:n] for z in S[s]["d"][i]], S[s]["f"], S[s]["sr"])
    md = lambda v: round(float(np.median(v)), 2); ks = F.ks; H = {s: fit(s, 0) for s in S}; print("dom", md([bw(s, 0, H[s]) for s in S]), "R0", md([bw(s, 5, H[s]) for s in S]))
    Kf = {(s, i): fit(s, i, None, H[s]) for s in S for i in ks[s]}; print("kamera wagami domu", md([bw(s, i, H[s]) for s, i in Kf]), "dopasowana", md([bw(s, i, q) for (s, i), q in Kf.items()]), "po 1/2/3/4/6/12/20", [md([bw(s, i, fit(s, i, n, H[s]), n) for s, i in Kf]) for n in (1, 2, 3, 4, 6, 12, 20)])
    print("pamięć Z1→R1 (kamera)", [round(bw(s, 6, Kf[s, 1]), 2) for s in S if (s, 1) in Kf], "z wagami domu", [round(bw(s, 6, H[s]), 2) for s in S if (s, 1) in Kf])
    print("pamięć K→X1 (właściwa = mniejsza)", [min(round(bw(s, 7, Kf[s, i]), 2) for i in ks[s]) for s in S], "z domu", [round(bw(s, 7, H[s]), 2) for s in S]); print({k: np.degrees(q[:3] - H[k[0]][:3]).round(0).tolist() for k, q in list(Kf.items())[:4]})
