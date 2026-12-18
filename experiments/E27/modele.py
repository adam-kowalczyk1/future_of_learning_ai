"""E27: modele ciała (enkodery → obserwacja). Każdy: fit(E, Y), pred(E) → (średnia, niepewność). Wiedza dostarczona w każdym opisana w WIEDZA.
Wspólne: dane są standaryzowane; nikt nie dostaje długości członów, osi, kolejności kanałów ani prawdziwej kinematyki (poza B0, który jest poza konkursem)."""
import itertools

import numpy as np
import torch

torch.set_num_threads(1)
WIEDZA = {
    "M0": "k najbliższych sąsiadów (k = 5, ważone odległością). Brak założeń o ciele.",
    "M1": "MLP 6→64→64→d, 5 kopii (zespół). Brak założeń o ciele.",
    "M2": "lokalny model liniowy (lokalny Jacobian) z 30 najbliższych doświadczeń. Założenie: zależność gładka lokalnie.",
    "M3": "suma skutków pojedynczych kanałów i ich par (małe sieci), 3 kopie. Założenie: brak interakcji rzędu > 2.",
    "M4": "łańcuch obrotowych przegubów (iloczyn eksponent), 6 przegubów, oś i punkt każdego oraz punkt obserwowany uczone; KOLEJNOŚĆ podana z prawdy. To identyfikacja parametrów znanej struktury, nie odkrywanie anatomii.",
    "M5": "jak M4, ale kolejność przegubów NIEZNANA: kanał bez wpływu na koniec, przegląd 120 kolejności reszty, 8 najlepszych i zamiany sąsiadów oceniane na odłożonych 20% danych. Klasa (łańcuch obrotowy) nadal podana przez człowieka.",
}


def _std(E):
    m, s = E.mean(0), E.std(0) + 1e-6; return m, s


class M0:
    def fit(s, E, Y):
        s.m, s.s = _std(E); s.E, s.Y = (E - s.m) / s.s, Y; return s

    def pred(s, E, k=5):
        D = np.linalg.norm(((E - s.m) / s.s)[:, None] - s.E[None], axis=-1); i = np.argsort(D, 1)[:, :k]; w = 1 / (np.take_along_axis(D, i, 1) + 1e-3); w /= w.sum(1, keepdims=True)
        return (s.Y[i] * w[..., None]).sum(1), np.take_along_axis(D, i, 1)[:, 0] * np.ones(1)


class M2(M0):
    def pred(s, E, k=30, lam=1e-3):
        Z = (E - s.m) / s.s; D = np.linalg.norm(Z[:, None] - s.E[None], axis=-1); I = np.argsort(D, 1)[:, :k]; out, u = [], []
        for z, i in zip(Z, I):
            A = np.c_[np.ones(len(i)), s.E[i] - z]; W = np.diag(np.exp(-(D[len(out), i] / (D[len(out), i].max() + 1e-6)) ** 2)); B = np.linalg.solve(A.T @ W @ A + lam * np.eye(7), A.T @ W @ s.Y[i]); out.append(B[0]); r = s.Y[i] - A @ B; u.append(np.sqrt((r**2).sum(1).mean()) * (1 + D[len(out) - 1, i[0]]))
        return np.array(out), np.array(u)


