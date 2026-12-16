"""E21, diagnostyka EKSPLORACYJNA (PREREG, Dopisek 4 do Iteracji 122): dlaczego modele, które lepiej przewidują, gorzej działają? Nie zmienia żadnego werdyktu.
  python scripts/E21_diagnoza.py decyzje -P 2     → logs/E21/bieg/diagnoza/d_*.npz   (wspólna pula sekwencji w prawdziwym symulatorze, oceniona przez wszystkie modele)
  python scripts/E21_diagnoza.py prawda -P 2      → logs/E21/bieg/diagnoza/p_*.json  (te same zadania, planista z prawdziwą dynamiką)
  python scripts/E21_diagnoza.py pamiec           → logs/E21/bieg/diagnoza/pamiec.json (jeden proces)"""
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
import E21_zadania as Z1  # noqa: E402
from E21 import *  # noqa: E402,F401,F403  (klasy potrzebne do odczytu modeli)

P, T, E9, Z = G.P, G.T, G.P.E9, Z1.Z
KAT, WY = G.OUT / "bieg", G.OUT / "bieg" / "diagnoza"
RAM, H, N_LOS, N_ROZ, SW = Z1.RAM, 4, 20, 10, 2
PR16 = ("H", "K0", "K2", "K4", "CREATE")  # czyje propozycje poprawia prawdziwa dynamika


def uczen(d, arm, u, zm):
    return Z1.RobotF(d["M"]["K0"], d["PR"]["F regresja"]) if arm == "F regresja" else Z1.Robot(d["M"][arm], u[zm] if arm == "H" else None)


def swiaty(sc, seed, zm):
    """Te same światy co w zadaniach E21."""
    rng = np.random.default_rng([seed, 225, int(sc[1])])
    for j in range(Z1.N_SW):
        u = np.zeros(6); u[zm] = rng.uniform(-1, 1, len(zm))
        yield j, u


def wczytaj(sc, seed):
    return pickle.load(open(KAT / "modele" / f"{sc[:2]}_1000_s{seed}.pkl", "rb")), sorted(set(G.SCEN[sc][0]))


def blad_stanu(a, b):
    """[mm], [°]"""
    return np.linalg.norm(a[..., :2] - b[..., :2], axis=-1) * 1e3, np.abs(np.degrees(E9.roznica_kata(a[..., 2], b[..., 2], P.SYM)))


def wykonaj(w, cel, s0, A, los=None):
    """Prawdziwy przebieg sekwencji ze znanego stanu s0. los: rng → akcje losowane na bieżąco z osiągalnych w prawdziwym stanie. → stany, akcje, koszt J (jak u planisty, do H ruchów), naruszenie, czy cel osiągnięty."""
    w.reset(s0)
    S, B, j, nar, cel_ok = [np.array(s0)], [], P.KARA * 10.0, False, False
    for t in range(len(A) if los is None else A):
        st = w.stan()
        a = A[t] if los is None else P._osiagalne(w, st, los, 1)[0]
        if not w.mozna(st, *a):
            break
        r = w.pchnij(*a, przed=st)
        if not r["wykonane"]:
            break
        po = w.stan()
        S.append(po); B.append(a)
        zle = bool(r["poza"] or cel.narusza(np.array(w.tor)).any())
        if t < H and not nar:
            p, k = cel.bledy(po)
            j = min(j, float(p + P.WAGA_KATA * k + P.LAM * (t + 1) + P.KARA * zle))
            nar |= zle
            cel_ok |= bool(cel.gotowe(po)) and not nar
        if r["poza"]:
            break
    return np.array(S), np.array(B).reshape(-1, 3), j, nar, cel_ok


