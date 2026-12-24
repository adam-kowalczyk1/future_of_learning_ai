"""Sprawdzenia E32. 1) model śledzenia klatka po klatce = paczką; 2) czy pewność spada w trakcie ruchu, zanim się skończy (nagrania z E31, prawda tylko do oceny); 3) planer po zgubieniu wybiera inne napędy i nadal zmierza do celu.   python test_e32.py"""
import glob

import numpy as np

import e32 as Z

E, R = Z.E, Z.R
if __name__ == "__main__":
    s = 198; U = Z.C32(Z.Q.model(s), None, s); c, e, u, g = np.zeros(6), np.zeros(6), np.array([320.0, 240.0]), np.array([380.0, 260.0]); U.k = (0, 1); U.nowy_cel(u, g); a, _ = U.ruch(u, e, c, g); z = a / np.linalg.norm(a); U.zle = [z]; b, _ = U.ruch(u, e, c, g); A = U.jak2(u, e, c); k = b @ z / np.linalg.norm(b); print("podobieństwo nowego kroku do złego (1 = ten sam)", k.round(3), "; przewidziane przesunięcie", (A @ a).round(1), "→", (A @ b).round(1)); assert k < 0.9 and np.linalg.norm(A @ b - (g - u)) < 0.5 * np.linalg.norm(g - u); U.zle = [-z]; assert np.allclose(U.ruch(u, e, c, g)[0], a)
    import modele31
    m = modele31.MODELE["tapir512"](); W = []; mx = 0
    for f in sorted(glob.glob(str(R / "logs/E31/surowe/*_c10[12]_*.npy"))):  # tylko płynna komenda
        I, z = np.load(f), np.load(f[:-3] + "npz"); uv, vis = z["uv"], z["vis"]; G = [I[i] for i in range(6, len(I), 6)]; m.start(I[0], uv[:1]); p, w = m.krok(G); m.start(I[0], uv[:1]); q = [m.krok(x) for x in G[:6]]; p, w, pp, ww = p[:6], w[:6], p, w; mx = max(mx, np.abs(p[:, 0] - np.array([x[0][0] for x in q])).max(), 50 * np.abs(w[:, 0] - np.array([x[1][0] for x in q])).max()); p, w = pp, ww
        for r in range(len(G) // 6):
            W.append((w[6 * r:6 * r + 6, 0], vis[6:][::6][6 * r:6 * r + 6], np.linalg.norm(p[6 * r:6 * r + 6, 0] - uv[6:][::6][6 * r:6 * r + 6], axis=1)))
    print("ruchów", len(W), "| paczka a klatka po klatce: największa różnica px (i 50 × pewność)", round(float(mx), 3)); assert mx < 0.5
    W = [x for i, x in enumerate(W) if i % 3 == 0 or W[i - 1][0][-1] >= .5]; print('ruchy zaczęte przy pewnym śledzeniu', len(W)); w, v, b = (np.array([x[i] for x in W]) for i in range(3)); k = w[:, -1] < 0.5; print("ruchy niepewne na końcu", k.sum(), "; pierwsze niepewne spojrzenie (1–6)", np.bincount((w[k] < 0.5).argmax(1) + 1, minlength=7)[1:]); print("ruchy z niepewnym spojrzeniem w środku, ale pewne na końcu", ((w[:, :-1] < 0.5).any(1) & ~k).sum()); print("spojrzenia: widać i pewny", (v & (w >= .5)).sum(), "widać i niepewny", (v & (w < .5)).sum(), "nie widać i pewny", (~v & (w >= .5)).sum(), "nie widać i niepewny", (~v & (w < .5)).sum(), "; błąd > 10 px wśród pewnych", (b[w >= .5] > 10).mean().round(3)); print("OK")
