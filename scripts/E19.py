"""E19 (PREREG Iteracja 119): nowe czynności bez dotrenowywania. Model ruchu nauczony wyłącznie na własnych losowych pchnięciach, wagi zamrożone; ten sam planista i ten sam opis celu dla wszystkich zadań.
Zadania: obrót w miejscu, wąskie przejście, omijanie przeszkody. Świat 0° albo 14°, robot nie wie który. Tylko symulacja.
  python scripts/E19.py bogaty [-P 5] | bieg [--pilot] [-P 5]"""
import argparse
import dataclasses
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import mujoco
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4 as T  # noqa: E402
import E17_4_odkryty as O  # noqa: E402

E9, STOL = T.E9, T.E15.STOL
OUT, SEEDY, PILOT = Path("logs/E19"), list(range(400, 424)), 110
HALF, SYM, SWIATY = np.array(E9.PROSTOKAT.half[:2]), 2, (0, 14)
MAX_P, PROBY, N_KONF, N_KONF_PRAWDA = 15, 3, 8, 4
N_SEK, ITER, ELITA, LAM, KARA = 512, 3, 48, 2.0, 1e3  # planista: sekwencje, rundy poprawiania, najlepsze, koszt jednego pchnięcia [mm], kara za naruszenie
WAGA_KATA = 0.5  # mm na stopień


# ---------------------------------------------------------------- zadania: wyłącznie opis celu i ograniczeń
@dataclasses.dataclass
class Cel:
    start: np.ndarray
    poz: np.ndarray  # cel położenia środka [m]
    tol_mm: float
    kat: float = None  # cel kąta [rad] albo None (dowolny)
    tol_deg: float = 10.0
    zakazane: tuple = ()  # prostokąty (x0, x1, y0, y1), których obrys klocka nie może dotknąć
    promien: float = None  # największe dozwolone odejście środka od startu [m]

    def bledy(s, st):
        p = np.linalg.norm(st[..., :2] - s.poz, axis=-1) * 1e3
        a = np.zeros_like(p) if s.kat is None else np.abs(np.degrees(E9.roznica_kata(st[..., 2], s.kat, SYM)))
        return p, a

    def gotowe(s, st, zapas=1.0):
        p, a = s.bledy(st)
        return (p <= zapas * s.tol_mm) & (a <= zapas * s.tol_deg)

    def narusza(s, st, margines=0.0):
        """st [..., 3] → czy obrys klocka dotyka strefy zakazanej albo środek odszedł za daleko."""
        z = np.zeros(st.shape[:-1], bool)
        c, n = np.cos(st[..., 2]), np.sin(st[..., 2])
        (a, b), ac, an = HALF + margines, np.abs(c), np.abs(n)
        for x0, x1, y0, y1 in s.zakazane:
            hx, hy, dx, dy = (x1 - x0) / 2, (y1 - y0) / 2, st[..., 0] - (x0 + x1) / 2, st[..., 1] - (y0 + y1) / 2
            z |= (np.abs(dx) <= hx + a * ac + b * an) & (np.abs(dy) <= hy + a * an + b * ac) & (np.abs(dx * c + dy * n) <= a + hx * ac + hy * an) & (np.abs(-dx * n + dy * c) <= b + hx * an + hy * ac)
        if s.promien is not None:
            z |= np.linalg.norm(st[..., :2] - s.start[:2], axis=-1) > s.promien - margines
        return z


