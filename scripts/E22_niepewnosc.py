"""E22-0 (PREREG Iteracja 123): czy robot wie, kiedy się pomyli? Diagnostyka na gotowych modelach CREATE z E21 (bez nauki nowych modeli).
Miary niepewności, wszystkie wyłącznie z 1000 przeżytych pchnięć:
  stała      ten sam błąd wszędzie (odniesienie)
  proces     wariancja procesu Gaussa modelu, z niepewnością ukrytych zmiennych
  odległość  średnia odległość do 5 najbliższych przeżytych pchnięć
  pamięć     średni kwadrat własnych dawnych pomyłek przy podobnych pchnięciach
  połączona  regresja log błędu na trzech poprzednich
  python scripts/E22_niepewnosc.py decyzje -P 5 | granica -P 5 | analiza"""
import argparse
import json
import os
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E21 as G  # noqa: E402
import E21_diagnoza as D1  # noqa: E402
import E21_zadania as Z1  # noqa: E402
from E21 import *  # noqa: E402,F401,F403  (klasy potrzebne do odczytu modeli)

P, T, O, E9, SK, Z = G.P, G.T, G.O, G.P.E9, G.SK, Z1.Z
MOD, WY, H = G.OUT / "bieg", Path("logs/E22/diagnoza"), 4
U_ = ("stała", "proces", "odległość", "pamięć", "połączona")
N_SAS, EPS = 5, 1e-6


