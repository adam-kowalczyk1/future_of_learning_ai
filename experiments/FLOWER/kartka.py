"""FLOWER: kartka, kredka i ręka o nieznanym działaniu. Jedna próba = program ruchu a [K, 3] w [-1, 1]: dwa polecenia silników i siła palców w K węzłach.
Nieznane uczniowi: długości członów, przesunięcia, sprzężenie i nasycenie silników, próg chwytu, okno siły, w którym kredka zostawia ślad.
Uczeń widzi (w każdej chwili): rękę, kredkę, listek, ślad. Cel: gotowy rysunek (obrazek 12×12), bez ruchu, który go zrobił.
Tryby:  H = S, ale kredka jest mała i trudno ją trafić;  W  kredka już w ręce i zawsze pisze;   N  kredka w ręce, ale pisze tylko przy dobrej sile;   S  kredka leży na stole: trzeba ją najpierw chwycić;   L = S + listek, który przy dotknięciu skacze losowo."""
import numpy as np

K, T = 6, 30
OS = np.linspace(-1.1, 1.1, 12).astype(np.float32)
R_CH = 0.12
W_ = np.stack([np.clip(1 - np.abs(np.linspace(0, K - 1, T) - k), 0, 1) for k in range(K)], 1)  # węzły → T chwil


class Kartka:
    def __init__(s, seed, tryb="S", zmiana=0.0):
        r = np.random.default_rng([seed, 7]); s.tryb = tryb; s.r_ch = 0.04 if tryb == "H" else R_CH; f = r.uniform(-0.5, 0.5)
        s.M = np.array([[np.cos(f), -np.sin(f)], [np.sin(f), np.cos(f)]]) * r.uniform(0.8, 1.2, 2) + r.uniform(-0.2, 0.2, (2, 2)); s.l = r.uniform(0.7, 0.9, 2); s.q0 = np.array([np.pi / 2 - 1.1, 2.2]) + r.uniform(-0.2, 0.2, 2); s.prog = r.uniform(0.1, 0.3); s.okno = s.prog + r.uniform(0.3, 0.4)
        s.baza = np.array([0.0, -0.75]); q = r.uniform(-0.85, 0.85, (4000, 2)); p = s.reka(q); ok = (np.abs(p) < 0.95).all(1); p = p[ok]; g = np.array([(np.linalg.norm(p - x, axis=1) < R_CH).mean() for x in p[:60]]); s.kredka = p[:60][np.argsort(g)[10]]  # w zasięgu, ale w miejscu rzadko odwiedzanym
        d = np.linalg.norm(p[:60] - s.kredka, axis=1); s.listek = p[:60][np.argsort(np.abs(d - 0.9))[0]]
        if zmiana:  # nowa dynamika: inne silniki i inny próg
            q = np.random.default_rng([seed, 8]); s.M = s.M @ (np.eye(2) + zmiana * q.choice([-1, 1], (2, 2)) * q.uniform(0.5, 1, (2, 2))); s.l = s.l * (1 + zmiana * 0.3 * q.choice([-1, 1], 2)); s.prog += zmiana * 0.3 * q.choice([-1, 1]); s.okno += zmiana * 0.3 * q.choice([-1, 1])

    def reka(s, m):
        q = s.q0 + 1.15 * np.tanh(1.2 * (m @ s.M.T)); a = q[..., 0]; b = a + q[..., 1]
        return s.baza + np.stack([s.l[0] * np.cos(a) + s.l[1] * np.cos(b), s.l[0] * np.sin(a) + s.l[1] * np.sin(b)], -1)

    def wykonaj(s, A, r=None, szum=0.0):
        """A [n, K, 3] → p ręka [n,T,2], c kredka [n,T+1,2], u listek [n,T+1,2], i ślad [n,T] (0/1), U polecenia [n,T,3]"""
        A = np.asarray(A, float).reshape(-1, K, 3); n = len(A); U = np.einsum("tk,nkj->ntj", W_, A); p = s.reka(U[..., :2])
        if szum:
            p = p + r.normal(0, szum, p.shape)
        f = U[..., 2]; c, u = np.tile(s.kredka, (n, 1)), np.tile(s.listek, (n, 1)); C, L, I = [p[:, 0] if s.tryb in "WN" else c], [u], np.zeros((n, T)); pop = p[:, 0]; ma, zam = np.zeros(n, bool), np.ones(n, bool)
        for t in range(T):
            if s.tryb in "WN":
                c = p[:, t]; trz = np.ones(n, bool)
            else:
                blisko = np.linalg.norm(p[:, t] - c, axis=1) < s.r_ch; trz = (f[:, t] > s.prog) & (ma | (blisko & ~zam))  # chwyt tylko wtedy, gdy palce zamykają się przy kredce
                c = np.where(trz[:, None], p[:, t], np.where(blisko[:, None], c + 0.5 * (p[:, t] - pop), c))  # luźne palce tylko trącają
            zam = f[:, t] > s.prog; ma = trz; I[:, t] = trz if s.tryb == "W" else trz & (f[:, t] > s.prog) & (f[:, t] < s.okno)
            if s.tryb == "L":
                d = np.linalg.norm(p[:, t] - u, axis=1) < 0.35; u = np.where(d[:, None], np.clip(s.listek + r.normal(0, 0.5, (n, 2)), -1.5, 1.5), u)
            pop = p[:, t]; C.append(c); L.append(u)
        return dict(p=p, c=np.stack(C, 1), u=np.stack(L, 1), i=I, U=U)


