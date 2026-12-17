"""E22: planiści A–D na tym samym zamrożonym modelu CREATE. Na razie wyłącznie próba techniczna (PREREG Iteracja 125); pełny bieg czeka na decyzję użytkownika.
  A   obecny: najniższy przewidywany koszt
  S   stała ostrożność: ten sam błąd wszędzie, mnożnik błędu dostrojony na wyobrażonych zadaniach (klasyka obowiązkowa)
  B   ostrożność zależna od ruchu: błąd oceniony z pamięci pomyłek, ta sama funkcja kosztu i tak samo dostrojony mnożnik
  C   największa szansa ukończenia: Σ po możliwych skutkach  [brak naruszenia] · V(stan, pozostałe ruchy − 1)
  C0  jak C, ale z błędem stałym: oddziela lepszą DECYZJĘ od lepszej OCENY NIEPEWNOŚCI
  D   jak C i może wykonać ruch sprawdzający, gdy spodziewany zysk z poznania świata przewyższa koszt: V(r) − V(r − 1) i ryzyko
  CL  kontrola: jak C, ale niepewności są przetasowane między ruchami (ten sam rozkład, zero wiedzy, który ruch jest ryzykowny)
  S0…S1.5  stała ostrożność z każdym mnożnikiem siatki; S* = najlepszy z nich, wybrany po fakcie w analizie
  PR  górna granica: prawdziwy skutek pierwszego ruchu z kopii symulatora (robot tego nie ma)
V uczy się wyłącznie z zadań wyobrażonych: świat = własny model + własne dawne pomyłki; 0 nowych interakcji.
  python scripts/E22_planisci.py pilot --ziarna 134-134"""
import argparse
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E22_niepewnosc as N  # noqa: E402
import E22_wybor as WYB  # noqa: E402
from E21 import *  # noqa: E402,F401,F403

G, P, T, E9, SK, Z, Z1, D1, H, SYM = N.G, N.P, N.T, N.E9, N.SK, N.Z, N.Z1, N.D1, N.H, N.P.SYM
MAX_P, ILE, N_POM, MNOZ = P.MAX_P, 16, 16, (0.0, 0.5, 0.75, 1.0, 1.5)
PLANISCI = ("A", *(f"S{x:g}" for x in MNOZ), "B", "C0", "C", "CL", "D", "PR")  # S = S{dostrojony mnożnik}, bez osobnych prób


def cechy_v(cel, st, r):
    """Stan zadania → cechy wartości: ile brakuje położenia i kąta (w jednostkach tolerancji), zapas do zakazu, ile zostało ruchów."""
    st = np.atleast_2d(st); p, a = cel.bledy(st)
    p, a = p / cel.tol_mm, (a / cel.tol_deg if cel.kat is not None else np.zeros(len(p)))
    m = np.zeros(len(st))
    for v in (0.003, 0.006, 0.01, 0.02):
        m += ~cel.narusza(st, v)
    r = np.broadcast_to(np.asarray(r, float), p.shape)
    lp, la, lr = np.log1p(p), np.log1p(a), np.log1p(r)
    return np.column_stack([np.ones(len(p)), lp, la, lp ** 2, la ** 2, lp * la, m / 4, m / 4 * lp, lr, lr * lp, lr * la, lr ** 2, bool(cel.zakazane) * np.ones(len(p)), bool(cel.zakazane) * lr, np.full(len(p), float(cel.kat is not None))])