class Samowiedza:
    """Ocena wielkości własnego błędu przed ruchem. Skala i parametry dobrane na przeżytych pchnięciach, z pominięciem własnego bloku 25 pchnięć."""

    def __init__(s, a, X, Y):
        s.a, s.X = a, X
        Pz = G.Przeszlosc(X, Y)
        assert (Pz.l, Pz.lam) == (a.P.l, a.P.lam) and np.array_equal(a.P.X, X)
        n, s.K = len(X), a.K
        kow = a.C @ a.C.T if a.K else np.zeros((n, n))
        for i, z, m, MM in a.seg:
            kow[i:z, i:z] += np.trace(MM) - m @ m
        s.A = np.linalg.inv(Pz.K * (1 + G.RHO * kow) + Pz.lam * np.eye(n)) if a.K else Pz.A
        assert np.allclose(s.A @ Pz.Y, a.al, atol=1e-6)  # ten sam model co w E21
        # błędy na przeżytych pchnięciach: bez własnego bloku, c wyłącznie z wcześniejszych pchnięć
        B, Hw, v, kw = np.empty((n, 3)), np.empty((n, 3, a.K)), np.empty(n), Pz.K
        D = s._odl(X)
        s.grupa = np.arange(n) // G.BLOK_CV
        for i in range(0, n, G.BLOK_CV):
            q = slice(i, i + G.BLOK_CV)
            al = a.al - s.A[:, q] @ np.linalg.solve(s.A[q, q], a.al[q]); al[q] = 0
            B[q] = kw[q] @ al
            for k in range(a.K):
                Hw[q, :, k] = G.RHO * kw[q] @ (a.C[:, k, None] * al)
            v[q] = np.diag(np.linalg.inv(s.A[q, q]))
            D[q, q] = np.inf
        s.Hz, c = Hw, a.c(Hw / a.P.sk[:, None], O.podstaw(Pz.Y - B, a.P.sk))[:-1]
        s.e = np.clip(Y, -5, 5) - Pz.m - B - np.einsum("nok,nk->no", Hw, c)  # [SK]
        s.e2 = np.minimum(s.e ** 2, 50 * np.median(s.e ** 2, 0))
        s.sr = s.e2.mean(0)
        dl = np.sort(D, 1)[:, :N_SAS].mean(1)
        inny = s.grupa[:, None] != s.grupa
        # pamięć pomyłek: szerokość i siła ściągania do średniej z siatki, najlepsza wiarygodność
        naj = np.inf
        for lm in (0.35, 0.5, 0.7, 1.0, 1.4):
            W = G.jadro(X, X, lm * a.P.l) * inny
            for kap in (1, 3, 10, 30, 100):
                m2 = (W @ s.e2 + kap * s.sr) / (W.sum(1)[:, None] + kap)
                q = s._nll(m2)
                if q < naj:
                    naj, s.lm, s.kap, pam = q, lm, kap, m2
        sur = dict(zip(U_[1:4], (np.tile(v[:, None], 3), np.tile(dl[:, None] ** 2, 3), pam)))
        s.wsp, s.nll = {}, {"stała": s._nll(np.tile(s.sr, (n, 1)))}
        lg = np.log(s.e2.mean(1) / s.sr.mean() + 1e-3)
        for nm, kol in (("proces", ("proces",)), ("odległość", ("odległość",)), ("pamięć", ("pamięć",)), ("połączona", U_[1:4])):
            F = np.column_stack([np.ones(n)] + [np.log(sur[k].mean(1)) for k in kol])
            w = np.linalg.solve(F.T @ F + 1e-3 * np.eye(F.shape[1]), F.T @ lg)
            if len(kol) == 1:
                w[1] = max(w[1], 0.0)  # większa niepewność nie może znaczyć mniejszego błędu
                w[0] = (lg - w[1] * F[:, 1]).mean()
            pr = np.exp(F @ w)
            s.wsp[nm] = (kol, w, float((s.e2.mean(1) / s.sr.mean()).mean() / pr.mean()))
            s.nll[nm] = s._nll(s._wariancja(sur, nm))
        s.sur_z = sur
        s.z = {nm: s.e / np.sqrt(s._wariancja(sur, nm)) for nm in U_}  # wystandaryzowane dawne pomyłki
        s.naj = min(U_[1:], key=s.nll.get)

    def _nll(s, v):
        return float((np.log(v) + s.e2 / v).mean())

    def _odl(s, X):
        a, b = X / G.SKALA_X, s.X / G.SKALA_X
        return np.sqrt(np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1) - 2 * a @ b.T, 0))

    def _wariancja(s, sur, nm):
        """[n, 3] w jednostkach SK²: wspólny mnożnik razy średnia wariancja każdej składowej."""
        if nm == "stała":
            return np.tile(s.sr, (len(sur["proces"]), 1))
        kol, w, sk = s.wsp[nm]
        return np.clip(np.exp(w[0] + sum(wi * np.log(sur[k].mean(1)) for wi, k in zip(w[1:], kol))) * sk, 0.02, 50)[:, None] * s.sr

    def ocen(s, F, rob):
        """F [m, 8] → {miara: wariancja [m, 3]}. rob: Robot ze znanym c i historią rozpoznawczą."""
        F = np.atleast_2d(F)
        k = G.jadro(F, s.X, s.a.P.l)
        if s.K:
            c = rob.c
            q = k * (1 + G.RHO * (s.a.C @ c))
            v = s.a.P.lam + 1 + G.RHO * c @ c - np.einsum("mn,nk,mk->m", q, s.A, q, optimize=True)
            g = s.a.wplywy(F) / s.a.P.sk[:, None]
            Hh = s.a.wplywy(np.array(rob.hx[-O.LMAX:])) / s.a.P.sk[:, None] if rob.hx else np.zeros((0, 3, s.K))
            V = np.linalg.inv(np.eye(s.K) + G.TEMP ** 2 * np.einsum("nok,nol->kl", Hh, Hh))
            v = v + (np.einsum("mok,kl,mol->mo", g, V, g) * s.a.P.sk ** 2).mean(1)
        else:
            v = s.a.P.lam + 1 - np.einsum("mn,nk,mk->m", k, s.A, k, optimize=True)
        W = G.jadro(F, s.X, s.lm * s.a.P.l)
        sur = {"proces": np.tile(np.maximum(v, EPS)[:, None], 3), "odległość": np.tile(np.partition(s._odl(F), N_SAS, 1)[:, :N_SAS].mean(1)[:, None] ** 2 + EPS, 3),
               "pamięć": (W @ s.e2 + s.kap * s.sr) / (W.sum(1)[:, None] + s.kap)}
        return {nm: s._wariancja(sur, nm) for nm in U_}


class Robot(Z1.Robot):
    """Robot CREATE z E21; zapamiętuje c, z którego korzysta."""

    def ustaw(s, c):
        s.c = np.asarray(c, float)
        super().ustaw(s.c)


def wczytaj(sc, seed):
    d, zm = pickle.load(open(MOD / "modele" / f"{sc[:2]}_1000_s{seed}.pkl", "rb")), sorted(set(G.SCEN[sc][0]))
    X, Y, *_ = G.zycie(sc, seed, 1000)
    a = d["M"]["CREATE"]
    return a, Samowiedza(a, X, Y), zm


def probki(S, v, nm, idx):
    """Możliwe pomyłki [m, n, 3] (wzdłuż, w poprzek, obrót): dawne wystandaryzowane pomyłki × oceniona wielkość."""
    return S.z[nm][idx][None] * np.sqrt(v[nm])[:, None] * SK


