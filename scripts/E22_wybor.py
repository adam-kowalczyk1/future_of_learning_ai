"""E22-0, część C (PREREG Iteracja 123, Dopisek 1): wszyscy wybierają spośród TYCH SAMYCH 16 najlepszych propozycji obecnego planisty; różni ich tylko wiedza.
  obecny            najniższy koszt przewidywany
  prosta statystyka koszt + średnia dawna pomyłka 5 najbliższych przeżytych pchnięć
  wielkość: oceniona / idealna      wie, JAK BARDZO się pomyli (kierunek nieznany)
  kierunek: oceniony / idealny      wie, W KTÓRĄ STRONĘ się pomyli (wielkość oceniona z pamięci)
  ranking           uczy się z własnych pomyłek, o ile prawdziwy koszt odbiega od przewidywanego, i szereguje propozycje wprost
  pierwszy ruch     zna prawdziwy skutek pierwszego ruchu każdej propozycji
  weryfikacja 16    symulator sprawdza całe propozycje (jak w E21)
Wiedza „oceniona” i ranking korzystają wyłącznie z 1000 przeżytych pchnięć i zadań wyobrażonych (bez nowych interakcji, bez zadań testowych).
  python scripts/E22_wybor.py pula -P 5 | proby -P 5 | koszt"""
import argparse
import json
import os
import resource
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E22_niepewnosc as N  # noqa: E402
from E21 import *  # noqa: E402,F401,F403

G, P, T, E9, SK, Z, Z1, D1, H, SYM = N.G, N.P, N.T, N.E9, N.SK, N.Z, N.Z1, N.D1, N.H, N.P.SYM
WY, ILE, N_WYOBR, N_PROB, CAP = Path("logs/E22/wybor"), 16, 24, 3, 200.0
TRYBY = ("prosta statystyka", "wielkość oceniona", "wielkość idealna", "kierunek oceniony", "kierunek idealny", "ranking", "pierwszy ruch", "weryfikacja 16")
Z_PRAWDA = ("wielkość idealna", "kierunek idealny", "pierwszy ruch")


def stany_z_cech(X):
    """Stan klocka i pchnięcie z zapamiętanych cech (kąt z dokładnością do pół obrotu, klocek jest symetryczny)."""
    a, phi = np.arctan2(X[:, 3], X[:, 2]), np.arctan2(X[:, 5], X[:, 4]) / SYM
    return np.column_stack([X[:, 0] * 0.12, X[:, 1] * 0.055 - 0.195, a - phi]), np.column_stack([phi, X[:, 6] * 0.03, X[:, 7] * 0.09])


def koszt_stanu(cel, st):
    p, a = cel.bledy(st)
    return p + P.WAGA_KATA * a


def margines(cel, s0, s1):
    """Ile milimetrów zapasu ma droga do strefy zakazanej: 0, 3, 6, 10 albo 15."""
    q = np.linspace(0, 1, 9)[1:].reshape(-1, *([1] * (s1.ndim - 1)), 1)
    tor, m = s0 + q * (s1 - s0), np.zeros(s1.shape[:-1])
    for v in (0.0, 0.003, 0.006, 0.010, 0.015):
        m = np.where(~cel.narusza(tor, v).any(0), v * 1e3, m)
    return m


