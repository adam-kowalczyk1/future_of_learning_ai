"""E16 (tylko symulacja, 0 USD): czy sieć nauczyła się SAMA wybierać doświadczenia, dzięki którym szybciej adaptuje się w nieznanym świecie pchania klocka?
Plan: plans/E16.json, prerejestracja: PREREG.md (Iteracja 109). Świat, model w przód (5 sieci), ocena i faza 1 jak w E15 (scripts/E15.py).
Ramiona adaptacji po zmianie świata (300 pchnięć, ten sam model bazowy K0 po 2000 pchnięć dzieciństwa dla K0, K0los, E16-0, E16-1):
  K0 — losowy cel, pchnięcie o najmniejszym przewidywanym koszcie (E15); K0los — pchnięcia losowe; K1, K3 — jak w E15 (inne dzieciństwo: model bazowy K1 / K3);
  E16-0 — STROJONA stała reguła: wynik = liniowa kombinacja czterech cech kandydatów (niezgoda zespołu, szum, nowość, koszt do celu) + ε, wagi z przeszukania losowego na światach walidacyjnych;
  E16-1 — UCZONA ocena wartości doświadczenia: mała sieć przewiduje, o ile spadnie błąd modelu na zbiorze sondy po nauce z danego pchnięcia (etykieta z własnych skutków, bez ekspertów i bez parametrów
          świata); uczona na światach treningowych w kilku rundach, w teście wybiera pchnięcie o największej przewidywanej wartości (ε = 0,1).
Światy: treningowe (rodziny tarcie, masa, rozmiar, stół ≤ 7°), walidacyjne (te same rodziny, inne losowania; strojenie E16-0 i wybór rundy E16-1), testowe (wartości spoza zakresu: tarcie ×2, rozmiar ×1,3, stół 10°;
nowe rodzaje: inny klocek, napęd, środek masy — nigdy w treningu).
  python scripts/E16.py baza | trening | strojenie | jednostka --body KW --seed 100 --tag pilot | pilot"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import E15  # noqa: E402

E9, STOL = E15.E9, E15.STOL
OUT, SK = Path(os.environ.get("E16_OUT", "logs/E16")), E9.SK
BAZA = Path("logs/E16/baza")
CO_UCZ, KROKI_AD, F_NOWE = E15.CO_UCZ, E15.KROKI_AD, E15.F_NOWE
N_AD, OCENY = 300, (0, 50, 100, 200, 300)
D_WEJ = 18
# dopisek 2 do Iteracji 109: zakresy zmienione po skanie światów treningowych (skan_tr.json) — poprzednie (tarcie 0,4–1,6, masa 0,5–2, rozmiar 0,8–1,2, stół 2–7°) prawie nie wymagały nauki
RODZ_TR = dict(tarcie=[(0.2, 0.4), (1.6, 1.8)], masa=[(4.0, 8.0)], rozmiar=[(0.6, 0.8)], stol=[(4.0, 8.0)])
USTAW = dict(swiaty_tr=48, rundy=3, ep_vnet=60, konfig=24, swiaty_wal=8, sonda=30)  # duże; pilot nadpisuje
PILOT = dict(swiaty_tr=16, rundy=2, ep_vnet=20, konfig=4, swiaty_wal=4, sonda=20)


# ---------------------------------------------------------------- światy
def spec(r, v, os_="x"):
    return dict(tarcie=[dict(przyczyna="tarcie", mnoznik=v)], masa=[dict(przyczyna="masa", mnoznik=v)], rozmiar=[dict(przyczyna="rozmiar", mnoznik=v)],
                stol=[dict(przyczyna="stol", deg=v, os=os_)], naped=[dict(przyczyna="naped", droga=v)], srodek=[dict(przyczyna="srodek", mm=[v, 0.0])])[r]


def swiat_los(rola, seed, i):
    """Deterministyczny świat treningowy / walidacyjny: rodzina cyklicznie (i mod 4), wartość z RODZ_TR; rejestrowany w E15.ZMIANY."""
    rng = np.random.default_rng([ord(rola[0]), int(seed), int(i), 16])
    r = list(RODZ_TR)[i % 4]
    zk = RODZ_TR[r][(i // 4) % len(RODZ_TR[r])]
    v = float(rng.uniform(*zk))
    os_ = ("x", "y")[int(rng.integers(2))]
    if r == "stol":
        v *= float(rng.choice([-1, 1]))
    nm = f"{rola}_{r}_{seed}_{i}"
    E15.ZMIANY[nm] = spec(r, v, os_)
    return nm


def swiaty_testowe():
    """Sześć światów testowych: trzy z wartością spoza zakresu treningu (ta sama rodzina) i trzy nowego rodzaju; wielkości nowych z logs/E16/swiaty_testowe.json (skan, przed biegiem)."""
    f = OUT / "swiaty_testowe.json"
    nw = json.loads(f.read_text()) if f.exists() else dict(naped=0.8, srodek=15.0)
    E15.ZMIANY.update(t_tarcie=spec("tarcie", 2.0), t_rozmiar=spec("rozmiar", 1.3), t_stol=spec("stol", 10.0, "x"), t_naped=spec("naped", nw["naped"]), t_srodek=spec("srodek", nw["srodek"]))
    return [("t_tarcie", "poza_zakresem"), ("t_rozmiar", "poza_zakresem"), ("t_stol", "poza_zakresem"), ("klocek", "nowy"), ("t_naped", "nowy"), ("t_srodek", "nowy")]


def baza_przygotuj(body, seed):
    """Tylko zapis modelu bazowego na dysk (nie zwraca modelu — obiektów E9 nie da się przesłać między procesami)."""
    torch.set_num_threads(1)
    baza(body, seed)


def baza(body, seed, arm="K0"):
    """Model po fazie 1 (2000 pchnięć dzieciństwa): ziarna testowe 0–11 z E15 (te same pliki), pozostałe liczone tu."""
    f = E15.OUT / "main" / f"f1_{arm}_{body}_s{seed}.pt" if seed < 12 else BAZA / f"f1_{arm}_{body}_s{seed}.pt"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        M, h, _ = E15.faza1(arm, body, seed)
        E15.zapisz_model(M, h, f)
    return E15.wczytaj_model(f, seed, E15.lr_body(body))[0]


# ---------------------------------------------------------------- cechy kandydatów, sonda
def sonda(w, k, rng, n):
    """Zbiór sondy: n własnych pchnięć z losowych stanów (cechy, skutek); służy tylko do etykiet w treningu E16-1 (jest doświadczeniem i jest liczony do kosztu)."""
    X, Y = [], []
    for _ in range(n):
        w.reset()
        st = w.obs()
        c = E9.kandydaci(w, st, rng)
        if c is None:
            continue
        phi, sg, d = c
        r = w.pchnij(phi[0], sg[0], d[0], przed=st)
        if r["wykonane"]:
            X.append(E9.cechy(st, phi[0], sg[0], d[0], k.sym))
            Y.append(E9.skutek(st, r["po"], phi[0], k.sym))
    w.reset()
    return np.array(X), np.array(Y)


def blad_sondy(M, X, Y):
    return float(np.minimum((((M(X)[0] - Y) / SK) ** 2).sum(1), 50.0).mean())


def bledy_sondy(M, X, Y):
    return np.minimum((((M(X)[0] - Y) / SK) ** 2).sum(1), 50.0)


def wiersze(F, mu, U, V, koszt, nov, ctx):
    return np.column_stack([F, mu / SK, np.log(U + 1e-6), np.log(V + 1e-6), np.log1p(koszt), np.log1p(10 * nov), np.tile(ctx, (len(F), 1))])  # 8+3+2+1+1+3 = 18


def z(x):
    return (x - x.mean()) / (x.std() + 1e-9)


class Pol:
    """Polityka wyboru pchnięcia z pełnymi cechami kandydatów (do E16-0, E16-1 i do zbierania danych treningowych): los, cel, e160 (stała strojona), e161 (uczona wartość)."""

    def __init__(s, M, k, w, rng, regula, par=None, vnet=None, eps=0.0):
        s.M, s.k, s.sym, s.w, s.rng, s.regula, s.par, s.vnet, s.eps = M, k, k.sym, w, rng, regula, par, vnet, eps
        s.cwicz = E15.Cwicz(M, k, w, rng, "cel")
        s.cel, s.n_cel, s.err, s.rec, s.t = None, 0, [], [], 0

    def _nowosc(s, F):
        Xd = np.asarray(s.M.X)
        d2 = (F ** 2).sum(1)[:, None] - 2 * F @ Xd.T + (Xd ** 2).sum(1)[None]
        return np.sqrt(np.maximum(d2.min(1), 0.0))

    def krok(s):
        w, M, sym, rng = s.w, s.M, s.sym, s.rng
        st = w.obs()
        c = E9.kandydaci(w, st, rng)
        if c is None:
            w.reset(); s.cel = None
            return None
        phi, sg, d = c
        F = E9.cechy(st, phi, sg, d, sym)
        mu, U, V = M(F)
        if s.cel is None:
            s.cwicz.cel = None
            s.cwicz._nowy_cel()
            s.cel, s.n_cel = s.cwicz.cel, 0
        pk, ak = E9.koszt(E9.nastepny(st, phi, mu), s.cel, sym)
        koszt = pk + ak
        e = s.err
        ctx = np.array([np.log1p(np.mean(e[-10:])) if e else 0.0, np.log1p(np.mean(e[-5:])) - np.log1p(np.mean(e[-10:-5])) if len(e) >= 10 else 0.0, s.t / N_AD])
        X = wiersze(F, mu, U, V, koszt, s._nowosc(F), ctx)
        if s.regula == "los":
            i = 0
        elif s.regula == "cel":
            i = int(np.argmin(koszt))
        elif s.regula == "e160":
            p = s.par["w"]
            i = int(np.argmax(p[0] * z(X[:, 11]) + p[1] * z(X[:, 12]) + p[2] * z(X[:, 14]) - p[3] * z(X[:, 13])))  # kolumny: 11 logU, 12 logV, 13 log1p koszt, 14 log1p nowość
        elif s.regula == "maxU":  # reguły tylko do diagnostyki E16-1b (generowanie kandydatów)
            i = int(np.argmax(U))
        elif s.regula == "minU":
            i = int(np.argmin(U))
        elif s.regula == "maxV":
            i = int(np.argmax(V))
        elif s.regula == "maxnov":
            i = int(np.argmax(X[:, 14]))
        else:
            i = int(np.argmax(s.vnet(X)))
        if s.regula in ("e160", "e161") and rng.random() < s.eps or (s.regula == "cel" and s.eps and rng.random() < s.eps):
            i = int(rng.integers(len(phi)))
        r = w.pchnij(phi[i], sg[i], d[i], przed=st)
        s.t += 1
        wyn = None
        if r["wykonane"]:
            y = E9.skutek(st, r["po"], phi[i], sym)
            wyn = (F[i], y)
            s.err.append(float(min(((mu[i] - y) / SK) ** 2 @ np.ones(3), 50.0)))
            s.rec.append(X[i].copy())
            s.n_cel += 1
            pk, ak = E9.koszt(r["po"], s.cel, sym)
            if E9.blisko(pk, ak, E9.KRYTERIA[-1]) or s.n_cel == E9.LP_NA_CEL or r["poza"]:
                s.cel = None
        if r["poza"]:
            w.reset(); s.cel = None
        return wyn


class Wartosc:
    """Uczona ocena wartości doświadczenia: MLP 18→64→64→1 z normalizacją wejścia i etykiety."""

    def __init__(s, mx=None, sx=None, net=None):
        s.mx, s.sx, s.net = mx, sx, net

    def __call__(s, X):
        with torch.no_grad():
            return s.net(torch.tensor((X - s.mx) / s.sx, dtype=torch.float32))[:, 0].numpy()

    def zapisz(s, f):
        torch.save(dict(mx=s.mx, sx=s.sx, st=s.net.state_dict()), f)

    @staticmethod
    def wczytaj(f):
        z_ = torch.load(f, weights_only=False)
        net = torch.nn.Sequential(torch.nn.Linear(D_WEJ, 64), torch.nn.Tanh(), torch.nn.Linear(64, 64), torch.nn.Tanh(), torch.nn.Linear(64, 1))
        net.load_state_dict(z_["st"])
        return Wartosc(z_["mx"], z_["sx"], net)


WARIANTY_ETYKIET = ("blok", "blok4", "lokalna", "lokalna4")


def lad(f):
    """Wczytuje plik epizodu do pamięci i zamyka go (NpzFile trzyma deskryptor — przy setkach plików kończą się otwarte pliki)."""
    with np.load(f) as z:
        return {k: z[k] for k in z.files}


def etykiety(d, wariant):
    """Etykiety z surowych składników epizodu: E[b, sonda] = błąd sondy po b blokach nauki, nn = 5 najbliższych sond dla każdego pchnięcia. Wszystkie warianty dzielone przez błąd początkowy
    i standaryzowane w epizodzie. blok: globalny spadek błędu w bloku; blok4: średnia z 4 kolejnych bloków; lokalna: spadek błędu na sondach sąsiednich pchnięcia po jego bloku; lokalna4: po 4 blokach."""
    E, nn, X = d["E"], d["nn"], d["X"]
    if wariant == "niespodzianka":  # etykieta pomocnicza (wtórne ramię E16-1s): niespodzianka modelu na pchnięciu przed nauką z niego
        y = np.log1p(d["S"])
        return (y - y.mean()) / (y.std() + 1e-9)
    nb, e0 = len(E) - 1, float(E[0].mean()) + 1e-6
    b = d["blk"]
    glob = (E[:-1].mean(1) - E[1:].mean(1)) / e0
    if wariant == "blok":
        y = glob[b]
    elif wariant == "blok4":
        y = np.array([glob[i:i + 4].mean() for i in range(nb)])[b]
    else:
        h = 1 if wariant == "lokalna" else 4
        y = np.array([(E[bb][nn[k]].mean() - E[min(bb + h, nb)][nn[k]].mean()) / e0 for k, bb in enumerate(b)])
    return (y - y.mean()) / (y.std() + 1e-9)


def r2_ridge(X, y, g, lam=10.0):
    """R² regresji grzbietowej, walidacja krzyżowa po epizodach (leave-one-episode-out)."""
    num = den = 0.0
    for u in np.unique(g):
        te = g == u
        mx, sx = X[~te].mean(0), X[~te].std(0) + 1e-6
        A, B = (X[~te] - mx) / sx, (X[te] - mx) / sx
        w = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ (y[~te] - y[~te].mean()))
        p = B @ w + y[~te].mean()
        num += ((y[te] - p) ** 2).sum(); den += ((y[te] - y[~te].mean()) ** 2).sum()
    return 1 - num / (den + 1e-9)


def trenuj_wartosc(X, y, grupy, ep, seed=0):
    """Regresja etykiety (poprawa błędu sondy w bloku) na cechach wybranego pchnięcia; zbiór walidacyjny = 20% epizodów. Zwraca (Wartosc, R² na walidacji)."""
    rng = np.random.default_rng(seed)
    ug = np.unique(grupy)
    val = set(rng.choice(ug, max(1, len(ug) // 5), replace=False).tolist())
    mv = np.array([g in val for g in grupy])
    mx, sx = X[~mv].mean(0), X[~mv].std(0) + 1e-6
    my, sy = y[~mv].mean(), y[~mv].std() + 1e-9
    Xt, yt = torch.tensor((X - mx) / sx, dtype=torch.float32), torch.tensor((y - my) / sy, dtype=torch.float32)
    torch.manual_seed(seed)
    net = torch.nn.Sequential(torch.nn.Linear(D_WEJ, 64), torch.nn.Tanh(), torch.nn.Linear(64, 64), torch.nn.Tanh(), torch.nn.Linear(64, 1))
    opt = torch.optim.Adam(net.parameters(), lr=2e-3, weight_decay=1e-4)
    idx = np.flatnonzero(~mv)
    for _ in range(ep):
        rng.shuffle(idx)
        for a in range(0, len(idx), 512):
            b = idx[a:a + 512]
            loss = ((net(Xt[b])[:, 0] - yt[b]) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        p = net(Xt[mv])[:, 0].numpy()
    r2 = 1 - float(((p - yt[mv].numpy()) ** 2).sum() / (((yt[mv].numpy() - yt[mv].numpy().mean()) ** 2).sum() + 1e-9))
    return Wartosc(mx, sx, net), r2


# ---------------------------------------------------------------- adaptacja w świecie po zmianie
def adaptuj(M, body, seed, zm, regula, idx, n=N_AD, oceny=OCENY, stare=True, par=None, vnet=None, eps=0.0, sonda_n=0, hist=None, lr_scale=1.0, kroki=None, f=F_NOWE, stare_t=None, sondy17=None, t_bl=OCENY):
    """n pchnięć w świecie po zmianie. regula: K0 (cel), K0los, K3 (cel; model bazowy K3), albo Pol: los, cel, e160, e161. Zwraca (wynik, model, próbki etykiet)."""
    t0 = time.time()
    w, k = E15.swiat(body, seed, zm, 7000 + 10 * seed + idx)
    rng = np.random.default_rng([seed, idx, 93])
    M.od = len(M.X)
    kroki = KROKI_AD if kroki is None else kroki  # E17-0: tempo (lr_scale), liczba kroków, udział nowych danych (f); domyślnie jak E16
    if lr_scale != 1.0:
        for g in M.opt.param_groups:
            g["lr"] *= lr_scale
    bl, Ubl, Nupd, Dw = {}, {}, {}, {}
    th0 = [p_.detach().clone() for p_ in M.Z.parameters()] if sondy17 is not None else None
    if regula in ("K0", "K1", "K3"):
        pol = E15.Cwicz(M, k, w, rng, "cel", hist)
    elif regula == "K0los":
        pol = E15.Cwicz(M, k, w, rng, "los", hist)
    else:
        pol = Pol(M, k, w, rng, regula, par, vnet, eps)
    Xs = Ys = None
    if sonda_n:
        Xs, Ys = sonda(w, k, np.random.default_rng([seed, idx, 94]), sonda_n)
        e0 = blad_sondy(M, Xs, Ys)
    krzywa, stary, prob, n_ucz = {}, {}, [], 0
    if sonda_n:
        Ebl, i0, Slist = [bledy_sondy(M, Xs, Ys)], 0, []
    for t in range(n + 1):
        if t in oceny:
            krzywa[str(t)] = E15.ocena(M, body, seed, zm, t)
            if stare and t in (stare_t if stare_t is not None else (0, n)):
                stary[str(t)] = E15.ocena(M, body, seed, None, 1000 + t)
        if sondy17 is not None and t in t_bl:
            bl[str(t)] = {k_: blad_sondy(M, *v) for k_, v in sondy17.items()}
            Ubl[str(t)] = float(M(sondy17["nowy"][0])[1].mean())
            Nupd[str(t)] = n_ucz  # liczba kroków optymalizatora do tej chwili (interakcje = t)
            Dw[str(t)] = float(torch.sqrt(sum(((p_.detach() - q_) ** 2).sum() for p_, q_ in zip(M.Z.parameters(), th0))))
        if t == n:
            break
        wyn = pol.krok()
        if wyn is not None:
            M.dodaj(*wyn)
        if (t + 1) % CO_UCZ == 0 and len(M.X) > M.od and kroki > 0:
            M.ucz_mix(kroki, f)
            n_ucz += kroki
            if sonda_n and isinstance(pol, Pol):
                Ebl.append(bledy_sondy(M, Xs, Ys))
                for x in pol.rec[i0:]:  # pchnięcia tego bloku; 5 najbliższych sond (w przestrzeni cech pchnięcia) — etykieta lokalna
                    prob.append((x, np.argsort(((Xs - x[:8]) ** 2).sum(1))[:5], len(Ebl) - 2))
                Slist += pol.err[i0:]
                i0 = len(pol.rec)
    wyn = dict(krzywa=krzywa, stary=stary, kroki_uczenia=n_ucz, pchniecia=n + sonda_n, czas_s=time.time() - t0)
    if sondy17 is not None:
        wyn.update(bl=bl, U=Ubl, nupd=Nupd, dw=Dw)
    if sonda_n:
        wyn.update(e0=e0, e_koniec=blad_sondy(M, Xs, Ys), E=np.array(Ebl), S=np.array(Slist), nn=np.array([p[1] for p in prob]) if prob else np.zeros((0, 5), int), blk=np.array([p[2] for p in prob], int))
        prob = [p[0] for p in prob]
    return wyn, M, prob


def zamrozony(M, body, seed, zm):
    """Kontrola: wagi zamrożone po zmianie świata — ten sam model oceniany tak samo jak ramiona uczące (t = 300 ten sam szum testu) i na świecie sprzed zmiany."""
    return dict(sukces_300=E15.ocena(M, body, seed, zm, N_AD)["sukces"], sukces_0=E15.ocena(M, body, seed, zm, 0)["sukces"], stary_300=E15.ocena(M, body, seed, None, 1000 + N_AD)["sukces"],
                stary_0=E15.ocena(M, body, seed, None, 1000)["sukces"])


# ---------------------------------------------------------------- trening E16-1 i strojenie E16-0 (Pool)
def _tr(a):
    body, seed, i, runda, vf, regula, eps, sondan, ust = a
    torch.set_num_threads(1)
    f = OUT / "trening" / body / f"r{runda}_s{seed}_i{i}.npz"
    if f.exists():
        return str(f)
    zm = swiat_los("tr", seed, i)
    vnet = Wartosc.wczytaj(vf) if vf else None
    r, M, prob = adaptuj(baza(body, seed), body, seed, zm, regula, 20 + i, oceny=(), stare=False, vnet=vnet, eps=eps, sonda_n=sondan)
    f.parent.mkdir(parents=True, exist_ok=True)
    X = np.array(prob) if prob else np.zeros((0, D_WEJ))
    np.savez_compressed(str(f) + ".tmp.npz", X=X, S=r["S"], E=r["E"], nn=r["nn"], blk=r["blk"], meta=json.dumps(dict(zm=zm, regula=regula, eps=eps, e0=r["e0"], e_koniec=r["e_koniec"], czas=r["czas_s"], pchniecia=r["pchniecia"])))
    os.replace(str(f) + ".tmp.npz", f)
    return str(f)


def trening(body, ust, P_=10):
    """Rundy uczenia wartości: runda 0 — pchnięcia losowe i „cel” (dane bez wpływu sieci), potem polityka uczona (ε 0,3, 0,2, …) na świeżych światach; po każdej rundzie sieć uczona na całości danych."""
    nz = ust["swiaty_tr"]
    seeds = list(range(200, 200 + max(2, nz // 4)))
    zad0 = [(s, i) for s in seeds for i in range(4)][:nz]
    bazy = [(body, s) for s in seeds]
    with Pool(min(P_, len(bazy))) as p:
        p.starmap(baza_przygotuj, bazy)
    log = []
    vf, wariant = None, None
    for runda in range(ust["rundy"]):
        a = [(body, s, i + 100 * runda, runda, str(vf) if vf else None, ("los", "cel")[(s + i) % 2] if runda == 0 else "e161", 0.0 if runda == 0 else max(0.1, 0.4 - 0.1 * runda), ust["sonda"], ust) for s, i in zad0]
        with Pool(P_) as p:
            pliki = p.map(_tr, a)
        dane = [(fz.name, lad(fz)) for r in range(runda + 1) for fz in sorted((OUT / "trening" / body).glob(f"r{r}_*.npz"))]
        if runda == 0:  # wariant etykiety wybrany RAZ, po rundzie 0, po walidacyjnym R² regresji grzbietowej (walidacja krzyżowa po epizodach) na danych treningowych
            g0 = np.concatenate([[n] * len(d["X"]) for n, d in dane])
            X0 = np.concatenate([d["X"] for _, d in dane])
            r2w = {w_: float(r2_ridge(X0, np.concatenate([etykiety(d, w_) for _, d in dane]), g0)) for w_ in WARIANTY_ETYKIET}
            wariant = max(r2w, key=r2w.get)
            (OUT / "trening" / body / "wariant_etykiety.json").write_text(json.dumps(dict(r2_ridge=r2w, wybor=wariant), indent=1))
            print(body, "wariant etykiety:", wariant, {k: round(v_, 4) for k, v_ in r2w.items()}, flush=True)
        X = np.concatenate([d["X"] for _, d in dane])
        y = np.concatenate([etykiety(d, wariant) for _, d in dane])
        g = np.concatenate([[n] * len(d["X"]) for n, d in dane])
        v, r2 = trenuj_wartosc(X, y, g, ust["ep_vnet"], seed=runda)
        vf = OUT / "trening" / body / f"vnet_r{runda}.pt"
        v.zapisz(vf)
        meta = [json.loads(str(lad(f_)["meta"])) for f_ in pliki]
        popr = float(np.mean([(m["e0"] - m["e_koniec"]) / (m["e0"] + 1e-6) for m in meta]))
        log.append(dict(runda=runda, probek=int(len(y)), r2_walidacja=r2, srednia_poprawa_bledu_sondy=popr, regula=meta[0]["regula"]))
        print(body, log[-1], flush=True)
        (OUT / "trening" / body / "log.json").write_text(json.dumps(log, indent=1))
    dane = [(fz.name, lad(fz)) for r in range(ust["rundy"]) for fz in sorted((OUT / "trening" / body).glob(f"r{r}_*.npz"))]
    X = np.concatenate([d["X"] for _, d in dane])
    y = np.concatenate([etykiety(d, "niespodzianka") for _, d in dane])
    g = np.concatenate([[n] * len(d["X"]) for n, d in dane])
    v, r2 = trenuj_wartosc(X, y, g, ust["ep_vnet"], seed=99)
    v.zapisz(OUT / "trening" / body / "vnet_S.pt")
    print(body, "sieć niespodzianki (wtórna): R² walidacji", round(r2, 4), "| R² ridge", round(float(r2_ridge(X, y, g)), 4), flush=True)
    log.append(dict(niespodzianka_r2=r2))
    (OUT / "trening" / body / "log.json").write_text(json.dumps(log, indent=1))
    return log


def _wal(a):
    body, vs, i, ci, par, ust = a
    torch.set_num_threads(1)
    f = OUT / "strojenie" / body / f"c{ci}_s{vs}_i{i}.json"
    if f.exists():
        return json.loads(f.read_text())
    zm = swiat_los("wal", vs, i)
    r, M, _ = adaptuj(baza(body, vs), body, vs, zm, "e160", 40 + i, oceny=(0, N_AD), stare=False, par=par, eps=par["eps"])
    out = dict(ci=ci, vs=vs, i=i, zm=zm, s0=r["krzywa"]["0"]["sukces"], s300=r["krzywa"][str(N_AD)]["sukces"], czas=r["czas_s"], par=par)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out))
    return out


def strojenie(body, ust, P_=10):
    """E16-0: przeszukanie losowe wag czterech cech i ε na światach walidacyjnych; konfiguracja 0 = czysty koszt (jak K0 bez szumu), konfiguracja 1 = czysta niezgoda; wybór po średnim sukcesie przy 300."""
    rng = np.random.default_rng(16)
    konf = [dict(w=[0, 0, 0, 1.0], eps=0.0), dict(w=[1.0, 0, 0, 0], eps=0.0)] + [dict(w=[float(x) for x in rng.uniform(-1, 1, 4)], eps=float(rng.choice([0.0, 0.1, 0.2, 0.3]))) for _ in range(ust["konfig"] - 2)]
    vs_ = [300 + j for j in range(max(1, ust["swiaty_wal"] // 4))]
    zad = [(body, vs, i, ci, c, ust) for ci, c in enumerate(konf) for vs in vs_ for i in range(4)]
    with Pool(min(P_, len(vs_))) as p:
        p.starmap(baza_przygotuj, [(body, vs) for vs in vs_])
    with Pool(P_) as p:
        wyn = p.map(_wal, zad)
    sr = {ci: float(np.mean([w["s300"] for w in wyn if w["ci"] == ci])) for ci in range(len(konf))}
    naj = max(sr, key=sr.get)
    out = dict(konfiguracje=konf, srednie_s300=sr, wybor=naj, najlepsza=konf[naj], pchniecia=len(zad) * N_AD, czas_s=float(sum(w["czas"] for w in wyn)))
    (OUT / "strojenie" / body / "wynik.json").write_text(json.dumps(out, indent=1))
    print(body, "strojenie: wybór", naj, konf[naj], "s300", round(sr[naj], 3), "| czysty koszt", round(sr[0], 3), "| czysta niezgoda", round(sr[1], 3), flush=True)
    return out


def _walv(a):
    body, vs, i, vf, ust = a
    torch.set_num_threads(1)
    f = OUT / "strojenie" / body / f"v_{Path(vf).stem}_s{vs}_i{i}.json"
    if f.exists():
        return json.loads(f.read_text())
    zm = swiat_los("wal", vs, i)
    r, M, _ = adaptuj(baza(body, vs), body, vs, zm, "e161", 40 + i, oceny=(0, N_AD), stare=False, vnet=Wartosc.wczytaj(vf), eps=0.1)
    out = dict(vf=str(vf), vs=vs, i=i, s300=r["krzywa"][str(N_AD)]["sukces"], s0=r["krzywa"]["0"]["sukces"])
    f.write_text(json.dumps(out))
    return out


def walidacja_vnet(body, ust, P_=10):
    """E16-1: ten sam budżet wyboru co E16-0 — każda runda sieci wartości oceniana na tych samych światach walidacyjnych (ε = 0,1); do testu idzie runda o największym średnim sukcesie przy 300."""
    vs_ = [300 + j for j in range(max(1, ust["swiaty_wal"] // 4))]
    vfs = sorted((OUT / "trening" / body).glob("vnet_r[0-9].pt"))
    with Pool(P_) as p:
        wyn = p.map(_walv, [(body, vs, i, vf, ust) for vf in vfs for vs in vs_ for i in range(4)])
    sr = {str(vf.name): float(np.mean([w["s300"] for w in wyn if w["vf"] == str(vf)])) for vf in vfs}
    naj = max(sr, key=sr.get)
    out = dict(srednie_s300=sr, wybor=naj, pchniecia=len(wyn) * N_AD)
    (OUT / "strojenie" / body / "wynik_vnet.json").write_text(json.dumps(out, indent=1))
    print(body, "walidacja sieci wartości:", {k: round(v, 3) for k, v in sr.items()}, "wybór", naj, flush=True)
    return out


# ---------------------------------------------------------------- jednostka testowa
class Jednostka:
    def __init__(s, body, seed, tag):
        s.body, s.seed, s.tag = body, seed, tag
        s.dir = OUT / tag
        s.dir.mkdir(parents=True, exist_ok=True)
        s.plik = s.dir / f"{body}_s{seed}.json"
        s.w = json.loads(s.plik.read_text()) if s.plik.exists() else dict(body=body, seed=seed, tag=tag, skladowe={})

    def zrob(s, klucz, f):
        if klucz not in s.w["skladowe"]:
            t = time.time()
            s.w["skladowe"][klucz] = f()
            s.w["skladowe"][klucz]["s_wall"] = time.time() - t
            s.plik.write_text(json.dumps(s.w))
            print(f"[{s.body} s{s.seed}] {klucz} gotowe {time.time() - t:.0f}s", flush=True)
        return s.w["skladowe"][klucz]


def konfiguracja(body, tag):
    """Wybrana konfiguracja E16-0 i sieć wartości E16-1 dla klocka (ostatnia runda)."""
    d = OUT / "strojenie" / body / "wynik.json"
    st = json.loads(d.read_text())["najlepsza"]
    vd = OUT / "trening" / body
    vf = vd / json.loads((OUT / "strojenie" / body / "wynik_vnet.json").read_text())["wybor"]
    return st, Wartosc.wczytaj(vf), vf.name, Wartosc.wczytaj(vd / "vnet_S.pt")


def jednostka(body, seed, tag, swiaty=None):
    J = Jednostka(body, seed, tag)
    sw = swiaty or swiaty_testowe()
    par, vnet, vname, vnetS = konfiguracja(body, tag)
    J.w["konfig"] = dict(e160=par, vnet=vname)
    for j, (zm, rodzaj) in enumerate(sw):
        for arm in ("K0", "K0los", "K1", "K3", "E160", "E161", "E161s"):
            def licz(arm=arm, zm=zm, j=j, rodzaj=rodzaj):
                baz = baza(body, seed, "K0" if arm not in ("K1", "K3") else arm)
                reg = dict(K0="K0", K0los="K0los", K1="K0", K3="K0", E160="e160", E161="e161", E161s="e161")[arm]
                r, M, _ = adaptuj(baz, body, seed, zm, reg, j, par=par, vnet=vnetS if arm == "E161s" else vnet, eps=par["eps"] if arm == "E160" else 0.1)
                r.update(zmiana=zm, rodzaj=rodzaj)
                return r
            J.zrob(f"{arm}|{zm}", licz)
    for base in ("K0", "K1", "K3"):
        def licz(base=base):
            M = baza(body, seed, base)
            return dict(swiaty={zm: zamrozony(M, body, seed, zm) for zm, _ in sw})
        J.zrob(f"zamrozony|{base}", licz)
    A, B = sw[seed % len(sw)][0], sw[(seed + 3) % len(sw)][0]
    for arm in ("K0", "E160", "E161"):
        def licz(arm=arm):
            reg = dict(K0="K0", E160="e160", E161="e161")[arm]
            M = baza(body, seed)
            ra, M, _ = adaptuj(M, body, seed, A, reg, 10, par=par, vnet=vnet, eps=par["eps"] if arm == "E160" else 0.1)
            rb, M, _ = adaptuj(M, body, seed, B, reg, 11, par=par, vnet=vnet, eps=par["eps"] if arm == "E160" else 0.1)
            return dict(A=A, B=B, krzywa_A=ra["krzywa"], krzywa_B=rb["krzywa"], stary_A=ra["stary"], stary_B=rb["stary"], pchniecia=2 * N_AD, kroki_uczenia=ra["kroki_uczenia"] + rb["kroki_uczenia"])
        J.zrob(f"lancuch|{arm}", licz)
    J.w["koniec"] = time.strftime("%Y-%m-%d %H:%M:%S")
    J.plik.write_text(json.dumps(J.w))
    return J.w


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["trening", "strojenie", "walidacja", "jednostka", "baza"])
    ap.add_argument("--n_sw", type=int, default=6, help="liczba światów testowych (pilot: mniej)")
    ap.add_argument("--body", default="KW")
    ap.add_argument("--seed", type=int, default=100)
    ap.add_argument("--tag", default="pilot")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("-P", type=int, default=10)
    a = ap.parse_args()
    ust = PILOT if a.pilot else USTAW
    if a.etap == "trening":
        trening(a.body, ust, a.P)
    elif a.etap == "strojenie":
        strojenie(a.body, ust, a.P)
    elif a.etap == "walidacja":
        walidacja_vnet(a.body, ust, a.P)
    elif a.etap == "baza":
        baza(a.body, a.seed)
    else:
        torch.set_num_threads(1)
        jednostka(a.body, a.seed, a.tag, swiaty_testowe()[:a.n_sw])