def narusza_droga(cel, s0, s1, zapas=0.0):
    q = np.linspace(0, 1, 9)[1:].reshape(-1, *([1] * (s1.ndim - 1)), 1)
    return cel.narusza(s0 + q * (s1 - s0), zapas).any(0) | ~T.E15.w_prostokacie(s1[..., :2], T.E15.STOL, 0.0)


def decyzje(a):
    """Te same próby co w zadaniach E21 (robot CREATE), z zapisem każdej decyzji: ocena własnego błędu przed ruchem i prawdziwy skutek (kopia świata)."""
    sc, seed = a
    f = WY / f"d_{sc[:2]}_s{seed}.json"
    if f.exists():
        return f.name
    (m, S, zm), R, t0 = wczytaj(sc, seed), [], time.time()
    stare, sukcesy = json.loads((MOD / "zadania" / f"{sc[:2]}_s{seed}.json").read_text())["wyniki"], {}
    for q in stare:
        if q["arm"] == "CREATE":
            sukcesy[q["swiat"], q["zadanie"], q["konf"]] = (q["sukces"], q["pchniec"])
    idx = np.random.default_rng([seed, 230]).choice(1000, 200, replace=False)
    for j, u in D1.swiaty(sc, seed, zm):
        w, kl = G.swiat(u, 970_000_000 + 1000 * seed + 10 * int(sc[1]) + j)
        w2, _ = G.swiat(u, 1)
        rob = Robot(m)
        for iz, zad in enumerate(P.ZADANIA):
            for konf in range(Z1.N_KONF):
                s_ = [seed, 226, int(sc[1]), j, iz, konf]
                cel = Z.zadanie(zad, np.random.default_rng(s_), kl.half)
                rob.reset()
                w.rng = np.random.default_rng([*s_, 1])
                for x, y in zip(*T.sesja(w, kl, np.random.default_rng([*s_, 2]), Z1.K_DIAG)[:2]):
                    rob.obserwuj(x, y)
                w.rng = np.random.default_rng([*s_, 3])
                rng, r2, dec, t_dec = np.random.default_rng([*s_, 4]), np.random.default_rng([*s_, 8]), [], 0

                def planuj(model, w_, cel_, st, rng_, H_):
                    A, J = STARY(model, w_, cel_, st, rng_, H_)
                    pr = w.stan()
                    gr = [("wybrane", A[int(np.argmin(J)), 0], float(J.min()))] + [("rozważane", A[i, 0], float(J[i])) for i in r2.choice(len(A), 3, replace=False)] + [("losowe", b, np.nan) for b in P._osiagalne(w_, st, r2, 3)]
                    B = np.array([b for _, b, _ in gr])
                    F = E9.cechy(np.tile(st, (len(B), 1)), *B.T, P.SYM)
                    n1 = E9.nastepny(np.tile(st, (len(B), 1)), B[:, 0], np.asarray(model(np.tile(st, (len(B), 1)), *B.T)))
                    v = S.ocen(F, rob)
                    for i, (rodz, b, jm) in enumerate(gr):
                        if not w_.mozna(st, *b):
                            continue
                        w2.reset(pr)
                        wy = w2.pchnij(*b, przed=st)
                        po = w2.stan()
                        if not wy["wykonane"]:
                            continue
                        er = E9.skutek(n1[i], po, 0.0, P.SYM)[2], po[:2] - n1[i, :2]
                        e = E9.skutek(np.asarray(st), po, b[0], P.SYM) / SK - np.asarray(E9.skutek(np.asarray(st), n1[i], b[0], P.SYM)) / SK
                        pv = {}
                        for nm in U_:
                            d = probki(S, {nm: v[nm][i : i + 1]}, nm, idx)[0]
                            ps = np.asarray(E9.skutek(np.asarray(st), n1[i], b[0], P.SYM)) + d
                            pv[nm] = float(narusza_droga(cel, np.asarray(st), E9.nastepny(np.tile(st, (len(d), 1)), np.full(len(d), b[0]), ps)).mean())
                        dec.append(dict(rodz=rodz, krok=len([1 for q in dec if q["rodz"] == "wybrane"]) if rodz == "wybrane" else None, mm=float(np.linalg.norm(er[1]) * 1e3), st=float(abs(np.degrees(er[0]))), z={nm: float(np.sqrt((e ** 2 / v[nm][i]).sum())) for nm in U_}, u={nm: float(np.sqrt(v[nm][i].mean())) for nm in U_},
                                        pnar=pv, nar=bool(wy["poza"] or cel.narusza(np.array(w2.tor)).any()), bezp=bool(not narusza_droga(cel, np.asarray(st), n1[i][None])[0]), J=jm, d=float(b[2])))
                    return A, J

                STARY, P.planuj = P.planuj, planuj
                try:
                    wy = P.proba("CREATE", rob, w, cel, rng, H)
                finally:
                    P.planuj = STARY
                R.append(dict(swiat=j, zadanie=zad, konf=konf, dec=dec, zgodne=(wy["sukces"], wy["pchniec"]) == sukcesy[j, zad, konf], **wy))
    WY.mkdir(parents=True, exist_ok=True)
    prog = {nm: np.quantile(np.sqrt((S.z[nm] ** 2).sum(1)), [0.5, 0.8, 0.95]).tolist() for nm in U_}  # progi pokrycia z przeżytych pchnięć
    wl = dict(nll=S.nll, naj=S.naj, lm=S.lm, kap=S.kap, spearman={nm: float(np.corrcoef(rangi(np.sqrt(S._wariancja(S.sur_z, nm).mean(1))), rangi(np.sqrt((S.e ** 2).mean(1))))[0, 1]) for nm in U_[1:]}, wsp={k: list(map(float, q[1])) for k, q in S.wsp.items()})
    Path(str(f) + ".tmp").write_text(json.dumps(dict(seed=seed, scenariusz=sc, K=m.K, prog=prog, wlasne=wl, proby=R, czas_s=time.time() - t0))); os.replace(str(f) + ".tmp", f)
    return f.name