def zadanie(nazwa, rng):
    u, pi = rng.uniform, np.pi
    if nazwa == "obrot":  # obróć o 60–90° w miejscu
        st = np.array([u(-0.06, 0.06), u(-0.21, -0.18), u(-pi, pi)])
        return Cel(st, st[:2].copy(), 15.0, st[2] + rng.choice([-1, 1]) * np.radians(u(60, 90)), 10.0, promien=0.04)
    if nazwa == "przejscie":  # szczelina 5 cm w ścianie; klocek 6 × 3 cm przejdzie tylko odpowiednio ustawiony
        g = u(-0.205, -0.185)
        return Cel(np.array([u(-0.10, -0.08), u(-0.22, -0.17), u(-pi, pi)]), np.array([0.08, u(-0.21, -0.18)]), 15.0, zakazane=((-0.008, 0.008, -0.40, g - 0.025), (-0.008, 0.008, g + 0.025, 0.0)))
    cx, cy = u(-0.01, 0.01), u(-0.205, -0.185)  # kwadrat 3 cm na prostej drodze do celu
    return Cel(np.array([u(-0.10, -0.085), cy + u(-0.01, 0.01), u(-pi, pi)]), np.array([0.085, cy + u(-0.01, 0.01)]), 15.0, zakazane=((cx - 0.015, cx + 0.015, cy - 0.015, cy + 0.015),))


ZADANIA = ("obrot", "przejscie", "przeszkoda")


# ---------------------------------------------------------------- świat z zapisem toru klocka
class Sledzony(T.E15.Ukryty):
    def _jedz(s, q_from, q_to, T_, zapis=None):
        n = max(1, int(round(T_ / s.m.opt.timestep)))
        for i in range(n):
            a = (i + 1) / n
            s.d.ctrl[:5] = q_from[:5] + a * a * (3 - 2 * a) * (q_to[:5] - q_from[:5])
            mujoco.mj_step(s.m, s.d)
            if i % 10 == 9:
                s.tor.append(s.stan())
        return q_to

    def pchnij(s, *a, **k):
        s.tor = [s.stan()]
        r = super().pchnij(*a, **k)
        s.tor.append(s.stan())
        return r


def swiat(deg, os_seed):
    return Sledzony(E9.PROSTOKAT, seed=os_seed, zmiany=T.E16.spec("stol", float(deg), "x") if deg else [], lata=False)


# ---------------------------------------------------------------- modele ruchu: (stany, phi, s, d) → skutek
class Siec:
    """Zamrożona sieć E17-4 z kontekstem stałym, odkrytym (filtr na bieżąco) albo bez kontekstu."""

    def __init__(s, M, kontekst=None):
        s.M, s.kontekst, s.hx, s.hy = M, kontekst, [], []

    def reset(s):
        s.hx, s.hy = [], []
        s._licz()

    def obserwuj(s, F, y):
        if s.kontekst == "odkryty":
            s.hx.append(F); s.hy.append(y)
            s._licz()

    def _licz(s):
        if s.kontekst is None:
            s.M.z = None
        else:
            c = s.kontekst if s.kontekst != "odkryty" else (float(O.filtr(O.wiar(s.M, np.array(s.hx[-T.KMAX:])[None], np.array(s.hy[-T.KMAX:])[None]))[0] @ O.SI) if s.hx else 0.0)
            s.M.z = torch.full((T.E_, 1), float(c))

    def __call__(s, st, phi, sk, d):
        return s.M(E9.cechy(st, phi, sk, d, SYM))[0]


class Wzor:
    """Prosta heurystyka fizyczna E9: klocek jedzie o d wzdłuż pchnięcia i obraca się o −k·s·d. Bez uczenia na pchnięciach tego robota (k dobrane w E9)."""

    def __init__(s, k):
        s.f = E9.heur(k)

    def reset(s): pass
    def obserwuj(s, F, y): pass
    def __call__(s, st, phi, sk, d): return s.f(st, phi, sk, d)


