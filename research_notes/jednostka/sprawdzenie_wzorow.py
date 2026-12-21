"""Sprawdzenie wyprowadzeń z JEDNOSTKA.md na liczbach losowych (bez robota, bez sieci, bez danych projektu).
 1 sondy po jednym kanale: jednostki z samą własną niepewnością (przekątna) = pełny filtr Kalmana, dokładnie
 2 ruchy skorelowane: reguła Hebba uczy się korelacji, nie wpływu; jednostki ze wspólną sumą uczą się wpływu; dwa kanały zawsze razem: tylko suma wpływów
 3 skracanie błędu: ||I - J K|| < 1 => błąd maleje geometrycznie; sam obrót o kąt t przy pełnym kroku daje współczynnik 2 sin(t/2)
 4 opóźnienie: ślady o kilku stałych czasu odzyskują wpływ działający po 3 krokach, jednostka bez śladu nie
 5 stały błąd (kotwica): reszta liniowa w ruchu nie usuwa stałego przesunięcia; różnica przewidywań usuwa je dokładnie
 6 samoocena: ponowne otwarcie niepewności po zaskoczeniu skraca powrót po zmianie świata"""
import numpy as np

r = np.random.default_rng(0); n = 6


def jedn(X, Y, q=0.0, R=0.01, p0=100.0, pelna=False, otw=0.0):
    """Jednostki liniowe: w, p na kanał; wspólne tylko dwie sumy: przewidywanie i niepewność. Zwraca wagi i przebieg błędu wag."""
    w, P, H, v = np.zeros(X.shape[1]), np.eye(X.shape[1]) * p0, [], 1.0
    for x, y in zip(X, Y):
        P = P + q * np.eye(len(w)); S = x @ P @ x + R; e = y - w @ x; v = 0.8 * v + 0.2 * e * e / S
        if otw and v > 4:
            P = P + otw * np.eye(len(w)); S = x @ P @ x + R; v = 1.0
        K = P @ x / S; w = w + K * e; P = P - np.outer(K, x @ P); P = P if pelna else np.diag(np.diag(P)); H.append(w.copy())
    return w, np.array(H)


J = r.normal(size=n); X = np.eye(n) * 0.15; a, b = jedn(X, X @ J)[0], jedn(X, X @ J, pelna=True)[0]; assert np.allclose(a, b, atol=1e-10); print("1 przekątna = pełny filtr przy sondach: OK, błąd wpływu po 6 ruchach", np.abs(a - J).max().round(4))

L = np.eye(n) + 0.8 * np.ones((n, n)); X = r.normal(size=(400, n)) @ L; Y = X @ J + 0.1 * r.normal(size=400); heb = (X * Y[:, None]).mean(0) / (X ** 2).mean(0); w, _ = jedn(X, Y); wp, _ = jedn(X, Y, pelna=True)
bl = lambda v: np.linalg.norm(v - J) / np.linalg.norm(J); print(f"2 błąd względny: Hebb {bl(heb):.2f}, jednostki {bl(w):.3f}, pełny filtr {bl(wp):.3f}"); assert bl(heb) > 0.5 and bl(w) < 0.15 and bl(wp) < 0.05
X2 = X.copy(); X2[:, 1] = X2[:, 0]; w2, _ = jedn(X2, X2 @ J); print("  kanały 0 i 1 zawsze razem: suma wpływów", round(w2[0] + w2[1], 3), "prawda", round(J[0] + J[1], 3), "| osobno", w2[:2].round(2), "prawda", J[:2].round(2)); assert abs(w2[0] + w2[1] - J[0] - J[1]) < 0.02

for t in (15, 35, 59, 61):
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t)); M = np.eye(2) - np.array([[c, -s], [s, c]]); assert np.isclose(np.linalg.norm(M, 2), 2 * np.sin(np.radians(t) / 2))
    print(f"3 obrót {t} st.: współczynnik na krok {np.linalg.norm(M, 2):.2f} -> po 6 krokach {np.linalg.norm(M, 2) ** 6:.3f} błędu początkowego")

T = 600; A = r.normal(size=(T, n)); y = np.zeros(T); y[3:] = A[:-3] @ J; y += 0.05 * r.normal(size=T); sl = []
for lag in range(6):
    s = np.zeros_like(A); s[lag:] = A[:T - lag]; sl.append(s)
w, _ = jedn(np.hstack(sl), y); w0, _ = jedn(A, y); print("4 opóźnienie 3 kroki: błąd z linią śladów", bl(w.reshape(6, n)[3]).round(3), "| wpływ przypisany złym opóźnieniom", np.abs(np.delete(w.reshape(6, n), 3, 0)).max().round(3), "| bez śladów błąd", bl(w0).round(2)); assert bl(w.reshape(6, n)[3]) < 0.1 and bl(w0) > 0.7

b0 = 28.0; X = r.normal(size=(300, n)) * 0.1; f = lambda x: x @ J * 100 + b0; Y = X @ J * 100; w, _ = jedn(X, Y - f(X), R=4.0, p0=1e4); e1 = np.abs(Y - f(X) - X @ w).mean(); e2 = np.abs(Y - (f(X) - f(0 * X))).mean(); print(f"5 stały błąd 28: po korekcie liniowej zostaje {e1:.1f}, po zakotwiczeniu {e2:.1f}"); assert e1 > 20 and e2 < 1e-9

m = 20; po = []
for k in range(m):
    J1, J2 = r.normal(size=n), r.normal(size=n); X = r.normal(size=(160, n)); Y = np.r_[X[:80] @ J1, X[80:] @ J2] + 0.1 * r.normal(size=160); g = []
    for kw in (dict(), dict(q=0.001), dict(otw=10.0)):
        H = jedn(X, Y, **kw)[1]; e = np.linalg.norm(H[80:] - J2, axis=1) / np.linalg.norm(J2); u = np.flatnonzero(e < 0.2); g.append(u[0] + 1 if len(u) else 81)
    po.append(g)
print("6 ruchy do odzyskania wpływu po zmianie (mediana): bez zapominania", np.median(po, 0)[0], "| stałe zapominanie", np.median(po, 0)[1], "| otwarcie po zaskoczeniu", np.median(po, 0)[2]); assert np.median(po, 0)[2] < np.median(po, 0)[0]
print("WSZYSTKIE WYPROWADZENIA ZGODNE")