def decyzje(a):
    sc, seed = a
    f = WY / f"d_{sc[:2]}_s{seed}.npz"
    if f.exists():
        return f.name
    d, zm = wczytaj(sc, seed)
    W = dict(zrodlo=[], rodzaj=[], dec=[], J=[], nar=[], ok=[], Jm=[], narm=[], e1=[], en=[], c=[])
    for j, u in swiaty(sc, seed, zm):
        if j >= SW:
            break
        w, kl = G.swiat(u, 980_000_000 + 1000 * seed + 10 * int(sc[1]) + j)
        for iz, zad in enumerate(P.ZADANIA):
            s_ = [seed, 226, int(sc[1]), j, iz, 0]  # dokładnie ta sama konfiguracja co próba nr 0 w zadaniach
            cel = Z.zadanie(zad, np.random.default_rng(s_), kl.half)
            w.rng = np.random.default_rng([*s_, 1])
            DX, DY = T.sesja(w, kl, np.random.default_rng([*s_, 2]), Z1.K_DIAG)[:2]
            R = {m: uczen(d, m, u, zm) for m in RAM}
            for r in R.values():
                for x, y in zip(DX, DY):
                    r.obserwuj(x, y)
            s0, pula = cel.start, []
            rl = np.random.default_rng([*s_, 5])
            for _ in range(N_LOS):
                pula.append(("los", "losowe", wykonaj(w, cel, s0, 5, rl)))
            wlasne = {}
            for m, r in R.items():
                A, J = P.planuj(r, w, cel, s0, np.random.default_rng([*s_, 4]), H)
                for i in np.random.default_rng([*s_, 6]).choice(len(A), N_ROZ, replace=False):
                    pula.append((m, "rozważane", wykonaj(w, cel, s0, A[i])))
                wlasne[m] = wykonaj(w, cel, s0, A[int(np.argmin(J))])
                pula.append((m, "wybrane", wlasne[m]))
                A, J = P.planuj(r, w, cel, s0, np.random.default_rng([*s_, 7]), 5)  # tylko do narastania błędu: ten sam planista z horyzontem 5
                pula.append((m, "wybrane5", wykonaj(w, cel, s0, A[int(np.argmin(J))])))
            pula = [q for q in pula if len(q[2][1])]
            nd = len(W["dec"]) and W["dec"][-1] + 1
            for zr, rodz, (S, B, jt, nar, ok) in pula:
                e1, en, Jm, narm = np.full((len(RAM), 5, 2), np.nan), np.full((len(RAM), 5, 2), np.nan), [], []
                Bh = np.full((H, 3), 0.0); Bh[: min(H, len(B))] = B[:H]
                for im, r in enumerate(R.values()):
                    nxt = E9.nastepny(S[:-1], B[:, 0], np.asarray(r(S[:-1], *B.T)))  # z prawdziwego stanu: błąd jednego ruchu
                    e1[im, : len(B)] = np.stack(blad_stanu(nxt, S[1:]), -1)
                    st = np.array(S[:1])
                    for t in range(len(B)):  # bez nowych obserwacji: model liczy dalej z własnego przewidywania
                        st = E9.nastepny(st, B[t : t + 1, 0], np.asarray(r(st, *B[t : t + 1].T)))
                        en[im, t] = np.concatenate(blad_stanu(st, S[t + 1 : t + 2]))
                    jm = float(P.ocen_sekwencje(r, w, cel, s0, Bh[None, : min(H, len(B))])[0])
                    Jm.append(jm); narm.append(jm >= P.KARA)
                for k, v in zip(W, (zr, rodz, nd, jt, nar, ok, Jm, narm, e1, en)):
                    W[k].append(v)
            # rozpoznanie świata: błąd na pierwszych losowych ruchach po dołożeniu 4 własnych wybranych pchnięć albo 4 losowych
            los = [q[2] for q in pula if q[0] == "los"]
            SX, BX, YX = np.array([q[0][0] for q in los[1:]]), np.array([q[1][0] for q in los[1:]]), np.array([q[0][1] for q in los[1:]])
            w_ = []
            for m, r in R.items():
                o = []
                for (S, B, *_) in (None,) * 5, wlasne[m], los[0]:
                    r.reset()
                    if m not in ("H", "K0"):
                        for x, y in zip(DX, DY):
                            r.obserwuj(x, y)
                        for t in range(min(H, len(B)) if B is not None else 0):
                            r.obserwuj(E9.cechy(S[t], *B[t], P.SYM), E9.skutek(S[t], S[t + 1], B[t, 0], P.SYM))
                    o.append([float(v.mean()) for v in blad_stanu(E9.nastepny(SX, BX[:, 0], np.asarray(r(SX, *BX.T))), YX)])
                w_.append(o)
            W["c"].append(w_)
    WY.mkdir(parents=True, exist_ok=True)
    T.zapisz_npz(f, **{k: np.array(v) for k, v in W.items()})
    return f.name