def rangi(x):
    s = np.sort(x)
    return (np.searchsorted(s, x, "left") + np.searchsorted(s, x, "right")) / 2


# ---------------------------------------------------------------- górna granica: drabina wiedzy o własnym błędzie
WIEDZA, N_KAND, N_POM, N_OG = ("stała", "oceniona", "idealna wielkość", "pełna"), 48, 16, 4


def przebieg(model, w, cel, S0, A):
    """Jak ocen_sekwencje z E19, ale każda sekwencja ma własny stan początkowy. S0 [N, 3], A [N, H, 3]."""
    st, zywe, p, a = S0.copy(), np.ones(len(S0), bool), *cel.bledy(S0)
    J = p + P.WAGA_KATA * a  # można też zatrzymać się od razu
    for t in range(A.shape[1]):
        phi, sk, d = A[:, t].T
        ok = zywe & w.mozna(st, phi, sk, d)
        nxt = E9.nastepny(st, phi, np.asarray(model(st, phi, sk, d)))
        ok &= T.E15.w_prostokacie(nxt[:, :2], T.E15.STOL, 0.003)
        zle = cel.narusza(st + np.linspace(0, 1, 9)[1:, None, None] * (nxt - st), 0.002).any(0)
        p, a = cel.bledy(nxt)
        J = np.where(ok, np.minimum(J, p + P.WAGA_KATA * a + P.LAM * (t + 1) + P.KARA * zle), J)
        zywe, st = ok & ~zle, np.where(ok[:, None], nxt, st)
    return J