class Wielomian:
    """Klasyka na tych samych 1000 pchnięciach: regresja grzbietowa wielomianów stopnia ≤ 3 z ośmiu cech pchnięcia; kara z walidacji krzyżowej. Bez sieci i bez kontekstu."""

    def __init__(s, X, Y):
        A, y, los = s.cechy(X), Y / T.SK, np.random.default_rng(0).permutation(len(X)) % 5
        s.m, s.s = A.mean(0), A.std(0) + 1e-9
        A = np.column_stack([np.ones(len(A)), (A - s.m) / s.s])
        roz = lambda A, y, l: np.linalg.solve(A.T @ A + l * np.diag(np.r_[0, np.ones(A.shape[1] - 1)]), A.T @ y)
        kary = 10.0 ** np.arange(-2, 4)
        bl = [np.mean([((A[los == f] @ roz(A[los != f], y[los != f], l) - y[los == f]) ** 2).mean() for f in range(5)]) for l in kary]
        s.w = roz(A, y, kary[int(np.argmin(bl))])

    @staticmethod
    def cechy(X):
        X = np.atleast_2d(X)
        k = [X] + [X[:, i : i + 1] * X[:, i:] for i in range(8)]
        return np.concatenate(k + [X[:, i : i + 1] * X[:, j : j + 1] * X[:, j:] for i in range(8) for j in range(i, 8)], 1)

    def reset(s): pass
    def obserwuj(s, F, y): pass

    def __call__(s, st, phi, sk, d):
        A = (s.cechy(E9.cechy(st, phi, sk, d, SYM)) - s.m) / s.s
        return (s.w[0] + A @ s.w[1:]) * T.SK


class Bogaty:
    """Odniesienie: jedna sieć 2×256 na 40 000 pchnięć ze znanym pochyleniem (prawie prawdziwa dynamika)."""

    def __init__(s, deg):
        z = torch.load(OUT / "bogaty.pt")
        s.net, s.c = _siec_bogata(), float(T.skala(deg))
        s.net.load_state_dict(z)

    def reset(s): pass
    def obserwuj(s, F, y): pass

    @torch.no_grad()
    def __call__(s, st, phi, sk, d):
        F = np.atleast_2d(E9.cechy(st, phi, sk, d, SYM))
        return s.net(T.T32(np.column_stack([F, np.full(len(F), s.c)]))).numpy() * T.SK


def _siec_bogata():
    L = torch.nn.Linear
    return torch.nn.Sequential(L(9, 256), torch.nn.SiLU(), L(256, 256), torch.nn.SiLU(), L(256, 256), torch.nn.SiLU(), L(256, 3))


# ---------------------------------------------------------------- uniwersalny planista
def losowe(rng, ksz):
    return np.stack([rng.uniform(*E9.PHI, ksz), rng.uniform(*E9.S, ksz), rng.uniform(*E9.D, ksz)], -1)


def ocen_sekwencje(model, w, cel, s0, A):
    """A [N, H, 3] → koszt sekwencji: najlepsza chwila zatrzymania; naruszenie lub wyjście z zasięgu kończy sekwencję."""
    N, H, _ = A.shape
    st, zywe, J = np.tile(s0, (N, 1)), np.ones(N, bool), np.full(N, KARA * 10.0)
    p, a = cel.bledy(st)
    for t in range(H):
        phi, sk, d = A[:, t].T
        ok = zywe & w.mozna(st, phi, sk, d)
        nxt = E9.nastepny(st, phi, np.asarray(model(st, phi, sk, d)))
        ok &= T.E15.w_prostokacie(nxt[:, :2], STOL, 0.003)
        q = np.linspace(0, 1, 9)[1:, None, None]
        tor = st + q * (nxt - st)  # droga między stanami: prosta w położeniu i kącie
        zle = cel.narusza(tor, 0.002).any(0)
        p, a = cel.bledy(nxt)
        J = np.where(ok, np.minimum(J, p + WAGA_KATA * a + LAM * (t + 1) + KARA * zle), J)
        zywe, st = ok & ~zle, np.where(ok[:, None], nxt, st)
    return J


def planuj(model, w, cel, s0, rng, H):
    A = losowe(rng, (N_SEK, H))
    A[:, 0] = _osiagalne(w, s0, rng, N_SEK)
    J = ocen_sekwencje(model, w, cel, s0, A)
    for r in range(ITER - 1):
        e = np.argsort(J)[:ELITA]
        B = A[e[rng.integers(ELITA, size=N_SEK - ELITA)]] + rng.normal(size=(N_SEK - ELITA, H, 3)) * np.array([0.5, 0.008, 0.015]) / (r + 1)
        B[..., 0] = (B[..., 0] + np.pi) % (2 * np.pi) - np.pi
        B[..., 1], B[..., 2] = np.clip(B[..., 1], *E9.S), np.clip(B[..., 2], *E9.D)
        A, J = np.concatenate([A[e], B]), np.concatenate([J[e], ocen_sekwencje(model, w, cel, s0, B)])
    return A, J


