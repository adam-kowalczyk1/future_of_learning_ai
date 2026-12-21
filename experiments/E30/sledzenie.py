"""E30: metody śledzenia punktu (UCZEŃ: tylko kolejne obrazy szare i piksel startowy; bez masek, głębi, geometrii, modelu ciała, gotowych sieci).
Interfejs: t = Metoda(g0, u0); u = t.krok(g) dla każdej kolejnej klatki; t.pewnosc w [0, 1] (własna ocena: czy wiem, gdzie jest punkt).
  python sledzenie.py KATALOG_NAGRAŃ WZÓR METODA[,METODA...] [KLATKI/s 30|90]   → błędy na nagraniach (prawda tylko tu)"""
import sys
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(1)
LK = dict(winSize=(21, 21), maxLevel=4, criteria=(3, 30, 0.01))


def lk(a, b, p, zg=None, **kw):
    q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p.reshape(-1, 1, 2).astype(np.float32), None if zg is None else zg.reshape(-1, 1, 2).astype(np.float32).copy(), flags=0 if zg is None else cv2.OPTFLOW_USE_INITIAL_FLOW, **{**LK, **kw}); return q.reshape(-1, 2), st.ravel() > 0


class Dis:
    """Dotychczasowe śledzenie (E28–E29): gęsty przepływ DIS próbkowany w punkcie."""

    def __init__(s, g0, u0):
        s.g, s.u, s.d, s.pewnosc = g0, np.asarray(u0, float), cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM), 1.0

    def krok(s, g):
        F = s.d.calc(s.g, g, None); x, y = np.clip(s.u, 0, [g.shape[1] - 1, g.shape[0] - 1]).astype(np.float32)
        s.u = s.u + [float(cv2.remap(F[..., i], np.array([[x]]), np.array([[y]]), cv2.INTER_LINEAR)[0, 0]) for i in (0, 1)]; s.g = g; return s.u


class Lk:
    """Piramidowy Lucas–Kanade w samym punkcie, klatka po klatce."""

    def __init__(s, g0, u0, win=21): s.g, s.u, s.pewnosc, s.win = g0, np.asarray(u0, float), 1.0, win

    def krok(s, g):
        q, ok = lk(s.g, g, s.u[None], winSize=(s.win, s.win)); s.u = q[0].astype(float) if ok[0] else s.u; s.g = g; return s.u


class Gromada:
    """Punkt niesiony przez sąsiadów: narożniki z otoczenia punktu śledzone LK z kontrolą w przód i z powrotem; ruch punktu = przekształcenie (podobieństwo
    albo afiniczne) zgodne z większością sąsiadów, liczone od klatki kluczowej (nie sumuje błędów). Tło odpada: nie rusza się, gdy sąsiedzi się ruszają.
    Gdy sąsiadów ubywa, dobiera nowych wokół bieżącego oszacowania. Pewność = udział sąsiadów zgodnych z ruchem."""

    def __init__(s, g0, u0, R=40, n=60, prog=2.0, afin=False, minz=6):
        s.g, s.u, s.R, s.n, s.prog, s.afin, s.minz, s.pewnosc = g0, np.asarray(u0, float), R, n, prog, afin, minz, 1.0; s._nowe(g0)

    def _nowe(s, g):
        m = np.zeros(g.shape, np.uint8); cv2.circle(m, (int(round(s.u[0])), int(round(s.u[1]))), s.R, 255, -1); q = cv2.goodFeaturesToTrack(g, s.n, 0.005, 4, mask=m)
        q = np.zeros((0, 2)) if q is None else q.reshape(-1, 2).astype(float); s.k0 = np.vstack([s.u[None], q]); s.p = s.k0.copy(); s.uk = s.u.copy()

    def krok(s, g):
        q, ok = lk(s.g, g, s.p); w, ok2 = lk(g, s.g, q); fb = ok & ok2 & (np.linalg.norm(w - s.p, axis=1) < 1.0); d = np.linalg.norm(q - s.p, axis=1)
        z = fb.copy(); blisko = fb & (np.linalg.norm(s.p - s.u, axis=1) < 20)
        if blisko.sum() >= 3 and np.median(d[blisko]) > 1.5:  # sąsiedzi się ruszają: stojące punkty to tło
            z &= d > 0.35 * np.median(d[blisko])
        A, zg = None, None
        if z.sum() >= 3:
            est = cv2.estimateAffine2D if s.afin and z.sum() >= 8 else cv2.estimateAffinePartial2D
            A, zg = est(s.k0[z].astype(np.float32), q[z].astype(np.float32), method=cv2.RANSAC, ransacReprojThreshold=s.prog, maxIters=300, confidence=0.99)
        if A is not None and zg.sum() >= 3:
            u = A[:, :2] @ s.uk + A[:, 2]; s.pewnosc = float(zg.sum() / max(z.sum(), 1)); i = np.flatnonzero(z)[zg.ravel() > 0]
        else:
            u = q[0].astype(float) if ok[0] else s.u.copy(); s.pewnosc = 0.0; i = np.flatnonzero(z)
        s.u = np.asarray(u, float); s.g = g; s.k0, s.p = s.k0[i], q[i].astype(float)
        if len(i) < s.minz:
            s._nowe(g)
        return s.u