class Wartosc:
    """V(stan, pozostałe ruchy) = szansa ukończenia; regresja logistyczna z karą, uczona na wyobrażonych próbach."""

    def __init__(s, F, y, g):
        s.sr, s.od = F.mean(0), F.std(0) + 1e-6; s.sr[0], s.od[0] = 0, 1
        naj = np.inf
        for lam in (1.0, 10.0, 100.0):  # siła kary z walidacji po całych próbach
            q = np.empty(len(y))
            for k in range(5):
                z = g % 5 == k; q[z] = s._p(F[z], s._ucz(F[~z], y[~z], lam))
            b = float(-(y * np.log(q) + (1 - y) * np.log(1 - q)).mean())
            if b < naj:
                naj, s.lam = b, lam
        s.w, s.strata, s.strata_stala = s._ucz(F, y, s.lam), naj, float(-(y.mean() * np.log(y.mean() + 1e-9) + (1 - y.mean()) * np.log(1 - y.mean() + 1e-9)))

    def _p(s, F, w):
        return np.clip(1 / (1 + np.exp(-np.clip((F - s.sr) / s.od @ w, -30, 30))), 1e-4, 1 - 1e-4)

    def _ucz(s, F, y, lam):
        X, w = (F - s.sr) / s.od, np.zeros(F.shape[1])
        for _ in range(25):
            p = s._p(F, w); A = (X * (p * (1 - p))[:, None]).T @ X + lam * np.eye(len(w))
            w = w + np.linalg.solve(A, X.T @ (y - p) - lam * w)
        return w

    def __call__(s, cel, st, r):
        st = np.asarray(st); v = s._p(cechy_v(cel, st.reshape(-1, 3), r), s.w).reshape(st.shape[:-1]) if np.max(r) > 0 else np.zeros(st.shape[:-1])
        return np.where(cel.gotowe(st, 0.8), 1.0, v)


class Planista:
    def __init__(s, kto, S, V=None, mnoz=1.0, par=None):
        s.kto, s.S, s.V, s.mn, s.diag = kto, S, V, mnoz, 0

    def skutki(s, rob, st, A0, rng, miara):
        """Możliwe stany po każdym z ruchów [n, N_POM, 3]."""
        s0 = np.tile(st, (len(A0), 1)); y = np.asarray(rob(s0, *A0.T)); i = rng.choice(len(s.S.X), N_POM, replace=False)
        v = s.S.ocen(E9.cechy(s0, *A0.T, SYM), rob) if miara != "stała" else {"stała": np.tile(s.S.sr, (len(A0), 1))}
        if s.kto == "CL":
            v = {miara: v[miara][rng.permutation(len(A0))]}
        E = N.probki(s.S, v, miara, i) * s.mn
        return E9.nastepny(np.repeat(s0, N_POM, 0), np.repeat(A0[:, 0], N_POM), (y[:, None] + E).reshape(-1, 3)).reshape(len(A0), N_POM, 3)

    def wybierz(s, rob, w, cel, st, rng, zostalo):
        A, J = P.planuj(rob, w, cel, st, rng, H); k = np.argsort(J)[:ILE]; A, J = A[k], J[k]
        if s.kto == "A":
            return A[0, 0]
        stala = s.kto == "C0" or s.kto.startswith("S")
        s1 = s.prawda(st, A)[:, None] if s.kto == "PR" else s.skutki(rob, st, A[:, 0], rng, "stała" if stala else s.S.naj); zle = N.narusza_droga(cel, np.asarray(st), s1, 0.002)
        if s.kto == "B" or s.kto.startswith("S"):
            og = A[np.repeat(np.arange(len(A)), N_POM), 1:]
            Jd = N.przebieg(rob, w, cel, s1.reshape(-1, 3), og).reshape(len(A), N_POM)
            return A[int(np.argmin((np.minimum(Jd, P.KARA) + P.KARA * zle).mean(1))), 0]
        Q = ((1 - zle) * s.V(cel, s1, zostalo - 1)).mean(1)
        if s.kto == "D" and rob.a.K and zostalo > 2:
            a = s.sprawdz(rob, w, cel, st, rng, zostalo, A, Q)
            if a is not None:
                s.diag += 1
                return a
        return A[int(np.argmax(Q)), 0]

    def sprawdz(s, rob, w, cel, st, rng, zostalo, A, Q):
        """Wartość informacji: ile zyskałby wybór, gdyby robot znał c, razy część niewiedzy o c, którą usuwa ruch sprawdzający."""
        a, c0 = rob.a, rob.c.copy()
        Hh = a.wplywy(np.array(rob.hx[-N.O.LMAX:])) / a.P.sk[:, None] if rob.hx else np.zeros((0, 3, a.K))
        C = np.linalg.inv(np.eye(a.K) + G.TEMP ** 2 * np.einsum("nok,nol->kl", Hh, Hh)); L = np.linalg.cholesky(C + 1e-9 * np.eye(a.K))
        M, s0 = [], np.tile(st, (len(A), 1))
        for z in rng.standard_normal((8, a.K)):
            rob.ustaw(c0 + L @ z); n1 = E9.nastepny(s0, A[:, 0, 0], np.asarray(rob(s0, *A[:, 0].T)))
            M.append((1 - N.narusza_droga(cel, np.asarray(st), n1, 0.002)) * s.V(cel, n1, zostalo - 1))
        rob.ustaw(c0); M = np.array(M); pelna = float(M.max(1).mean() - M.mean(0).max())  # wartość pełnej wiedzy o c
        if pelna <= 0:
            return None
        B = P._osiagalne(w, st, rng, 64)
        if B is None:
            return None
        g = a.wplywy(E9.cechy(np.tile(st, (len(B), 1)), *B.T, SYM)) / a.P.sk[:, None]
        Cn = np.linalg.inv(np.linalg.inv(C)[None] + G.TEMP ** 2 * np.einsum("nok,nol->nkl", g, g))
        czesc = 1 - np.trace(Cn, axis1=1, axis2=2) / np.trace(C)
        s1 = s.skutki(rob, st, B, rng, s.S.naj); zle = N.narusza_droga(cel, np.asarray(st), s1, 0.002)
        sam = ((1 - zle) * s.V(cel, s1, zostalo - 1)).mean(1)  # wartość ruchu bez informacji
        # cena: o ile ten ruch jest gorszy od najlepszego zwykłego (w tym ryzyko), ale nie mniej niż utrata jednego ruchu
        cena = np.maximum(Q.max() - sam, float(s.V(cel, np.asarray(st), zostalo) - s.V(cel, np.asarray(st), zostalo - 1)))
        zysk = czesc * pelna - cena
        i = int(np.argmax(zysk))
        return B[i] if zysk[i] > 0 else None