def _osiagalne(w, s0, rng, n):
    X = losowe(rng, 4 * n)
    X = X[w.mozna(s0, *X.T)]
    return X[rng.integers(len(X), size=n)] if len(X) else losowe(rng, n)


def wybierz_prawda(model, w, w2, cel, s0, rng, H, ile=16):
    """Górne odniesienie: 16 najlepszych różnych sekwencji planisty przeliczonych w prawdziwym symulatorze (kopia świata); wybór według prawdziwego przebiegu."""
    A, J = planuj(model, w, cel, s0, rng, H)
    naj, jn = None, np.inf
    for i in np.argsort(J)[:ile]:
        w2.reset(s0)
        j = KARA * 10.0
        for t in range(H):
            st = w2.stan()
            if not w2.mozna(st, *A[i, t]):
                break
            r = w2.pchnij(*A[i, t], przed=st)
            p, a = cel.bledy(w2.stan())
            zle = cel.narusza(np.array(w2.tor)).any() or r["poza"] or not r["wykonane"]
            j = min(j, p + WAGA_KATA * a + LAM * (t + 1) + KARA * zle)
            if zle:
                break
        if j < jn:
            naj, jn = A[i, 0], j
    return naj


# ---------------------------------------------------------------- próba
def proba(arm, model, w, cel, rng, H, w2=None, tor=None):
    """Jedna próba: do MAX_P pchnięć; koniec, gdy robot widzi cel (z zapasem), przy naruszeniu albo zepchnięciu. Sędzia patrzy na prawdziwy tor."""
    w.reset(cel.start)
    n, czas = 0, 0.0
    while n < MAX_P:
        st = w.obs()
        if cel.gotowe(st, 0.8):
            break
        t0 = time.perf_counter()
        if arm == "LOSOWY":
            a = _osiagalne(w, st, rng, 1)[0]
        elif arm == "PRAWDA":
            a = wybierz_prawda(model, w, w2, cel, st, rng, H)
        else:
            A, J = planuj(model, w, cel, st, rng, H)
            a = A[int(np.argmin(J)), 0]
        czas += time.perf_counter() - t0
        if a is None or not w.mozna(st, *a):
            a = _osiagalne(w, st, rng, 1)[0]
        r = w.pchnij(*a, przed=st)
        n += 1
        if tor is not None:
            tor.append(dict(akcja=np.asarray(a).tolist(), przed=np.asarray(st).tolist(), tor=np.array(w.tor)[::4].round(4).tolist()))
        if r["wykonane"] and model is not None:
            model.obserwuj(E9.cechy(st, *a, SYM), E9.skutek(st, r["po"], a[0], SYM))
        if r["poza"] or cel.narusza(np.array(w.tor)).any():
            return dict(sukces=False, naruszenie=True, pchniec=n, plan_ms=1e3 * czas / n)
    return dict(sukces=bool(cel.gotowe(w.stan())), naruszenie=False, pchniec=n, plan_ms=1e3 * czas / max(n, 1))


# ---------------------------------------------------------------- jednostka
RAMIONA = {"ODK1000": 4, "MIX1000": 4, "MIX200": 4, "WIELOMIAN1000": 4, "ODK4000": 4, "NIEUCZONY": 4, "HEUR": 4, "ODK1000_H1": 1, "HEUR_H1": 1, "LOSOWY": 1, "BOGATY": 4, "PRAWDA": 4}


