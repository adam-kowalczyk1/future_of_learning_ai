"""E21: sprawdzenie reguły src/analysis/nowa_os.py na sztucznych danych liniowych (bez robota i bez sieci): r = Σ_k c_k(t) B_k φ(x) + szum. python scripts/E21_regula_symulacja.py [powtórzeń] → logs/E21/regula_symulacja.json"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.nowa_os import alarm, bez_stalego_bledu, decyzja  # noqa: E402

BLOK, HIST, KMAX = 40, 10, 6


def strumien(rng, n, osie, sila, rodzaj=""):
    """x_t skorelowane w czasie jak położenie klocka; osie niezależnie losowane co 40 pchnięć; sila = udział wariancji jednej osi wobec szumu."""
    X = rng.standard_normal((n, 8))
    for t in range(1, n):
        X[t, :2] = X[t, :2] * 0.3 + X[t - 1, :2] * 0.95 if t % BLOK else X[t, :2]
    F = np.column_stack([np.ones(n), X])
    B = rng.standard_normal((osie, 9, 3)) / 3
    c = np.repeat(rng.uniform(-np.sqrt(3), np.sqrt(3), (n // BLOK, osie)), BLOK, 0)
    R = rng.standard_normal((n, 3)) * (3 if rodzaj == "szum ×3" else 1) + np.sqrt(sila) * np.einsum("nk,nf,kfo->no", c, F, B)
    if rodzaj == "odstające 3%":
        R += rng.standard_t(2, (n, 3)) * 3 * (rng.random((n, 1)) < 0.03)
    if rodzaj == "jednorazowa anomalia":
        R[400:440] += F[400:440] @ rng.standard_normal((9, 3))
    if rodzaj == "za słaby model":
        R += 0.8 * np.sin(1.5 * X[:, :3]) + 0.5 * X[:, :1] * X[:, 2:5]
    return X, np.clip(R, -6, 6)


def wnioskuj(F, R, W, s2):
    """Posterior średnia c i drugi moment dla odcinka: r = F·(Σ c_k W_k) + szum, c ~ N(0, 1)."""
    G = np.einsum("nf,kfo->nok", F, W).reshape(-1, len(W))
    V = np.linalg.inv(G.T @ G / s2 + np.eye(len(W)))
    m = V @ G.T @ R.reshape(-1) / s2
    return m, V + np.outer(m, m)


def ucz(Fb, Rb, K, rng, it=25):
    """EM modelu z K osiami; start: główne składowe ocen wpływu w odcinkach."""
    s2 = float(np.mean([(r ** 2).mean() for r in Rb]))
    if not K:
        return np.zeros((0, 9, 3)), s2
    w = np.array([np.linalg.solve(f.T @ f + 5 * np.eye(9), f.T @ r).ravel() for f, r in zip(Fb, Rb)])
    U, S, Vt = np.linalg.svd(w, full_matrices=False)
    W = (Vt[:K] * S[:K, None] / np.sqrt(len(w))).reshape(K, 9, 3) + 1e-3 * rng.standard_normal((K, 9, 3))
    for _ in range(it):
        P, Q, e = 1e-3 * np.eye(9 * K), np.zeros((9 * K, 3)), 0.0
        for f, r in zip(Fb, Rb):
            m, M = wnioskuj(f, r, W, s2)
            P += np.kron(M, f.T @ f); Q += np.concatenate([a * (f.T @ r) for a in m])
        W = np.linalg.solve(P, Q).reshape(K, 9, 3)
        s2 = float(np.mean([((r - f @ np.einsum("k,kfo->fo", wnioskuj(f, r, W, s2)[0], W)) ** 2).mean() for f, r in zip(Fb, Rb)]))
    return W, s2


def odlozony(Fb, Rb, K, rng):
    """Błąd na pchnięciach HIST+1… każdego odłożonego odcinka po obejrzeniu pierwszych HIST (5-krotna walidacja po odcinkach)."""
    n, out = len(Fb), np.zeros(len(Fb))
    cz = np.arange(n) % 5
    for k in range(5):
        W, s2 = ucz([Fb[i] for i in range(n) if cz[i] != k], [Rb[i] for i in range(n) if cz[i] != k], K, rng)
        for i in np.nonzero(cz == k)[0]:
            m = wnioskuj(Fb[i][:HIST], Rb[i][:HIST], W, s2)[0] if K else np.zeros(0)
            out[i] = np.minimum(((Rb[i][HIST:] - Fb[i][HIST:] @ np.einsum("k,kfo->fo", m, W)) ** 2).sum(1), 50).mean()
    return out


def jeden(a):
    i, n, k, s, rodz = a
    rng = np.random.default_rng([i, 213, n, k, int(10 * s)])
    X, R = strumien(rng, n, k, s, rodz)
    al, p = alarm(X, R, seed=i)
    E = bez_stalego_bledu(X, R)  # model z K osiami dostaje reszty bez stałego błędu
    F = np.column_stack([np.ones(n), X])
    Fb, Rb = F.reshape(-1, BLOK, 9), E.reshape(-1, BLOK, 3)
    bl = [odlozony(Fb, Rb, 0, rng)]
    K = 0
    while K < KMAX:
        bl.append(odlozony(Fb, Rb, K + 1, rng))
        if not decyzja(bl[K], bl[K + 1])[0]:
            break
        K += 1
    return al, K, float(1 - bl[K].mean() / bl[0].mean())


if __name__ == "__main__":
    M, PR, wyn = int(sys.argv[1]) if len(sys.argv) > 1 else 100, int(sys.argv[2]) if len(sys.argv) > 2 else 5, {}
    PRZ = [(r or "brak zmiennej", 0, 0, r) for r in ("", "szum ×3", "odstające 3%", "jednorazowa anomalia", "za słaby model")] + [(f"{k} {'oś' if k == 1 else 'osie'}, siła {s}", k, s, "") for k in (1, 2, 4) for s in (0.1, 0.3, 1.0)]
    with Pool(PR) as p:
        for nm, k, s, r in PRZ:
            for n in (1000, 4000):
                m = M if n == 1000 or not k else M // 4  # światy bez zmiennej: pełna liczba powtórzeń (częstość fałszywych osi)
                W = p.map(jeden, [(i, n, k, s, r) for i in range(m)], chunksize=1)
                al, K = np.array([w[0] for w in W]), np.array([w[1] for w in W])
                v = wyn[f"{nm} | {n}"] = dict(alarm=float(al.mean()), dodano=float((K > 0).mean()), alarm_i_dodano=float((al & (K > 0)).mean()), srednia_osi=float(K.mean()), rozklad=np.bincount(K, minlength=KMAX + 1).tolist(), za_duzo=float((K > k).mean()), zysk=float(np.mean([w[2] for w in W])), powt=m)
                print(f"{nm:24s} n={n}: alarm {v['alarm']:.2f}, dodano ≥1 {v['dodano']:.2f}, osi {v['srednia_osi']:.2f} {v['rozklad']}, za dużo {v['za_duzo']:.2f}, zysk {v['zysk']:.2f}", flush=True)
    Path("logs/E21/regula_symulacja.json").write_text(json.dumps(wyn, indent=1, ensure_ascii=False))