class Wyobrazony:
    """Świat w głowie robota: własny model + wylosowana dawna pomyłka. Żadnego symulatora."""

    def __init__(s, rob, S, w, rng):
        s.rob, s.S, s.w, s.rng = rob, S, w, rng

    def ruch(s, cel, st, a):
        y = np.asarray(s.rob(st[None], *a[:, None]))[0]; v = s.S.ocen(E9.cechy(st[None], *a[:, None], SYM), s.rob)
        e = N.probki(s.S, v, s.S.naj, [s.rng.integers(len(s.S.X))])[0, 0]
        n = E9.nastepny(st, a[0], y + e)
        return n, bool(N.narusza_droga(cel, st, n[None], 0.0)[0])


def proba_w_glowie(pl, sw, cel, rng):
    st, tor = np.array(cel.start, float), []
    for k in range(MAX_P):
        if cel.gotowe(st, 0.8):
            return True, tor
        tor.append((st, MAX_P - k)); a = pl.wybierz(sw.rob, sw.w, cel, st, rng, MAX_P - k)
        st, zle = sw.ruch(cel, st, np.asarray(a))
        if zle:
            return False, tor
    return bool(cel.gotowe(st)), tor


def zadania_w_glowie(rng, n, half):
    return [Z.zadanie(P.ZADANIA[i % 3], rng, half) for i in range(n)]


def przygotuj(m, S, seed, n_v=90, n_m=45):
    """Z samej pamięci: V (z prób planisty S w wyobraźni) oraz mnożniki ostrożności dla S i B. Rodzaje zadań: patrz PREREG."""
    t0, w = time.time(), G.swiat(np.zeros(6), 1)[0]
    mk = lambda i: (np.random.default_rng([seed, 260, i]), N.Robot(m))

    def seria(kto, mn, n, V=None, ziarno=0):
        W = []
        for i, cel in enumerate(zadania_w_glowie(np.random.default_rng([seed, 261, ziarno]), n, w.k.half)):
            r, rob = mk(1000 * ziarno + i)
            if m.K:
                rob.ustaw(r.standard_normal(m.K))
            W.append(proba_w_glowie(Planista(kto, S, V, mn), Wyobrazony(rob, S, w, r), cel, r) + (cel,))
        return W
    mn = {}
    for kto in ("S", "B"):
        q = {x: np.mean([a for a, *_ in seria(kto, x, n_m, ziarno=1)]) for x in MNOZ}; mn[kto] = max(q, key=lambda x: (q[x], -x)); mn[kto + "_krzywa"] = {str(a): float(b) for a, b in q.items()}
    F, y, g = [], [], []
    for i, (ok, tor, cel) in enumerate(seria("S", mn["S"], n_v, ziarno=2)):
        for st, r in tor:
            F.append(cechy_v(cel, st, r)[0]); y.append(ok); g.append(i)
    return Wartosc(np.array(F), np.array(y, float), np.array(g)), mn, time.time() - t0