class Wybor:
    """Wiedza robota zebrana z przeżytych pchnięć: pamięć pomyłek i ranking."""

    def __init__(s, m, S, X, Y, w, seed, ranking=True):
        s.m, s.S, s.X, s.Y = m, S, X, Y
        # kierunek: ściągnięta do zera średnia podpisana pomyłka przy podobnych pchnięciach; parametry z wiarygodności bez własnego bloku
        inny, naj = S.grupa[:, None] != S.grupa, np.inf
        e = np.clip(S.e, -4 * np.sqrt(S.sr), 4 * np.sqrt(S.sr))
        for lm in (0.25, 0.35, 0.5, 0.7, 1.0):
            W = G.jadro(X, X, lm * m.P.l) * inny
            for kap in (1, 3, 10, 30, 100, 1000):
                b = W @ e / (W.sum(1)[:, None] + kap)
                q = float((((S.e - b) ** 2) / S.sr).mean())
                if q < naj:
                    naj, s.lk, s.kk, mk = q, lm, kap, b
        s.ek, s.zysk_kierunku = e, 1 - naj / float((S.e ** 2 / S.sr).mean())
        s.ranking = None
        if ranking:
            s._naucz_rankingu(w, mk, np.random.default_rng([seed, 240]))

    def kierunek(s, F):
        W = G.jadro(F, s.X, s.lk * s.m.P.l)
        return W @ s.ek / (W.sum(1)[:, None] + s.kk)  # [SK]

    def _cechy(s, F, st, n1, cel, J, v, kier, phi):
        """Opis propozycji dla rankingu: czego robot spodziewa się po ruchu, jak blisko zakazu, jak bardzo i w którą stronę mylił się przy podobnych."""
        n2 = E9.nastepny(st, phi, np.asarray(E9.skutek(st, n1, phi, SYM)) + kier * SK)
        c1 = koszt_stanu(cel, n1)
        p, a = cel.bledy(n1)
        return np.column_stack([np.minimum(J, CAP) / 50, np.minimum(c1, CAP) / 50, p / 50, a / 45, margines(cel, st, n1) / 5, (margines(cel, st, n2) - margines(cel, st, n1)) / 5, (koszt_stanu(cel, n2) - c1) / 10,
                                *[0.5 * np.log(v[k].mean(1)) for k in ("proces", "odległość", "pamięć")], np.linalg.norm(n1[:, :2] - st[:, :2], axis=1) / 0.03, np.abs(E9.roznica_kata(n1[:, 2], st[:, 2], SYM)), F / G.SKALA_X])

    def _naucz_rankingu(s, w, mk, rng):
        m, S = s.m, s.S
        st, A = stany_z_cech(s.X)
        po = E9.nastepny(st, A[:, 0], s.Y * SK)  # co się naprawdę stało
        n1 = E9.nastepny(st, A[:, 0], (s.Y - S.e) * SK)  # czego robot by się spodziewał bez tego wspomnienia
        rob = N.Robot(m)
        # ogony: model zakłada świat o c = 0 (dzieciństwo nie mówi robotowi, w jakim świecie żył)
        v = {k: S._wariancja(S.sur_z, k) for k in N.U_}
        C, D, J, g = [], [], [], []
        for i in range(len(s.X)):
            zad = []
            for _ in range(N_WYOBR):  # wyobrażone zadanie: losowy cel i najwyżej dwie losowe strefy zakazane
                strefy = []
                for _ in range(rng.integers(0, 3)):
                    c, h = np.array([rng.uniform(-0.12, 0.12), rng.uniform(-0.25, -0.14)]), rng.uniform(0.008, 0.03, 2)
                    strefy.append((c[0] - h[0], c[0] + h[0], c[1] - h[1], c[1] + h[1]))
                z = Z.Cel(st[i], np.array([rng.uniform(-0.11, 0.11), rng.uniform(-0.24, -0.15)]), 15.0, rng.uniform(-np.pi, np.pi) if rng.random() < 0.5 else None, 10.0, tuple(strefy))
                if not z.narusza(st[i][None], 0.002)[0]:
                    zle = N.narusza_droga(z, st[i], n1[i][None], 0.002)[0]
                    zad.append((koszt_stanu(z, n1[i][None])[0] - koszt_stanu(z, st[i][None])[0] + 1e3 * zle, len(zad), z))
            for _, _, z in sorted(zad)[:N_PROB]:  # zostają zadania, w których robot wybrałby to pchnięcie
                B = P.losowe(rng, (48, H - 1))
                Jt = N.przebieg(rob, w, z, np.tile(n1[i], (48, 1)), B)
                k = np.argsort(Jt)[:N.N_OG]
                pr = float(N.przebieg(rob, w, z, np.tile(po[i], (len(k), 1)), B[k]).min())
                zp = bool(N.narusza_droga(z, st[i], po[i][None])[0])
                J.append(float(Jt[k[0]]) + P.LAM + P.KARA * bool(N.narusza_droga(z, st[i], n1[i][None], 0.002)[0])); D.append(CAP if zp else min(pr + P.LAM, CAP)); g.append(S.grupa[i])
                C.append(s._cechy(s.X[i : i + 1], st[i : i + 1], n1[i : i + 1], z, np.array(J[-1:]), {k_: q[i : i + 1] for k_, q in v.items()}, mk[i : i + 1], A[i : i + 1, 0])[0])
        C, y, g = np.array(C), np.array(D) - np.minimum(J, CAP), np.array(g)
        s.sr, s.od = C.mean(0), C.std(0) + 1e-6
        r2 = np.random.default_rng(0)
        s.Om, s.fa = r2.normal(size=(C.shape[1], 300)), r2.uniform(0, 2 * np.pi, 300)
        naj, f = np.inf, g % 5
        for sz in (0.05, 0.1, 0.2, 0.4):
            B = s._baza(C, sz)
            for lam in (3.0, 10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0):
                q = np.empty(len(y))
                for k in range(5):
                    z = f == k
                    q[z] = B[z] @ s._grzbiet(B[~z], y[~z], lam)
                b = float(((y - q) ** 2).mean())
                if b < naj:
                    naj, s.sz, par = b, sz, lam
        s.ranking, s.lam = s._grzbiet(s._baza(C, s.sz), y, par), par
        s.r2 = 1 - naj / float(y.var())
        s.przyklady = len(y)

    def _baza(s, C, sz):
        q = (C - s.sr) / s.od
        return np.column_stack([np.ones(len(q)), q, np.cos(sz * q @ s.Om + s.fa)])

    @staticmethod
    def _grzbiet(B, y, lam):
        K = lam * np.eye(B.shape[1]); K[0, 0] = 1e-6
        return np.linalg.solve(B.T @ B + K, B.T @ y)

    # ---- wybór spośród 16
    def oceny(s, tryby, rob, w, cel, st, A, J, po, r2):
        """A [16, H, 3] propozycje, J koszty przewidywane, po: prawdziwe skutki pierwszego ruchu (tylko dla wyroczni). → {tryb: ocena [16]}, mniej = lepiej."""
        S, n = s.S, len(A)
        s0 = np.tile(st, (n, 1))
        y = np.asarray(rob(s0, *A[:, 0].T)); n1 = E9.nastepny(s0, A[:, 0, 0], y)
        F = E9.cechy(s0, *A[:, 0].T, SYM)
        og = np.stack([np.arange(n)] + [np.full(n, k) for k in range(N.N_OG - 1)], 1)

        def koszt(s1):  # średni koszt po możliwych stanach po pierwszym ruchu [n, m, 3]
            m = s1.shape[1]
            Jd = N.przebieg(rob, w, cel, np.repeat(s1.reshape(-1, 3), N.N_OG, 0), A[np.repeat(og[:, None], m, 1).reshape(-1), 1:]).reshape(n, m, -1).min(2)
            return (np.minimum(Jd, P.KARA) + P.KARA * N.narusza_droga(cel, np.asarray(st), s1, 0.002)).mean(1)
        w_ = {"obecny": J}
        v = S.ocen(F, rob) if {"wielkość oceniona", "kierunek idealny", "ranking"} & set(tryby) else None
        k = np.arange(N.N_POM) * 2 * np.pi / N.N_POM + r2.uniform(0, 2 * np.pi); zn = np.where(np.arange(N.N_POM) % 2, 1.0, -1.0)
        if po is not None:
            d = po[:, :2] - n1[:, :2]; r, kt = np.linalg.norm(d, axis=1), E9.roznica_kata(po[:, 2], n1[:, 2], SYM)
        for t in tryby:
            if t == "prosta statystyka":
                q = np.argpartition(S._odl(F), N.N_SAS, 1)[:, :N.N_SAS]
                e = np.abs(S.e[q] * SK)
                w_[t] = J + (np.hypot(e[..., 0], e[..., 1]) * 1e3 + P.WAGA_KATA * np.degrees(e[..., 2])).mean(1)
            elif t == "wielkość oceniona":
                E = N.probki(S, v, S.naj, r2.choice(len(S.X), N.N_POM, replace=False))
                w_[t] = koszt(E9.nastepny(np.repeat(s0, N.N_POM, 0), np.repeat(A[:, 0, 0], N.N_POM), (y[:, None] + E).reshape(-1, 3)).reshape(n, -1, 3))
            elif t == "wielkość idealna":
                w_[t] = koszt(n1[:, None] + np.stack([r[:, None] * np.cos(k), r[:, None] * np.sin(k), np.abs(kt)[:, None] * zn], -1))
            elif t == "kierunek oceniony":
                w_[t] = koszt(E9.nastepny(s0, A[:, 0, 0], y + s.kierunek(F) * SK)[:, None])
            elif t == "kierunek idealny":  # strona pomyłki prawdziwa, jej wielkość z pamięci robota
                q = np.sqrt(v[S.naj]) * SK
                w_[t] = koszt(np.column_stack([n1[:, :2] + d / (r[:, None] + 1e-9) * np.hypot(q[:, 0], q[:, 1])[:, None], n1[:, 2] + np.sign(kt) * q[:, 2]])[:, None])
            elif t == "ranking":
                w_[t] = np.minimum(J, CAP) + s._baza(s._cechy(F, s0, n1, cel, J, v, s.kierunek(F), A[:, 0, 0]), s.sz) @ s.ranking
            elif t == "pierwszy ruch":
                w_[t] = koszt(po[:, None])
        return w_