# ---------------------------------------------------------------- planista z prawdziwą dynamiką
def planuj_sym(w2, cel, s0, rng, n=48):
    """Ten sam algorytm planisty, ale każda sekwencja przeliczona w symulatorze; bez modelu nauczonego. 48 sekwencji na rundę zamiast 512 (koszt)."""
    oc = lambda A: np.array([wykonaj(w2, cel, s0, q)[2] for q in A])
    A = P.losowe(rng, (n, H)); A[:, 0] = P._osiagalne(w2, s0, rng, n)
    J, el = oc(A), n // 6
    for r in range(P.ITER - 1):
        e = np.argsort(J)[:el]
        B = A[e[rng.integers(el, size=n - el)]] + rng.normal(size=(n - el, H, 3)) * np.array([0.5, 0.008, 0.015]) / (r + 1)
        B[..., 0] = (B[..., 0] + np.pi) % (2 * np.pi) - np.pi
        B[..., 1], B[..., 2] = np.clip(B[..., 1], *E9.S), np.clip(B[..., 2], *E9.D)
        A, J = np.concatenate([A[e], B]), np.concatenate([J[e], oc(B)])
    return A, J


def prawda(a):
    sc, seed = a
    f = WY / f"p_{sc[:2]}_s{seed}.json"
    if f.exists():
        return f.name
    t0, (d, zm), R = time.time(), wczytaj(sc, seed), []
    for j, u in swiaty(sc, seed, zm):
        if j >= SW:
            break
        for arm in (*PR16, "SYMULATOR"):
            if arm == "SYMULATOR" and j:
                continue
            w, kl = G.swiat(u, 970_000_000 + 1000 * seed + 10 * int(sc[1]) + j)
            w2, _ = G.swiat(u, 990_000_000 + 1000 * seed + 10 * int(sc[1]) + j)
            rob = uczen(d, arm if arm != "SYMULATOR" else "H", u, zm)
            for iz, zad in enumerate(P.ZADANIA):
                s_ = [seed, 226, int(sc[1]), j, iz, 0]  # te same ziarna co próba nr 0 w E21_zadania.py
                cel = Z.zadanie(zad, np.random.default_rng(s_), kl.half)
                rob.reset()
                w.rng = np.random.default_rng([*s_, 1])
                if arm not in ("K0", "H", "SYMULATOR"):
                    for x, y in zip(*T.sesja(w, kl, np.random.default_rng([*s_, 2]), Z1.K_DIAG)[:2]):
                        rob.obserwuj(x, y)
                w.rng = np.random.default_rng([*s_, 3])
                if arm == "SYMULATOR":
                    stare, P.planuj = P.planuj, lambda model, w_, cel_, st, rng, H_: planuj_sym(w2, cel_, st, rng)
                    try:
                        wy = P.proba("SYM", rob, w, cel, np.random.default_rng([*s_, 4]), H)
                    finally:
                        P.planuj = stare
                else:
                    wy = P.proba("PRAWDA", rob, w, cel, np.random.default_rng([*s_, 4]), H, w2)
                R.append(dict(arm=arm, swiat=j, zadanie=zad, **wy))
    WY.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(dict(seed=seed, scenariusz=sc, wyniki=R, czas_s=time.time() - t0))); os.replace(str(f) + ".tmp", f)
    return f.name