def proba(pl, rob, w, cel, rng):
    """Jak P.proba, ale planista zna liczbę pozostałych ruchów. Ruch sprawdzający też zużywa ruch."""
    w.reset(cel.start); n, cz, sz = 0, 0.0, []
    while n < MAX_P:
        st = w.obs()
        if cel.gotowe(st, 0.8):
            break
        t0 = time.perf_counter(); a = pl.wybierz(rob, w, cel, st, rng, MAX_P - n); cz += time.perf_counter() - t0
        if not w.mozna(st, *a):
            a = P._osiagalne(w, st, rng, 1)[0]
        r = w.pchnij(*a, przed=st); n += 1
        if r["wykonane"]:
            rob.obserwuj(E9.cechy(st, *a, SYM), E9.skutek(st, r["po"], a[0], SYM))
        if r["poza"] or cel.narusza(np.array(w.tor)).any():
            return dict(sukces=False, naruszenie=True, pchniec=n, plan_ms=1e3 * cz / n)
    return dict(sukces=bool(cel.gotowe(w.stan())), naruszenie=False, pchniec=n, plan_ms=1e3 * cz / max(n, 1))


def jednostka(sc, seed, f, swiatow=6):
    m, S, zm = N.wczytaj(sc, seed); g, R = f.with_suffix(".pkl"), []
    V, mn, t_n = pickle.load(open(g, "rb")) if g.exists() else przygotuj(m, S, seed)
    f.parent.mkdir(parents=True, exist_ok=True); pickle.dump((V, mn, t_n), open(g, "wb"))
    for j, u in D1.swiaty(sc, seed, zm):
        if j >= swiatow:
            break
        for kto in PLANISCI:
            z_ = 970_000_000 + 1000 * seed + 10 * int(sc[1]) + j; w, kl = G.swiat(u, z_); w2 = G.swiat(u, z_)[0]; rob = N.Robot(m)
            for iz, zad in enumerate(P.ZADANIA):
                s_ = [seed, 226, int(sc[1]), j, iz, 0]; cel = Z.zadanie(zad, np.random.default_rng(s_), kl.half); rob.reset(); w.rng = np.random.default_rng([*s_, 1])
                for x, y in zip(*T.sesja(w, kl, np.random.default_rng([*s_, 2]), Z1.K_DIAG)[:2]):
                    rob.obserwuj(x, y)
                w.rng = np.random.default_rng([*s_, 3]); pl = Planista(kto, S, V, mn["B"] if kto == "B" else float(kto[1:]) if kto[0] == "S" else 1.0)  # w C, CL, C0, D błąd ma być prawdziwy, a nie zawyżony
                pl.prawda = lambda st, A: WYB.skutki(w, w2, st, A)
                R.append(dict(planista=kto, swiat=j, zadanie=zad, **proba(pl, rob, w, cel, np.random.default_rng([*s_, 4])), sprawdzajacych=pl.diag))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dict(seed=seed, sc=sc, K=m.K, mnozniki=mn, nauka_s=t_n, V=dict(strata=V.strata, strata_stala=V.strata_stala, lam=V.lam), wyniki=R), ensure_ascii=False))
    return R, mn, t_n, V


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("co", choices=["pilot"]); ap.add_argument("--ziarna", default="134-134"); ap.add_argument("--swiatow", type=int, default=6); a = ap.parse_args()
    z0, z1 = map(int, a.ziarna.split("-"))
    if z0 >= 480:
        sys.exit("pilot tylko na ziarnach roboczych")
    N.MOD = G.OUT / "pilot"
    for s in range(z0, z1 + 1):
        for sc in ("S3 dwie", "S4 cztery"):
            R, mn, t_n, V = jednostka(sc, s, Path(f"logs/E22/planisci/p_{sc[:2]}_s{s}.json"), a.swiatow)
            print(sc, s, "nauka z pamięci %.0f s" % t_n, mn, "strata V %.3f wobec stałej %.3f" % (V.strata, V.strata_stala))
            for k in PLANISCI:
                q = [r for r in R if r["planista"] == k]; print("  ", k, {x: round(float(np.mean([r[x] for r in q])), 2) for x in ("sukces", "naruszenie", "pchniec", "plan_ms", "sprawdzajacych")}, flush=True)