def obraz(p, i, s2=0.18**2):
    """Rozmyty obrazek 12×12 ze śladów. p [..., T, 2], i [..., T] → [..., 144]"""
    x = np.exp(-((p[..., None] - OS) ** 2) / (2 * s2)); return (np.swapaxes(x[..., 0, :] * i[..., None], -1, -2) @ x[..., 1, :]).reshape(*p.shape[:-2], -1)


def blad(Y, g):
    """Bray–Curtis: 0 = taki sam rysunek, 1 = pusta kartka albo brak wspólnych miejsc."""
    return np.abs(Y - g).sum(-1) / (Y.sum(-1) + g.sum(-1) + 1e-9)


def cel(w, r, zap=4000):
    """Rysunek wykonalny dla tego ciała: program, który chwyta kredkę i rysuje co najmniej 60% czasu. Program jest ukryty przed uczniem."""
    for _ in range(50):
        A = r.uniform(-1, 1, (zap, K, 3)); f = r.uniform(w.prog + 0.05, w.okno - 0.05, (zap, K)); A[..., 2] = f
        if w.tryb in "SLH":  # pierwszy węzeł nad kredką: znajdź polecenie silników siatką
            m = r.uniform(-1, 1, (20000, 2)); d = np.linalg.norm(w.reka(m) - w.kredka, axis=1); b = m[d < 0.6 * w.r_ch]
            assert len(b), "kredka poza zasięgiem"
            A[:, 0, :2] = A[:, 1, :2] = b[r.integers(len(b), size=zap)]; A[:, 0, 2] = r.uniform(-1, w.prog - 0.1, zap)
        z = w.wykonaj(A, r); dl = np.linalg.norm(np.diff(z["p"], axis=1), axis=-1).sum(1); ok = (z["i"].mean(1) > 0.6) & (dl > 2.0) & (np.abs(z["p"]) < 1.1).all((1, 2))
        if ok.any():
            j = np.flatnonzero(ok)[0]; return obraz(z["p"][j], z["i"][j]), A[j]
    raise RuntimeError("brak celu")


if __name__ == "__main__":
    for tr in "WNSL":
        E, dost = [], []
        for seed in range(10):
            try:
                w = Kartka(seed, tr); r = np.random.default_rng([seed, 1]); g, a = cel(w, r); z = w.wykonaj(r.uniform(-1, 1, (4000, K, 3)), r); e = blad(obraz(z["p"], z["i"]), g); E.append(e); dost.append(((z["i"].sum(1) > 0).mean(), (np.linalg.norm(z["c"][:, -1] - z["c"][:, 0], axis=1) > 0.05).mean(), blad(obraz(*[w.wykonaj(a[None], r)[k] for k in "pi"]), g)[0]))
            except (AssertionError, RuntimeError) as x:
                print(tr, seed, x)
        E = np.array(E); d = np.array(dost); print(tr, len(E), "najlepszy z 400 losowych", np.round(np.median(E[:, :400].min(1)), 3), "min z 4000", np.round(np.quantile(E.min(1), [0, 0.5, 1]), 3), "pusta kartka", np.round((E > 0.999).mean(), 3), "jakikolwiek ślad", d[:, 0].mean().round(4), "kredka ruszona", d[:, 1].mean().round(4), "błąd programu celu", d[:, 2].max())
    for sz in (0.02, 0.05, 0.1, 0.2):  # ile znaczy błąd rysunku: ta sama kreska przesunięta punktami o sz
        e = []
        for seed in range(10):
            w = Kartka(seed, "W"); r = np.random.default_rng([seed, 1]); g, a = cel(w, r); z = w.wykonaj(a + r.normal(0, sz, (50, K, 3)), r); e.append((blad(obraz(z["p"], z["i"]), g).mean(), np.linalg.norm(z["p"] - w.wykonaj(a, r)["p"], axis=-1).mean()))
        print("zmiana poleceń o", sz, "→ błąd rysunku i średnie przesunięcie kreski", np.mean(e, 0).round(3))