def wybierz(tryb, model, S, w, w2, cel, st, rng, r2):
    """Wspólne propozycje obecnego planisty; różni je tylko wiedza o błędzie pierwszego ruchu. Wynik: pierwszy ruch o najmniejszym średnim koszcie."""
    A, J = P.planuj(model, w, cel, st, rng, H)
    kand = []
    for i in np.argsort(J):  # zróżnicowane pierwsze ruchy, najlepszy zawsze w zestawie
        r = np.abs(A[i, 0] - np.array([A[k, 0] for k in kand])) if kand else None
        if w.mozna(st, *A[i, 0]) and (r is None or not ((np.minimum(r[:, 0], 2 * np.pi - r[:, 0]) < 0.15) & (r[:, 1] < 0.003) & (r[:, 2] < 0.006)).any()):
            kand.append(i)
        if len(kand) == N_KAND:
            break
    if not kand:
        return None
    A = A[kand]
    s0 = np.tile(st, (len(A), 1))
    y = np.asarray(model(s0, *A[:, 0].T))
    n1 = E9.nastepny(s0, A[:, 0, 0], y)
    if tryb in ("stała", "oceniona"):
        nm = "stała" if tryb == "stała" else S.naj
        v = S.ocen(E9.cechy(s0, *A[:, 0].T, P.SYM), model)
        E = probki(S, v, nm, r2.choice(len(S.X), N_POM, replace=False))
        s1 = E9.nastepny(np.repeat(s0, E.shape[1], 0), np.repeat(A[:, 0, 0], E.shape[1]), (y[:, None] + E).reshape(-1, 3)).reshape(len(A), -1, 3)
    else:
        pr, po = w.stan(), []
        for b in A[:, 0]:
            w2.reset(pr)
            w2.pchnij(*b, przed=st)
            po.append(w2.stan())
        po = np.array(po)
        po[:, 2] = n1[:, 2] + E9.roznica_kata(po[:, 2], n1[:, 2], P.SYM)  # ten sam obrót bez przeskoku o pół obrotu
        if tryb == "pełna":
            s1 = po[:, None]
        else:
            r, d = np.linalg.norm(po[:, :2] - n1[:, :2], axis=1), np.abs(E9.roznica_kata(po[:, 2], n1[:, 2], P.SYM))
            k = np.arange(N_POM) * 2 * np.pi / N_POM + r2.uniform(0, 2 * np.pi)
            zn = np.where(np.arange(N_POM) % 2, 1.0, -1.0)
            s1 = n1[:, None] + np.stack([r[:, None] * np.cos(k), r[:, None] * np.sin(k), d[:, None] * zn], -1)
    n, m = s1.shape[:2]
    zle = narusza_droga(cel, np.asarray(st), s1, 0.002)  # ten sam zapas 2 mm co u obecnego planisty
    # ciąg dalszy z przesuniętego stanu: własny ogon albo ogon jednej z 3 najlepszych sekwencji (robot i tak planuje od nowa)
    og = np.stack([np.arange(n)] + [np.full(n, k) for k in range(min(N_OG - 1, n))], 1)
    q = og.shape[1]
    Jd = przebieg(model, w, cel, np.repeat(s1.reshape(-1, 3), q, 0), A[np.repeat(og[:, None], m, 1).reshape(-1), 1:]).reshape(n, m, q).min(2)
    return A[int(np.argmin((np.minimum(Jd, P.KARA) + P.KARA * zle).mean(1))), 0]


def granica(a):
    sc, seed = a
    f = WY / f"g_{sc[:2]}_s{seed}.json"
    if f.exists():
        return f.name
    (m, S, zm), R, t0 = wczytaj(sc, seed), [], time.time()
    for j, u in D1.swiaty(sc, seed, zm):
        w, kl = G.swiat(u, 970_000_000 + 1000 * seed + 10 * int(sc[1]) + j)
        w2, _ = G.swiat(u, 1)
        for tryb in WIEDZA:
            rob = Robot(m)
            for iz, zad in enumerate(P.ZADANIA):
                s_ = [seed, 226, int(sc[1]), j, iz, 0]
                cel = Z.zadanie(zad, np.random.default_rng(s_), kl.half)
                rob.reset()
                w.rng = np.random.default_rng([*s_, 1])
                for x, y in zip(*T.sesja(w, kl, np.random.default_rng([*s_, 2]), Z1.K_DIAG)[:2]):
                    rob.obserwuj(x, y)
                w.rng, r2 = np.random.default_rng([*s_, 3]), np.random.default_rng([*s_, 9])
                stary, P.wybierz_prawda = P.wybierz_prawda, lambda model, w_, w2_, cel_, st, rng, H_: wybierz(tryb, model, S, w_, w2_, cel_, st, rng, r2)
                try:
                    wy = P.proba("PRAWDA", rob, w, cel, np.random.default_rng([*s_, 4]), H, w2)
                finally:
                    P.wybierz_prawda = stary
                R.append(dict(tryb=tryb, swiat=j, zadanie=zad, **wy))
    WY.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(dict(seed=seed, scenariusz=sc, K=m.K, naj=S.naj, wyniki=R, czas_s=time.time() - t0))); os.replace(str(f) + ".tmp", f)
    return f.name


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["decyzje", "granica"])
    ap.add_argument("--ziarna", default="480-503"); ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args()
    z0, z1 = map(int, a.ziarna.split("-"))
    L, t0 = [(sc, s) for s in range(z0, z1 + 1) for sc in G.SCEN if sc[:2] in ("S3", "S4")], time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(globals()[a.co], L), 1):
            print(f"{time.strftime('%H:%M:%S')} E22-0 {a.co} {i}/{len(L)} {f}, {time.time() - t0:.0f} s", flush=True)