class _Siec:
    def __init__(s, kopie=5, h=64, kroki=3000, lr=3e-3, seed=0):
        s.kopie, s.h, s.kroki, s.lr, s.seed = kopie, h, kroki, lr, seed

    def siec(s, d):
        return torch.nn.Sequential(torch.nn.Linear(6, s.h), torch.nn.SiLU(), torch.nn.Linear(s.h, s.h), torch.nn.SiLU(), torch.nn.Linear(s.h, d))

    def fit(s, E, Y, start=None, kroki=None):
        s.m, s.s = _std(E) if start is None else (start.m, start.s); s.ym, s.ys = (Y.mean(0), Y.std(0) + 1e-6) if start is None else (start.ym, start.ys)
        X = torch.tensor((E - s.m) / s.s, dtype=torch.float32); T = torch.tensor((Y - s.ym) / s.ys, dtype=torch.float32); g = torch.Generator().manual_seed(s.seed); torch.manual_seed(s.seed)
        s.N = [s.siec(Y.shape[1]) for _ in range(s.kopie)] if start is None else [__import__("copy").deepcopy(n) for n in start.N]
        for n in s.N:
            o = torch.optim.Adam(n.parameters(), s.lr)
            for _ in range(kroki or s.kroki):
                i = torch.randint(len(X), (min(256, len(X)),), generator=g); l = ((n(X[i]) - T[i]) ** 2).mean(); o.zero_grad(); l.backward(); o.step()
        return s

    @torch.no_grad()
    def pred(s, E):
        X = torch.tensor((E - s.m) / s.s, dtype=torch.float32); P = torch.stack([n(X) for n in s.N]).numpy() * s.ys + s.ym; return P.mean(0), np.linalg.norm(P.std(0), axis=-1)


class M1(_Siec):
    pass


class _Pary(torch.nn.Module):
    def __init__(s, d, h=16):
        super().__init__(); s.P = list(itertools.combinations(range(6), 2)); s.a = torch.nn.ModuleList([torch.nn.Sequential(torch.nn.Linear(1, h), torch.nn.SiLU(), torch.nn.Linear(h, d)) for _ in range(6)]); s.b = torch.nn.ModuleList([torch.nn.Sequential(torch.nn.Linear(2, h), torch.nn.SiLU(), torch.nn.Linear(h, d)) for _ in s.P])

    def forward(s, x):
        return sum(f(x[:, i : i + 1]) for i, f in enumerate(s.a)) + sum(f(x[:, list(p)]) for p, f in zip(s.P, s.b))


class M3(_Siec):
    def __init__(s, **k):
        super().__init__(kopie=3, **k)

    def siec(s, d):
        return _Pary(d)


def rot(x, w, p, t):
    """Obrót punktów x [..,3] o kąt t [..] wokół osi (kierunek w, punkt p)."""
    w = w / w.norm(); v = x - p; c, s_ = torch.cos(t)[..., None], torch.sin(t)[..., None]
    return p + v * c + torch.cross(w.expand_as(v), v, dim=-1) * s_ + w * (v * w).sum(-1, keepdim=True) * (1 - c)


class Lancuch(torch.nn.Module):
    """Łańcuch przegubów obrotowych w kolejności `kol` (kanały od podstawy). Obserwowany punkt m przy zerowych odczytach."""

    def __init__(s, kol, g):
        super().__init__(); s.kol = list(kol); s.w = torch.nn.Parameter(torch.randn(6, 3, generator=g)); s.p = torch.nn.Parameter(0.1 * torch.randn(6, 3, generator=g)); s.mp = torch.nn.Parameter(0.2 * torch.randn(3, generator=g))

    def forward(s, E):
        x = s.mp.expand(len(E), 3)
        for k in reversed(range(6)):
            j = s.kol[k]; x = rot(x, s.w[j], s.p[j], E[:, j])
        return x


def _dopasuj(kol, E, Y, starty=6, kroki=800, seed=0, lbfgs=300):
    g = torch.Generator().manual_seed(seed); Et, Yt = torch.tensor(E, dtype=torch.float32), torch.tensor(Y, dtype=torch.float32); naj = None
    for _ in range(starty):
        L = Lancuch(kol, g); o = torch.optim.Adam(L.parameters(), 0.02); sch = torch.optim.lr_scheduler.CosineAnnealingLR(o, kroki)
        for _ in range(kroki):
            l = ((L(Et) - Yt) ** 2).sum(-1).mean(); o.zero_grad(); l.backward(); o.step(); sch.step()
        lb = torch.optim.LBFGS(L.parameters(), max_iter=lbfgs, line_search_fn="strong_wolfe")

        def zam():
            lb.zero_grad(); q = ((L(Et) - Yt) ** 2).sum(-1).mean(); q.backward(); return q
        if lbfgs:
            lb.step(zam)
        with torch.no_grad():
            l = ((L(Et) - Yt) ** 2).sum(-1).mean()
        if naj is None or l.item() < naj[0]:
            naj = (l.item(), L)
    return naj


