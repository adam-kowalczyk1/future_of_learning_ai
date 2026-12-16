"""E21: minimalna reguła „czy w opisie świata brakuje zmiennej i czy warto ją dodać?” (projekt, PREREG Iteracja 122).

ALARM (tani, bez uczenia): brakująca zmienna zmienia się wolniej niż pchnięcia, więc błędy BLISKICH w czasie pchnięć mają wspólną przyczynę, a odległych nie.
  r'_t = r_t − b̂(x_t)                              (stały błąd modelu przy podobnym pchnięciu, regresja jądrowa uczona na INNYCH odcinkach czasu; za słaby model to nie brak zmiennej)
  g_t  = (Σ_φ⁻¹ φ(x_t)) ⊗ r'_t ;  Ω = sym E[g_s g_tᵀ | 2 ≤ |s−t| ≤ BLISKO]
  alarm, gdy λ_max(Ω) > kwantyl 1−α przy losowych znakach r'_t. Szum czujników jest niezależny, więc daje zero bez względu na wielkość.
DECYZJA (po nauczeniu modelu z K+1 osiami): D_b = błąd(K) − błąd(K+1) na PRZYSZŁYCH pchnięciach odłożonego odcinka b, gdy oba modele widziały tylko jego przeszłość.
  oś zostaje, gdy średnie D_b > 0 (test losowych znaków, jednostronny, α) i zysk ≥ DELTA błędu(K). Kończymy przy pierwszym „nie”, więc P(za dużo osi) ≤ α."""
import numpy as np

BLISKO, ODC, N_LOS, DELTA = 12, 5, 200, 0.02


def bez_stalego_bledu(X, R, lam=1.0):
    """R minus przewidywalna z samego pchnięcia część błędu; regresja jądrowa uczona poza własnym odcinkiem czasu."""
    Z, n, E = (X - X.mean(0)) / (X.std(0) + 1e-9), len(X), np.zeros_like(R)
    K = np.exp(-((Z[:, None] - Z[None]) ** 2).sum(-1) / (2 * 2.0 * X.shape[1]))
    cz = np.arange(n) * ODC // n
    for k in range(ODC):
        a, b = cz != k, cz == k
        m = R[a].mean(0)
        E[b] = R[b] - m - K[np.ix_(b, a)] @ np.linalg.solve(K[np.ix_(a, a)] + lam * np.eye(a.sum()), R[a] - m)
    return E


def lam_max(A, R):
    g = (A[:, :, None] * R[:, None]).reshape(len(A), -1)
    S = sum(g[:-l].T @ g[l:] / (len(g) - l) for l in range(2, BLISKO + 1))
    return float(np.linalg.eigvalsh(S + S.T)[-1])


def alarm(X, R, alfa=0.05, seed=0):
    """→ (czy alarm, p)."""
    X, rng = np.asarray(X, float), np.random.default_rng(seed)
    R = np.clip(bez_stalego_bledu(X, np.clip(np.asarray(R, float), -3, 3)), -3, 3)
    F = np.column_stack([np.ones(len(X)), (X - X.mean(0)) / (X.std(0) + 1e-9)])
    A = F @ np.linalg.inv(F.T @ F / len(F) + 0.05 * np.eye(F.shape[1]))
    l0 = lam_max(A, R)
    p = (1 + sum(lam_max(A, R * rng.choice([-1.0, 1.0], (len(R), 1))) >= l0 for _ in range(N_LOS))) / (1 + N_LOS)
    return p <= alfa, float(p)


def decyzja(blad_K, blad_K1, alfa=0.05, delta=DELTA):
    """Błędy na przyszłych pchnięciach odłożonych odcinków [b] → czy nowa oś zostaje."""
    a, b = np.asarray(blad_K, float), np.asarray(blad_K1, float)
    D = a - b
    if np.allclose(D, 0):
        return False, 1.0, 0.0
    z = np.random.default_rng(0).choice([-1.0, 1.0], (4000, len(D)))
    p = float((1 + (z @ D >= D.sum()).sum()) / 4001)
    return bool(p <= alfa and D.mean() >= delta * a.mean()), p, float(D.mean() / a.mean())
