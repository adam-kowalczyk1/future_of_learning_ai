"""E21: ukryte osie świata (PREREG Iteracja 122). Model: r_t = Σ_k c_k(t)·g_k(x_t) + szum, r = wybielona reszta części wspólnej, H[t, :, k] = g_k(x_t) = wpływ osi k na skutek pchnięcia t.
c jest stałe na nieznanych odcinkach; robot nie dostaje granic, liczby osi ani nazw właściwości. Wszystko ma postać zamkniętą (numpy).

  filtr(...)     rozkład c_t wyłącznie z przeszłości, niewiadoma chwila ostatniej zmiany (Adams i MacKay 2007, długość odcinka ≤ LMAX)
  odcinki(...)   najbardziej prawdopodobny podział całej przeszłości na odcinki (programowanie dynamiczne)
  os_z_reszt     kierunek nowej osi: główny wektor własny kowariancji opóźnionej g_s g_tᵀ (szum niezależny w czasie daje zero)
  ucz(...)       wersja liniowa g_k(x) = W_k φ(x) do testów: odcinki i c → W (regresja), W → odcinki i c
  Zaklad         proces zakładów: oś zostaje, gdy kapitał ≥ 1/α; nierówność Ville'a ogranicza szansę przyjęcia zbędnej osi do α"""
import numpy as np

LMAX, OPOZN = 80, 12


def _ewidencja(G, b):
    """log ∫ exp(bᵀc − cᵀGc/2) N(c|0,I) dc i średnia a posteriori; G [..., K, K], b [..., K]."""
    A = G + np.eye(G.shape[-1])
    m = np.linalg.solve(A, b[..., None])[..., 0]
    return 0.5 * (b * m).sum(-1) - 0.5 * np.linalg.slogdet(A)[1], m


def wplyw(F, W):
    """Liniowy wpływ osi: [n, 3, K]."""
    return np.einsum("nf,kfo->nok", F, W)


def _stat(H, R):
    G, b = np.einsum("nok,nol->nkl", H, H), np.einsum("nok,no->nk", H, R)
    z = lambda a: np.concatenate([np.zeros((1, *a.shape[1:])), np.cumsum(a, 0)])
    return z(G), z(b)


def filtr(H, R, h):
    """Najlepsze c przed każdym pchnięciem, wyłącznie z przeszłości: [n + 1, K] (ostatni wiersz: po wszystkich pchnięciach). h: szansa zmiany świata na jedno pchnięcie."""
    n, K = len(H), H.shape[2]
    C = np.zeros((n + 1, K))
    if not K:
        return C
    G, b = _stat(H, R)
    a, l1, lh = np.full(n + 1, -np.inf), np.log(1 - h), np.log(h)  # a[s]: log P(reszty przed s, odcinek zaczyna się w s)
    a[0] = 0.0
    for t in range(1, n + 1):
        s = np.arange(max(0, t - LMAX), t)
        ev, m = _ewidencja(G[t] - G[s], b[t] - b[s])
        l = a[s] + (t - s) * l1 + ev
        a[t] = np.logaddexp.reduce(l) + lh
        p = np.exp(l - np.logaddexp(a[t], np.logaddexp.reduce(l)))  # z szansą, że świat właśnie się zmienił (wtedy c = 0)
        C[t] = p @ m
    return C


def odcinki(H, R, h):
    """Najlepszy podział: lista (początek, koniec, c, V+ccᵀ). Koszt granicy log((1−h)/h)."""
    n, K = len(H), H.shape[2]
    G, b = _stat(H, R)
    naj, skad, kara = np.full(n + 1, -np.inf), np.zeros(n + 1, int), np.log((1 - h) / h)
    naj[0] = kara
    for t in range(1, n + 1):
        s = np.arange(max(0, t - 2 * LMAX), t)
        v = naj[s] - kara + _ewidencja(G[t] - G[s], b[t] - b[s])[0]
        i = int(np.argmax(v)); naj[t], skad[t] = v[i], s[i]
    gr, t = [], n
    while t:
        gr.append((skad[t], t)); t = skad[t]
    out = []
    for a, z in gr[::-1]:
        V = np.linalg.inv(G[z] - G[a] + np.eye(K))
        m = V @ (b[z] - b[a])
        out.append((int(a), int(z), m, V + np.outer(m, m)))
    return out