def skutki(w, w2, st, A, n1=None):
    pr, po = w.stan(), []
    for b in A[:, 0]:
        w2.reset(pr)
        if w2.mozna(st, *b):
            w2.pchnij(*b, przed=st)
        po.append(w2.stan())
    return np.array(po)


def prawdziwy_koszt(w2, cel, pr, A):
    """Całe propozycje w symulatorze, dokładnie jak wybierz_prawda z E19."""
    return np.array([D1.wykonaj(w2, cel, pr, a)[2] for a in A])


def przygotuj(sc, seed, ranking=True):
    m, S, zm = N.wczytaj(sc, seed)
    X, Y, *_ = G.zycie(sc, seed, 1000)
    w, _ = G.swiat(np.zeros(6), 1)
    return m, Wybor(m, S, X, Y, w, seed, ranking), zm


def jedna_proba(tryb, W, rob, w, w2, kl, s_, zad, dziennik=None):
    cel = Z.zadanie(zad, np.random.default_rng(s_), kl.half)
    rob.reset()
    w.rng = np.random.default_rng([*s_, 1])
    for x, y in zip(*T.sesja(w, kl, np.random.default_rng([*s_, 2]), Z1.K_DIAG)[:2]):
        rob.obserwuj(x, y)
    w.rng, r2 = np.random.default_rng([*s_, 3]), np.random.default_rng([*s_, 9])

    def wybierz(model, w_, w2_, cel_, st, rng, H_):
        A, J = P.planuj(model, w_, cel_, st, rng, H_)
        k = np.argsort(J)[:ILE]; A, J = A[k], J[k]
        if dziennik is not None:
            po = skutki(w, w2, st, A)
            oc = W.oceny([t for t in TRYBY if t != "weryfikacja 16"], model, w_, cel_, st, A, J, po, r2)
            dziennik.append(dict(J=prawdziwy_koszt(w2, cel_, w.stan(), A).round(2).tolist(), **{t: np.asarray(v).round(3).tolist() for t, v in oc.items()}))
            return A[0, 0]
        if tryb == "weryfikacja 16":
            return A[int(np.argmin(prawdziwy_koszt(w2, cel_, st, A))), 0]
        po = skutki(w, w2, st, A) if tryb in Z_PRAWDA else None
        return A[int(np.argmin(W.oceny([tryb], model, w_, cel_, st, A, J, po, r2)[tryb])), 0]
    stary, P.wybierz_prawda = P.wybierz_prawda, wybierz
    try:
        return P.proba("PRAWDA", rob, w, cel, np.random.default_rng([*s_, 4]), H, w2)
    finally:
        P.wybierz_prawda = stary