# ---------------------------------------------------------------- koszt
def pamiec():
    """Koszt jednej nauki (przy n przeżytych pchnięciach) i całego utrzymania: model główny, dwaj kandydaci, zakłady. Czas procesora, szczyt pamięci numpy i bajty tablic, które trzeba trzymać."""
    import tracemalloc
    o = {}
    wazne = ("C", "al", "H", "r", "seg")

    def bajty(m):
        s = 0
        for k in wazne:
            v = getattr(m, k, None)
            s += v.nbytes if isinstance(v, np.ndarray) else sum(sum(x.nbytes for x in q if isinstance(x, np.ndarray)) + 16 for q in v) if isinstance(v, list) else 0
        return s
    for sc, n in (("S3 dwie", 1000), ("S4 cztery", 1000), ("S3 dwie", 4000)):
        X, Y, *_ = G.zycie(sc, 480, n)
        t0 = time.process_time(); Pz = G.Przeszlosc(X, Y); cz = time.process_time() - t0
        wsp = dict(jadro_s=cz, K_i_A_bajty=Pz.K.nbytes + Pz.A.nbytes, dane_bajty=Pz.X.nbytes + Pz.Y.nbytes + Pz.F.nbytes)
        pol, q = G.Przeszlosc(X[: n - 50], Y[: n - 50]), {}
        for nm in ("K0", "K1", "K2", "K3", "K4", "K6", "CREATE"):
            m = G.Tworca() if nm == "CREATE" else G.Osie(int(nm[1]))
            m.ucz(pol)
            tracemalloc.start(); t0 = time.process_time()
            m.ucz(Pz)
            t = time.process_time() - t0; szczyt = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
            cz = [m] if nm != "CREATE" else [m.mod] + [k[0] for k in m.kand]
            q[nm] = dict(nauka_s=t, szczyt_MB=szczyt / 1e6, modele=len(cz), osie=[c.K for c in cz], trzymane_MB=sum(map(bajty, cz)) / 1e6, do_dzialania_MB=(cz[0].C.nbytes + cz[0].al.nbytes + Pz.X.nbytes) / 1e6)
            if nm == "CREATE":  # ile kosztuje samo testowanie: przewidywania trzech modeli i zakłady dla 50 pchnięć, wobec jednego modelu
                t0 = time.process_time(); m.przezyj(n, X[-50:], Y[-50:], 1.0); q[nm]["test_50_s"] = time.process_time() - t0
                t0 = time.process_time(); m.mod.na_biezaco(X[-50:], Y[-50:]); q[nm]["jeden_model_50_s"] = time.process_time() - t0
        o[f"{sc.split()[0]}_{n}"] = dict(wspolne=wsp, uczniowie=q)
        print(sc, n, json.dumps(o[f"{sc.split()[0]}_{n}"], ensure_ascii=False), flush=True)
    WY.mkdir(parents=True, exist_ok=True)
    (WY / "pamiec.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["decyzje", "prawda", "pamiec"])
    ap.add_argument("--ziarna", default="480-503"); ap.add_argument("-P", type=int, default=2)
    a = ap.parse_args()
    if a.co == "pamiec":
        pamiec(); sys.exit()
    z0, z1 = map(int, a.ziarna.split("-"))
    L, t0 = [(sc, s) for s in range(z0, z1 + 1) for sc in G.SCEN if sc[:2] in ("S3", "S4")], time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered({"decyzje": decyzje, "prawda": prawda}[a.co], L), 1):
            print(f"{time.strftime('%H:%M:%S')} E21 {a.co} {i}/{len(L)} {f}, {time.time() - t0:.0f} s", flush=True)