def os_z_reszt(F, R):
    """Główny kierunek [d, 3] powtarzalnej w czasie struktury reszt i jego siła (λ_max symetryzowanej kowariancji opóźnionej)."""
    A = F @ np.linalg.inv(F.T @ F / len(F) + 0.05 * np.eye(F.shape[1]))
    g = (A[:, :, None] * R[:, None]).reshape(len(F), -1)
    S = sum(g[:-l].T @ g[l:] / (len(g) - l) for l in range(2, OPOZN + 1)) / (OPOZN - 1)
    w, V = np.linalg.eigh((S + S.T) / 2)
    return V[:, -1].reshape(F.shape[1], 3) * np.sqrt(max(w[-1], 1e-6)), float(w[-1])


def srednie(seg, n, K):
    C = np.zeros((n, K))
    for a, z, m, _ in seg:
        C[a:z] = m
    return C


def ucz(F, R, K, W=None, h=1 / 40, it=8, grzbiet=3.0):
    """K osi; W: osie już posiadane (zachowywane jako start, brakujące dokładane z reszt). → W [K, d, 3], h, odcinki."""
    n, d = F.shape
    W = np.zeros((0, d, 3)) if W is None else W.copy()
    if not K:
        return np.zeros((0, d, 3)), h, [(0, n, np.zeros(0), np.zeros((0, 0)))]
    while True:
        if len(W) < K:
            E = R - np.einsum("nk,nf,kfo->no", srednie(odcinki(wplyw(F, W), R, h), n, len(W)), F, W) if len(W) else R
            W = np.concatenate([W, os_z_reszt(F, E)[0][None]])
        for _ in range(it if len(W) == K else 3):
            seg, k = odcinki(wplyw(F, W), R, h), len(W)
            P, Q = grzbiet * np.eye(k * d), np.zeros((k * d, 3))
            for a, z, m, M in seg:
                f = F[a:z]
                P += np.kron(M, f.T @ f); Q += np.concatenate([v * (f.T @ R[a:z]) for v in m])
            W = np.linalg.solve(P, Q).reshape(k, d, 3)
            h = float(np.clip(len(seg) / (n + LMAX), 1 / 200, 1 / 10))
        if len(W) == K:
            return W, h, seg


class Zaklad:
    """Czy kandydat przewiduje PRZYSZŁE pchnięcia lepiej niż obecny model? D_t = zysk przycięty do ±1; stawka λ_t zależy tylko od przeszłości (0, gdy kandydat ostatnio przegrywał).
    H0: E[D_t | przeszłość] ≤ 0 ⇒ kapitał jest nadmartyngałem, P(kiedykolwiek kapitał ≥ 1/α) ≤ α bez założeń o rozkładzie i niezależności szumu."""

    def __init__(s, pol=100.0):
        s.l, s.m, s.v, s.a = 0.0, 0.01, 0.03, 1 - 0.5 ** (1 / pol)  # log kapitału, ostatni średni zysk, jego wariancja

    def krok(s, D):
        D = float(np.clip(D, -1, 1))
        s.l += np.log1p(float(np.clip(s.m / (s.v + s.m ** 2), 0, 0.5)) * D)
        s.m += s.a * (D - s.m); s.v += s.a * (D * D - s.v)
        return s.l


def podstaw(r, skala):
    """Reszta wybielona i przycięta: kontaktowe przeskoki nie mogą same stworzyć osi."""
    return np.clip(r / skala, -4, 4)