class M4:
    """Kolejność z prawdy (uprzywilejowana struktura). Niepewność: rozrzut 4 dopasowań na próbkach bootstrap."""

    def __init__(s, kol=None, seed=0, bootstrap=4):
        s.kol, s.seed, s.B = kol, seed, bootstrap

    def fit(s, E, Y):
        assert Y.shape[1] == 3; s.L = [_dopasuj(s.kol, E, Y, starty=10, seed=s.seed)[1]]; r = np.random.default_rng(s.seed)
        for b in range(s.B - 1):
            i = r.integers(len(E), size=len(E)); s.L.append(_dopasuj(s.kol, E[i], Y[i], starty=2, seed=s.seed + 1 + b)[1])
        return s

    @torch.no_grad()
    def pred(s, E):
        P = torch.stack([L(torch.tensor(E, dtype=torch.float32)) for L in s.L]).numpy(); return P[0], np.linalg.norm(P.std(0), axis=-1)


class M5(M4):
    """Kolejność nieznana. (1) Kanał o znikomym wpływie na obserwację (z regresji liniowej) idzie na koniec łańcucha. (2) Wszystkie 120 kolejności pozostałych pięciu, szybkie dopasowanie (3 starty) na ≤ 400 próbkach.
    (3) 8 najlepszych i zamiany sąsiadów najlepszej dopasowane porządnie (6 startów) na 80% danych i ocenione na 20%. Klasa „łańcuch obrotowy” podana przez człowieka; kolejność i parametry z danych."""

    def fit(s, E, Y):
        r = np.random.default_rng(s.seed); X = np.c_[np.ones(len(E)), E]; B = np.linalg.lstsq(X, Y, rcond=None)[0][1:]; wpl = np.linalg.norm(B, axis=1) * E.std(0); s.wplyw = wpl.tolist()
        slaby = int(np.argmin(wpl)); reszta = [i for i in range(6) if i != slaby] if wpl.min() < 0.05 * wpl.max() else list(range(6))
        kolejnosci = [list(p) + ([slaby] if len(reszta) == 5 else []) for p in itertools.permutations(reszta)]
        i = r.permutation(len(E)); n = int(0.8 * len(E)); a, b = i[:n], i[n:]; ms = a[: min(400, n)]; szyb = []
        for kol in kolejnosci:
            szyb.append((_dopasuj(kol, E[ms], Y[ms], starty=3, kroki=500, seed=s.seed, lbfgs=100)[0], kol))
        szyb.sort(key=lambda q: q[0]); ocena, byly = [], set()

        def ocen(kol):
            if tuple(kol) in byly:
                return
            byly.add(tuple(kol)); L = _dopasuj(kol, E[a], Y[a], starty=6, seed=s.seed)[1]
            with torch.no_grad():
                ocena.append((float(((L(torch.tensor(E[b], dtype=torch.float32)) - torch.tensor(Y[b], dtype=torch.float32)) ** 2).sum(-1).mean()), kol))
        for _, kol in szyb[:8]:
            ocen(kol)
        ocena.sort(key=lambda q: q[0]); naj = ocena[0][1]
        for x in range(4 if len(reszta) == 5 else 5):  # zamiany sąsiadów najlepszej hipotezy
            k2 = list(naj); k2[x], k2[x + 1] = k2[x + 1], k2[x]; ocen(k2)
        ocena.sort(key=lambda q: q[0]); s.hipotezy = [(tuple(k), v) for v, k in ocena]; s.kol = list(ocena[0][1]); return super().fit(E, Y)


MODELE = {"M0": M0, "M1": M1, "M2": M2, "M3": M3, "M4": M4, "M5": M5}