def jednostka(sc, seed, tryby, f, pula):
    if f.exists():
        return f.name
    t0 = time.time()
    (m, W, zm), R = przygotuj(sc, seed), []
    t_n = time.time() - t0
    for j, u in D1.swiaty(sc, seed, zm):
        if j >= (3 if pula else 4):  # pula: 3 światy wystarczą do oceny szeregowania; próby: 4 światy (koszt)
            break
        w, kl = G.swiat(u, 970_000_000 + 1000 * seed + 10 * int(sc[1]) + j); w2, _ = G.swiat(u, 1)
        rob = N.Robot(m)
        for t in tryby:
            for iz, zad in enumerate(P.ZADANIA):
                dz = [] if pula else None
                wy = jedna_proba(t, W, rob, w, w2, kl, [seed, 226, int(sc[1]), j, iz, 0], zad, dz)
                R.append(dict(tryb=t, swiat=j, zadanie=zad, **wy, **(dict(dec=dz) if pula else {})))
    f.parent.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(dict(seed=seed, scenariusz=sc, K=m.K, naj=W.S.naj, r2_rankingu=W.r2, zysk_kierunku=W.zysk_kierunku, par=[W.sz, W.lam, W.lk, W.kk], przyklady=W.przyklady, nauka_s=t_n, wyniki=R, czas_s=time.time() - t0))); os.replace(str(f) + ".tmp", f)
    return f.name