class Lokalna:
    """Punkt niesiony przez sąsiadów z tej samej części ciała: gęste narożniki (LK w przód i wstecz), ważone odległością od punktu i zgodnością z jego ruchem
    (iteracyjnie ważone najmniejsze kwadraty). Model ruchu afiniczny (dopuszcza obrót w głąb), ściągany do zwykłego obrotu ze skalą, gdy sąsiadów mało.
    Liczone od klatki kluczowej, więc błędy modelu się nie sumują."""

    def __init__(s, g0, u0, R=45, sig=14.0, win=15, prog=1.5, ridge=0.3, nk=12):
        s.g, s.u, s.R, s.sig, s.win, s.prog, s.ridge, s.nk, s.pewnosc = g0, np.asarray(u0, float), R, sig, win, prog, ridge, nk, 1.0; s._nowe(g0)

    def _nowe(s, g):
        m = np.zeros(g.shape, np.uint8); cv2.circle(m, (int(round(s.u[0])), int(round(s.u[1]))), s.R, 255, -1); q = cv2.goodFeaturesToTrack(g, 150, 0.002, 3, mask=m)
        q = np.zeros((0, 2)) if q is None else q.reshape(-1, 2).astype(float); s.k0 = np.vstack([s.u[None], q]); s.p, s.uk, s.w, s.n = s.k0.copy(), s.u.copy(), np.ones(len(s.k0)), 0

    def _dopasuj(s, X, Y, w):
        """Y ≈ A X + t; A = podobieństwo + odchyłka afiniczna z karą (ridge)."""
        w = w / (w.sum() + 1e-9); mx, my = w @ X, w @ Y; X, Y = X - mx, Y - my; vx = (w * (X ** 2).sum(1)).sum() + 1e-6; a = (w * (X * Y).sum(1)).sum() / vx; b = (w * (X[:, 0] * Y[:, 1] - X[:, 1] * Y[:, 0])).sum() / vx
        P = np.array([[a, -b], [b, a]]); r = Y - X @ P.T; D = np.linalg.solve((X * w[:, None]).T @ X + s.ridge * vx / 2 * np.eye(2) + 1e-6 * np.eye(2), (X * w[:, None]).T @ r).T; A = P + D; return A, my - A @ mx

    def krok(s, g):
        q, ok = lk(s.g, g, s.p, winSize=(s.win, s.win)); z, ok2 = lk(g, s.g, q, winSize=(s.win, s.win)); fb = ok & ok2 & (np.linalg.norm(z - s.p, axis=1) < 0.7); s.g = g; i = np.flatnonzero(fb)
        if len(i) < 4:
            s.u = q[0].astype(float) if ok[0] else s.u; s.pewnosc = 0.0; s._nowe(g); return s.u
        X, Y = s.k0[i], q[i].astype(float); w0 = np.exp(-((X - s.uk) ** 2).sum(1) / (2 * s.sig ** 2)) * s.w[i]; w = w0 * np.exp(-np.linalg.norm((Y - s.p[i]) - (q[0] - s.p[0] if fb[0] else np.median(Y[:9] - s.p[i][:9], 0)), axis=1) / 4)
        for _ in range(6):
            A, t = s._dopasuj(X, Y, w); r = np.linalg.norm(X @ A.T + t - Y, axis=1); w = w0 / (1 + (r / s.prog) ** 2) ** 2
        s.u = A @ s.uk + t; zg = r < 2 * s.prog; s.pewnosc = float(w0[zg].sum() / (w0.sum() + 1e-9)); s.w = np.where(zg, s.w[i], 0.3 * s.w[i]); s.k0, s.p, s.n = X, Y, s.n + 1
        if (zg & (w0 > 0.1)).sum() < 5 or s.n >= s.nk:
            s._nowe(g)
        return s.u


METODY = dict(dis=Dis, lk=Lk, lk31=lambda g, u: Lk(g, u, 31), gr40=Gromada, gr25=lambda g, u: Gromada(g, u, R=25), gr60=lambda g, u: Gromada(g, u, R=60, n=90), gr40a=lambda g, u: Gromada(g, u, afin=True), gr40p4=lambda g, u: Gromada(g, u, prog=4.0))