def modele(seed, out):
    """Dzieciństwo: strumień E17-4 (0° i 14° bez zapowiedzi), świeże ziarna; MIX i ODKRYTY na 1000 i 4000 pchnięć. Wagi zapisane."""
    mod, cz = {}, {}
    for z in ("A1000", "A"):
        X, Y, C, _ = T.strumien("PR", seed, z)
        W = torch.tensor(np.random.default_rng([seed, 174, 9]).poisson(1.0, (4000, T.E_))[: len(X)].T.copy(), dtype=torch.long)
        fm, fo = (Path(out) / "wagi" / f"s{seed}_{z}_{n}.pt" for n in ("MIX", "ODK"))
        mix = T.Kon(seed, T.E15.lr_body("PR"), "MIX")
        t0 = time.time()
        if fm.exists() and fo.exists():
            mix.wczytaj(torch.load(fm))
            odk = T.Kon(seed, 1e-3, "ORACLE"); odk.wczytaj(torch.load(fo))
        else:
            T.trenuj(mix, X, Y, C, W, T.KROKI[z], seed)
            odk, _ = O.ucz("PR", seed, z, mix, X, Y, W)
            fm.parent.mkdir(parents=True, exist_ok=True)
            torch.save(mix.stan(), fm); torch.save(odk.stan(), fo)
            cz[z] = time.time() - t0
        mod[z] = (mix, odk)
        if z == "A1000":  # eksploracyjnie: 200 pierwszych pchnięć, tyle samo prezentacji na przykład
            f2 = Path(out) / "wagi" / f"s{seed}_200_MIX.pt"
            m2 = T.Kon(seed, T.E15.lr_body("PR"), "MIX")
            if f2.exists():
                m2.wczytaj(torch.load(f2))
            else:
                T.trenuj(m2, X[:200], Y[:200], C[:200], W[:, :200], T.KROKI["A1000"] // 5, seed)
                torch.save(m2.stan(), f2)
            mod["200"], mod["wiel"] = (m2, None), Wielomian(X, Y)
    return mod, cz


def jednostka(a):
    seed, out = a
    torch.set_num_threads(1)
    f = Path(out) / f"s{seed}.json"
    r = json.loads(f.read_text()) if f.exists() else dict(seed=seed, wyniki={}, czasy={})
    if r["czasy"].get("calosc"):
        return f.name
    t00 = time.time()

    def zapisz():
        f.parent.mkdir(parents=True, exist_ok=True)
        Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    mod, cz = modele(seed, out)
    r["czasy"].update({f"trening_{k}": v for k, v in cz.items()})
    k_obr = json.loads((E9.OUT / "wybor.json").read_text())["PR"]["k_obr"]
    zrob = {"ODK1000": lambda g: Siec(mod["A1000"][1], "odkryty"), "MIX1000": lambda g: Siec(mod["A1000"][0]), "MIX200": lambda g: Siec(mod["200"][0]), "WIELOMIAN1000": lambda g: mod["wiel"], "ODK4000": lambda g: Siec(mod["A"][1], "odkryty"), "NIEUCZONY": lambda g: Siec(T.Kon(seed, 1e-3, "MIX")),
            "HEUR": lambda g: Wzor(k_obr), "ODK1000_H1": lambda g: Siec(mod["A1000"][1], "odkryty"), "HEUR_H1": lambda g: Wzor(k_obr), "LOSOWY": lambda g: None, "BOGATY": Bogaty, "PRAWDA": Bogaty}
    tory = {}
    for arm, H in RAMIONA.items():
        if arm in r["wyniki"] or (arm == "PRAWDA" and seed >= SEEDY[12] and seed != PILOT):
            continue
        t1, R = time.time(), []
        for iz, zad in enumerate(ZADANIA):
            for deg in SWIATY:
                w, w2 = swiat(deg, 70_000 + 10 * seed + deg), swiat(deg, 80_000 + 10 * seed + deg) if arm == "PRAWDA" else None
                model = zrob[arm](deg)
                for q in range(N_KONF if arm != "PRAWDA" else N_KONF_PRAWDA):
                    cel = zadanie(zad, np.random.default_rng([seed, 220, iz, deg, q]))  # te same konfiguracje dla wszystkich ramion
                    if model is not None:
                        model.reset()  # każda konfiguracja zaczyna się bez wiedzy o świecie
                    proby = []
                    for pr in range(PROBY if arm != "PRAWDA" else 1):
                        w.rng = np.random.default_rng([seed, 221, iz, deg, q, pr])
                        tor = [] if q == 0 and pr == 0 and arm in ("ODK1000", "HEUR", "NIEUCZONY", "PRAWDA") else None
                        x = proba(arm, model, w, cel, np.random.default_rng([seed, 222, iz, deg, q, pr]), H, w2, tor)
                        proby.append(x)
                        if tor is not None:
                            tory[f"{arm}|{zad}|{deg}"] = dict(cel=dict(start=cel.start.tolist(), poz=cel.poz.tolist(), kat=cel.kat, tol_mm=cel.tol_mm, zakazane=cel.zakazane, promien=cel.promien), ruchy=tor, wynik=x)
                        if x["sukces"]:
                            break
                    R.append(dict(zadanie=zad, deg=deg, konf=q, proby=proby))
        r["wyniki"][arm] = R
        r["czasy"][arm] = time.time() - t1
        ft = Path(out) / "tory" / f"s{seed}.json"
        ft.parent.mkdir(parents=True, exist_ok=True)
        st = json.loads(ft.read_text()) if ft.exists() else {}
        ft.write_text(json.dumps({**st, **tory}))
        zapisz()
    r["czasy"]["calosc"] = time.time() - t00
    r["rss_mb"] = T.E17.rss_mb()
    zapisz()
    return f.name


# ---------------------------------------------------------------- odniesienie: model z 40 000 pchnięć
def _porcja(a):
    i, deg = a
    f = OUT / "bogaty" / f"p{i}_{deg}.npz"
    if not f.exists():
        w = T.swiat("PR", deg, 90_000 + 100 * i + deg)
        X, Y, _ = T.sesja(*w, np.random.default_rng([i, 223, deg]), 1000)
        T.zapisz_npz(f, X=X, Y=Y)
    return deg


def bogaty(P):
    Z = [(i, d) for i in range(20) for d in SWIATY]
    with Pool(P) as p:
        for i, _ in enumerate(p.imap_unordered(_porcja, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} bogaty {i}/{len(Z)}", flush=True)
    torch.manual_seed(0); torch.set_num_threads(1)
    D = [(T.E16.lad(OUT / "bogaty" / f"p{i}_{d}.npz"), d, i) for i, d in Z]
    X = T.T32(np.concatenate([np.column_stack([q["X"], np.full(len(q["X"]), T.skala(d))]) for q, d, _ in D])); Y = T.T32(np.concatenate([q["Y"] for q, _, _ in D]) / T.SK)
    wal = torch.tensor(np.concatenate([np.full(len(q["X"]), i >= 18) for q, _, i in D]))
    net, B = _siec_bogata(), 256
    KR = 30000
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    har = torch.optim.lr_scheduler.CosineAnnealingLR(opt, KR)
    tr = torch.nonzero(~wal)[:, 0]
    for _ in range(KR):
        j = tr[torch.randint(len(tr), (B,))]
        loss = torch.nn.functional.smooth_l1_loss(net(X[j]), Y[j])
        opt.zero_grad(); loss.backward(); opt.step(); har.step()
    with torch.no_grad():
        e = np.minimum(((net(X[wal]) - Y[wal]) ** 2).sum(1).numpy(), 50)
    for d in SWIATY:
        print("bogaty: błąd walidacji", d, round(float(e[(X[wal][:, 8] == float(T.skala(d))).numpy()].mean()), 3))
    torch.save(net.state_dict(), OUT / "bogaty.pt")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["bieg", "bogaty"])
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.co == "bogaty":
        sys.exit(bogaty(min(a.P, 5)))
    out = str(OUT / "pilot") if a.pilot else str(OUT)
    Z, t0 = [(s, out) for s in ([PILOT] if a.pilot else SEEDY)], time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} E19 {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