def pula(a):
    return jednostka(*a, ("obecny",), WY / f"u_{a[0][:2]}_s{a[1]}.json", True)


def proby(a):
    return jednostka(*a, TRYBY, WY / f"w_{a[0][:2]}_s{a[1]}.json", False)


def koszt_jednego(tryb, n=40):
    """Osobny proces: nauka wiedzy z pamięci, potem 40 decyzji. Czas bez symulatora-wyroczni; szczyt RAM całego procesu."""
    baza = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    sc, seed = "S4 cztery", 480
    m, S, zm = N.wczytaj(sc, seed)
    X, Y, *_ = G.zycie(sc, seed, 1000)
    w, kl = G.swiat(np.zeros(6), 1); t0 = time.perf_counter()
    W = Wybor(m, S, X, Y, w, seed, tryb == "ranking"); t_n = time.perf_counter() - t0
    przed = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    rob, cz = N.Robot(m), []
    for x, y in zip(*T.sesja(w, kl, np.random.default_rng(0), 5)[:2]):
        rob.obserwuj(x, y)
    for i in range(n):
        cel = Z.zadanie(P.ZADANIA[i % 3], np.random.default_rng(i), kl.half); r2 = np.random.default_rng(i)
        t0 = time.perf_counter()
        A, J = P.planuj(rob, w, cel, cel.start, np.random.default_rng(i), H); k = np.argsort(J)[:ILE]; A, J = A[k], J[k]
        if tryb != "obecny":
            W.oceny([tryb], rob, w, cel, cel.start, A, J, None, r2)
        cz.append(1e3 * (time.perf_counter() - t0))
    p = dict(model=m.P.X.nbytes + m.C.nbytes + m.al.nbytes)
    if tryb != "obecny":
        p["pomyłki"] = S.e.nbytes + S.e2.nbytes
    if tryb in ("wielkość oceniona", "ranking"):
        p["odwrotność jądra"] = S.A.nbytes
    if tryb == "ranking":
        p["ranking"] = W.ranking.nbytes + W.Om.nbytes + W.fa.nbytes + W.sr.nbytes + W.od.nbytes
    print(json.dumps(dict(tryb=tryb, czas_ms=float(np.median(cz)), czas_p95_ms=float(np.quantile(cz, .95)), nauka_s=t_n, pamiec_MB={a: b / 1e6 for a, b in p.items()}, pamiec_razem_MB=sum(p.values()) / 1e6, szczyt_RAM_MB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, szczyt_po_nauce_MB=przed / 1e6, sam_python_i_biblioteki_MB=baza / 1e6)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["pula", "proby", "koszt", "koszt1"]); ap.add_argument("--tryb"); ap.add_argument("-P", type=int, default=5); ap.add_argument("--ziarna", default="480-503")
    a = ap.parse_args()
    if a.co == "koszt1":
        koszt_jednego(a.tryb); sys.exit()
    if a.co == "koszt":
        o = [json.loads(subprocess.run([sys.executable, __file__, "koszt1", "--tryb", t], capture_output=True, text=True, check=True).stdout.splitlines()[-1]) for t in ("obecny", "prosta statystyka", "wielkość oceniona", "kierunek oceniony", "ranking")]
        (WY / "koszt.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
        for q in o:
            print(q)
        sys.exit()
    z0, z1 = map(int, a.ziarna.split("-"))
    L, t0 = [(sc, s) for s in range(z0, z1 + 1) for sc in G.SCEN if sc[:2] in ("S3", "S4")], time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(globals()[a.co], L), 1):
            print(f"{time.strftime('%H:%M:%S')} E22-0 {a.co} {i}/{len(L)} {f}, {time.time() - t0:.0f} s", flush=True)