def odnajdz(g0, u0, g, u, r=16, okno=24, katy=range(-90, 91, 10), skale=(0.8, 0.9, 1.0, 1.12, 1.25)):
    """Ponowne odnalezienie punktu: wycinek zapamiętanego widoku (g0, u0), obracany i skalowany, szukany (NCC) w oknie wokół bieżącego oszacowania u.
    Zwraca położenie, najlepszą zgodność i przewagę nad najlepszym dopasowaniem dalej niż 6 px (niejednoznaczność)."""
    n = 2 * r + 1; m = okno + r; P = cv2.getRectSubPix(g, (2 * m + 1, 2 * m + 1), (float(u[0]), float(u[1]))); naj = (-1.0, u, 0.0); Mx = np.full((2 * okno + 1, 2 * okno + 1), -1.0, np.float32)
    for k in katy:
        for sk in skale:
            A = cv2.getRotationMatrix2D((float(u0[0]), float(u0[1])), k, sk); A[:, 2] += r - np.asarray(u0, float); T = cv2.warpAffine(g0, A, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            if T.std() > 4:
                Mx = np.maximum(Mx, cv2.matchTemplate(P, T, cv2.TM_CCOEFF_NORMED))
    y, x = np.unravel_index(Mx.argmax(), Mx.shape); v = float(Mx[y, x]); yy, xx = np.mgrid[:Mx.shape[0], :Mx.shape[1]]; dal = Mx[(yy - y) ** 2 + (xx - x) ** 2 > 36]
    return np.asarray(u, float) + [x - okno, y - okno], v, v - float(dal.max())


def sztywno(G, u0, baza=None, R=70, sig=22.0, lam=0.02, prog=2.0):
    """Punkt jako stała kombinacja sąsiadów (ciało sztywne w rzucie zbliżonym do równoległego): współczynniki dopasowane do własnego toru punktu w całym ruchu,
    z odrzucaniem klatek i sąsiadów niezgodnych. Sąsiedzi: narożniki, które przeżyły cały ruch w przód i wstecz (< 1 px). Bez geometrii i bez podziału na człony z góry."""
    m = np.zeros(G[0].shape, np.uint8); cv2.circle(m, (int(round(u0[0])), int(round(u0[1]))), R, 255, -1); q = cv2.goodFeaturesToTrack(G[0], 250, 0.003, 4, mask=m)
    P = [np.asarray(u0, float)]; t = (baza or DisOkno)(G[0], u0)
    for g in G[1:]:
        P.append(np.array(t.krok(g), float))
    P = np.array(P)
    if q is None or len(q) < 6:
        return P[-1], 0
    X = [q.reshape(-1, 2).astype(float)]; ok = np.ones(len(q), bool)
    for a, b in zip(G[:-1], G[1:]):
        y, o = lk(a, b, X[-1], winSize=(15, 15)); X.append(y.astype(float)); ok &= o
    z = X[-1]
    for a, b in zip(G[::-1][:-1], G[::-1][1:]):
        z, o = lk(a, b, z, winSize=(15, 15)); ok &= o
    X = np.array(X); ok &= np.linalg.norm(z - X[0], axis=1) < 1.0; X = X[:, ok]
    if X.shape[1] < 6:
        return P[-1], 0
    d = np.linalg.norm(X[0] - u0, axis=1); wt, ws = np.ones(len(G)), np.exp(-d ** 2 / (2 * sig ** 2)) + 1e-3
    for _ in range(8):  # przemiennie: współczynniki c (suma 1) i wagi klatek; sąsiad spoza tej samej bryły psuje dopasowanie, więc traci wagę
        Y = (X - P[:, None]) * np.sqrt(wt)[:, None, None]; A = Y.transpose(0, 2, 1).reshape(-1, X.shape[1]); M = A.T @ A / (wt.sum() * 2) + lam * np.diag((d ** 2 / 100 + 1) / ws); c = np.linalg.solve(M, np.ones(len(d))); c /= c.sum()
        r = np.linalg.norm((X * c[None, :, None]).sum(1) - P, axis=1); wt = 1 / (1 + (r / prog) ** 2) ** 2; wt[0] = 3.0
        rel = np.median(np.linalg.norm((X - P[:, None]) - (X[0] - P[0])[None], axis=2)[wt > 0.3], axis=0); ws = np.exp(-d ** 2 / (2 * sig ** 2)) * np.exp(-rel / (0.5 * d + 5)) + 1e-3
    return (X[-1] * c[:, None]).sum(0), int(X.shape[1])


# ---------- ŚLEDZENIE CAŁEGO RUCHU Z SAMOKONTROLĄ (serwo potrzebuje położenia dopiero na końcu ruchu) ----------
class DisOkno:
    """DIS tylko w oknie wokół punktu (szybciej); okno w nowej klatce przesunięte o ostatnią prędkość punktu."""

    def __init__(s, g0, u0, pol=112, pred=True):
        s.g, s.u, s.v, s.pol, s.pred, s.pewnosc = g0, np.asarray(u0, float), np.zeros(2), pol, pred, 1.0; s.d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)

    def krok(s, g):
        r, H, W = 2 * s.pol, *g.shape; o = np.clip(np.round(s.u - s.pol).astype(int), 0, [W - r, H - r]); o2 = np.clip(o + (np.round(s.v).astype(int) if s.pred else 0), 0, [W - r, H - r])
        F = s.d.calc(s.g[o[1]:o[1] + r, o[0]:o[0] + r].copy(), g[o2[1]:o2[1] + r, o2[0]:o2[0] + r].copy(), None); x, y = np.clip(s.u - o, 0, r - 1).astype(np.float32)
        d = np.array([float(cv2.remap(F[..., i], np.array([[x]]), np.array([[y]]), cv2.INTER_LINEAR)[0, 0]) for i in (0, 1)]) + (o2 - o); s.u, s.v, s.g = s.u + d, d, g; return s.u


KOMISJA = dict(okno=lambda g, u: DisOkno(g, u), okno64=lambda g, u: DisOkno(g, u, pol=64), lok=lambda g, u: Lokalna(g, u), lok9=lambda g, u: Lokalna(g, u, sig=9.0), lk21=lambda g, u: Lk(g, u, 21), gr25=lambda g, u: Gromada(g, u, R=25))


def tor(met, G, u):
    t = met(G[0], u)
    for g in G[1:]:
        u = np.array(t.krok(g), float)
    return u


def ruch(G, u, kto=tuple(KOMISJA)):
    """Jeden ruch (lista klatek), start u. Każdy członek komisji śledzi w przód, potem od swojego wyniku wstecz; błąd powrotu = jego własna ocena wiarygodności.
    Zwraca wyniki i błędy powrotu wszystkich członków (bez użycia prawdy)."""
    n = len(G) - 1
    while n > 1 and np.abs(G[n].astype(np.int16) - G[n - 1]).max() < 25:  # klatki po zatrzymaniu nic nie wnoszą
        n -= 1
    G = G[:n + 1] + ([G[-1]] if n + 1 < len(G) else []); U = np.array([tor(KOMISJA[k], G, u) for k in kto]); return U, np.array([np.linalg.norm(tor(KOMISJA[k], G[::-1], x) - u) for k, x in zip(kto, U)])


def ocen(f, met, fps):
    Z = np.load(f); I, uv, vis = np.load(f.with_suffix(".npy"), mmap_mode="r") if f.with_suffix(".npy").exists() else Z["I"], Z["uv"], Z["vis"]; k = 90 // fps; idx = np.arange(0, len(I), k); t = met(np.array(I[0]), uv[0]); U, Q = [uv[0]], [1.0]
    for i in idx[1:]:
        U.append(np.array(t.krok(np.array(I[i])), float)); Q.append(t.pewnosc)
    U = np.array(U); return np.linalg.norm(U - uv[idx], axis=1), vis[idx], np.array(Q), uv[idx], U


if __name__ == "__main__":
    pliki = sorted(Path(sys.argv[1]).glob(sys.argv[2])); fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30; n = 108 * fps // 90
    for nm in sys.argv[3].split(","):
        W = []
        for f in pliki:
            e, v, q, tr, _ = ocen(f, METODY[nm], fps)
            for m in range((len(e) - 1) // n):
                W.append((m + 1, e[(m + 1) * n], v[(m + 1) * n], v[:(m + 1) * n + 1].mean(), q[(m + 1) * n]))
        W = np.array(W); o = W[:, 1]; w = W[:, 2] > 0
        print(f"{nm:12s} fps {fps} końce ruchów n={len(W)} | mediana {np.median(o):5.1f} p75 {np.percentile(o, 75):5.1f} p90 {np.percentile(o, 90):5.1f} ≤5px {np.mean(o <= 5):.2f} | widoczne (n={int(w.sum())}) mediana {np.median(o[w]):5.1f} ≤5px {np.mean(o[w] <= 5):.2f} | po ruchu 1: {np.median(o[W[:, 0] == 1]):.1f}, 3: {np.median(o[W[:, 0] == 3]):.1f}, 5: {np.median(o[W[:, 0] == 5]):.1f}", flush=True)
