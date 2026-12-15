"""E18-0 pełny (PREREG Iteracja 118): czy dźwięk wnosi informację ponad ruch i obciążenie napędów przy 1–5 interakcjach z nowym przedmiotem? Tylko symulacja, Mac.
  python scripts/E18_0_pelny.py bieg [--pilot] [-P 5]"""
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
import E17_4 as T  # noqa: E402
import E18_0 as P0  # noqa: E402
from src.sim import dzwiek as D  # noqa: E402
from src.sim import serwo as S  # noqa: E402

E9, SK, E_, B_ = T.E9, T.SK, T.E_, T.B_
OUT, SEEDY, PILOT = Path("logs/E18/pelny"), list(range(300, 324)), 202
N_UCZ, N_TEST, HIST, DEG, KROKI = 100, 20, 20, 12, 12000
KS, PODZB = (0, 1, 2, 3, 4, 5, 10, 20), 8
SCEN = ("slaby", "silny")
# warunki testu różne od nauki: argumenty D.graj i S.Serwo
H0, H1 = D.filtr_stolu(0), 0.5 * D.filtr_stolu(1)
DZW = dict(halas_x3=dict(serwa=0.9, mikrofon=0.06), halas_x033=dict(serwa=0.1, mikrofon=0.0067), inny_mikrofon=dict(H=H1), inna_synteza=dict(wykladnik=1.0, skala=2.0), wszystko=dict(serwa=0.9, mikrofon=0.06, H=H1, wykladnik=1.0, skala=2.0))
SER = dict(inne_serwo=S.Serwo(wzmocnienie=0.9, mnoznik_tarcia=1.5), szum_serwa_x3=S.Serwo(rozrzut=0.06, szum=3.0))
WARUNKI = {"nominalne": ("", ""), **{k: (k, "") for k in DZW if k != "wszystko"}, "inny_scenariusz": ("inny", ""), "inne_serwo": ("", "inne_serwo"), "szum_serwa_x3": ("", "szum_serwa_x3"), "wszystko": ("wszystko", "inne_serwo")}  # nazwa: (dźwięk, serwo)


# ---------------------------------------------------------------- dane
def graj(r, ob, scen, rng, dt, skala=1.0, H=H0, **kw):
    return D.cechy_dzwieku(D.graj(r["zapis"], dt, D.Faktura(ob["glosnosc"], ob["skala"] * skala), scen, rng, H, **kw), r["granice"], dt)


def obciazenie(r, rng, dt, serwo=S.Serwo()):
    x, d = S.odczyt(r["zapis"], dt, rng, serwo)
    return D.fazy(x, d, r["granice"], dt)


def zbierz(seed):
    """Wszystkie pchnięcia jednego ziarna. Dźwięki i odczyty serw mają własne generatory, więc ich losowanie nie zmienia fizyki ani siebie nawzajem."""
    f = OUT / "dane" / f"s{seed}.npz"
    if not f.exists():
        rng, t0, R, zm = np.random.default_rng([seed, 190]), time.time(), [], []
        for o in range(N_UCZ + N_TEST):
            ob, n = P0.obiekt(rng), HIST if o < N_UCZ else 2 * HIST
            w = D.Nagrywany(E9.PROSTOKAT, seed=1000 * seed + o, zmiany=T.E16.spec("stol", float(DEG), "x"), lata=False)
            w.obiekt(ob["masa"], ob["tarcie"]); w.reset()
            dt, i = w.m.opt.timestep, 0
            while i < n:
                st = w.obs()
                c = E9.kandydaci(w, st, rng)
                if c is None:
                    w.reset(); continue
                r = w.pchnij(c[0][0], c[1][0], c[2][0], przed=st)
                if not r["wykonane"]:
                    continue
                g = lambda *k: np.random.default_rng([seed, o, i, *k])
                R.append(dict(X=E9.cechy(st, c[0][0], c[1][0], c[2][0], 2), Y=E9.skutek(st, r["po"], c[0][0], 2), ob=[np.log(ob["tarcie"]), np.log(ob["masa"])], serwo=obciazenie(r, g(1), dt),
                              idealne=D.cechy_obciazenia(r["zapis"], r["granice"], dt, g(2)), **{s: graj(r, ob, s, g(3, j), dt) for j, s in enumerate(SCEN)}))
                if o >= N_UCZ and i < HIST:  # historia testowa w zmienionych warunkach
                    zm.append({**{f"{s}|{k}": graj(r, ob, s, g(4, j, q), dt, **v) for j, s in enumerate(SCEN) for q, (k, v) in enumerate(DZW.items())}, **{f"serwo|{k}": obciazenie(r, g(5, q), dt, v) for q, (k, v) in enumerate(SER.items())}})
                i += 1
                if r["poza"]:
                    w.reset()
        T.zapisz_npz(f, czas=time.time() - t0, **{k: np.array([r[k] for r in R], np.float32) for k in R[0]}, **{k: np.array([r[k] for r in zm], np.float32) for k in zm[0]})
    return T.E16.lad(f)


# ---------------------------------------------------------------- model
def gen(seed, nazwa):
    return torch.Generator().manual_seed(int.from_bytes(nazwa.encode()[:6], "little") % 2**31 + 1009 * seed)


class Zmysly(torch.nn.Module):
    """Zespół 5 sieci: wpis historii (pchnięcie, skutek, po 8 liczb z każdego zmysłu) → h → h → ważona suma → 4 liczby → model ruchu 2×64. Części wspólne startują jednakowo we wszystkich ramionach tej samej szerokości."""

    def __init__(s, seed, zmysly=(), h=32, oracle=False):
        super().__init__()
        w = lambda n, a, b, we: torch.nn.Parameter(torch.randn(E_, a, b, generator=gen(seed, n)) / we ** 0.5)
        z = lambda b: torch.nn.Parameter(torch.zeros(E_, 1, b))
        s.Z, s.oracle, s.zmysly, nz = E9.Zespol(seed=seed), oracle, [n for n, _ in zmysly], 2 if oracle else 4
        s.Z.W[0] = torch.nn.Parameter(torch.cat([s.Z.W[0].detach(), w("kontekst", nz, 64, 8 + nz).detach()], 1))
        if oracle:
            return
        we = 11 + 8 * len(zmysly)
        s.W1 = torch.nn.Parameter(torch.cat([w("ruch", 11, h, we).detach()] + [w("we" + n, 8, h, we).detach() for n, _ in zmysly], 1))
        s.b1, s.W2, s.b2, s.Wg, s.bg, s.Wo = z(h), w("W2", h, h, h), z(h), w("Wg", h, 1, h), z(1), w("Wo", h, nz, h)
        s.Wa, s.ba = torch.nn.ParameterList([w("zm" + n, d, 8, d) for n, d in zmysly]), torch.nn.ParameterList([z(8) for _ in zmysly])

    def kontekst(s, H, Q, m):
        """H [sieć, B, k, 11], Q lista [sieć, B, k, cechy zmysłu], m [sieć, B, k]."""
        e, b, k, _ = H.shape
        x = torch.cat([H.reshape(e, b * k, -1)] + [torch.tanh(q.reshape(e, b * k, -1) @ W + c) for q, W, c in zip(Q, s.Wa, s.ba)], -1)
        f = torch.tanh(torch.tanh(x @ s.W1 + s.b1) @ s.W2 + s.b2)
        g = torch.sigmoid(f @ s.Wg + s.bg).reshape(e, b, k) * m
        return ((g[..., None] * f.reshape(e, b, k, -1)).sum(2) / (g.sum(2, keepdim=True) + 1.0)) @ s.Wo


n_par = lambda M: sum(p.numel() for p in M.parameters()) // E_


def szerokosc(zmysly, cel):
    return min(range(16, 128), key=lambda h: abs(n_par(Zmysly(0, zmysly, h)) - cel))


def ucz(M, d, Q, seed, n_ob=N_UCZ, kroki=KROKI, lr=1e-3):
    """Cel: pchnięcie i przedmiotu o; historia: k bezpośrednio wcześniejszych pchnięć tego przedmiotu, k losowe 0…i."""
    g, n, j = torch.Generator().manual_seed(seed), n_ob * HIST, torch.arange(HIST)
    X, Y, H, ob, Q = T.T32(d["X"][:n]), T.T32(d["Y"][:n] / SK), T.T32(d["H"][:n]), T.T32(d["ob_n"][:n]), [T.T32(q[:n]) for q in Q]
    opt = torch.optim.Adam(M.parameters(), lr=lr)
    for _ in range(kroki):
        o, i = torch.randint(n_ob, (E_, B_), generator=g), torch.randint(HIST, (E_, B_), generator=g)
        k, t = (torch.rand((E_, B_), generator=g) * (i + 1)).long(), o * HIST + i
        if M.oracle:
            z = ob[t]
        else:
            ih = (t[..., None] - 1 - j).clamp(min=0)
            z = M.kontekst(H[ih], [q[ih] for q in Q], (j < k[..., None]).float())
        mu, lv = M.Z(torch.cat([X[t], z], -1))
        loss = (0.5 * (lv + (Y[t] - mu) ** 2 / lv.exp())).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return M


def podzbiory(seed):
    """Wspólne dla wszystkich ramion: które pchnięcia historii wchodzą przy danym k."""
    rng = np.random.default_rng([seed, 191])
    return {k: [np.arange(HIST)] if k == HIST else [np.arange(0)] if k == 0 else [np.sort(rng.choice(HIST, k, replace=False)) for _ in range(PODZB)] for k in KS}


@torch.no_grad()
def ocen(M, d, Qh, pod, ks=KS):
    """Qh: lista cech zmysłów dla historii testowej [20 przedmiotów, 20 pchnięć, cechy]. Zwraca [k, przedmiot]."""
    n0, out = N_UCZ * HIST, []
    X, Y, H, ob = (d[q][n0:].reshape(N_TEST, 2 * HIST, -1) for q in ("X", "Y", "H", "ob_n"))
    x, y = T.T32(X[:, HIST:]).expand(E_, -1, -1, -1), Y[:, HIST:] / SK
    for k in ks:
        ee = []
        for p in pod[k]:
            if M.oracle:
                z = T.T32(ob[:, 0]).expand(E_, -1, -1)
            elif k == 0:
                z = torch.zeros(E_, N_TEST, 4)
            else:
                z = M.kontekst(T.T32(H[:, p]).expand(E_, -1, -1, -1), [T.T32(q[:, p]).expand(E_, -1, -1, -1) for q in Qh], torch.ones(E_, N_TEST, k))
            we = torch.cat([x, z[:, :, None].expand(-1, -1, HIST, -1)], -1).reshape(E_, N_TEST * HIST, -1)
            mu = M.Z(we)[0].mean(0).numpy().reshape(y.shape)
            ee.append(np.minimum(((mu - y) ** 2).sum(-1), 50).mean(1))
        out.append(np.mean(ee, 0))
    return np.array(out)


# ---------------------------------------------------------------- ziarno
def jednostka(a):
    seed, out = a
    torch.set_num_threads(1)
    f = Path(out) / f"s{seed}.json"
    r = json.loads(f.read_text()) if f.exists() else dict(seed=seed, blad={}, odpornosc={}, budzet1000={}, parametry={}, czasy={})
    if r["czasy"].get("calosc"):
        return f.name
    t0 = time.time()

    def zapisz():
        f.parent.mkdir(parents=True, exist_ok=True)
        Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    d = zbierz(seed)
    r["czasy"]["dane"] = float(d["czas"])
    d["H"] = np.concatenate([d["X"], d["Y"] / SK], 1)
    n, pod = N_UCZ * HIST, podzbiory(seed)
    st = {k: (d[k][:n].mean(0), d[k][:n].std(0) + 1e-6) for k in ("ob", "serwo", "idealne", *SCEN)}
    norm = lambda k, x: (x - st[k][0]) / st[k][1]  # normalizacja zawsze z danych nauki
    d["ob_n"] = norm("ob", d["ob"])
    rng = np.random.default_rng([seed, 192])
    hist = np.concatenate([np.arange(n + o * 2 * HIST, n + o * 2 * HIST + HIST) for o in range(N_TEST)])
    pom_u, pom_t = rng.permutation(n), rng.permutation(len(hist))
    U = {k: norm(k, d[k][:n]) for k in ("serwo", "idealne", *SCEN)}
    Hh = lambda x: x.reshape(N_TEST, HIST, -1)
    V = {k: norm(k, d[k][hist]) for k in U}

    def dzwiek_test(s, war):
        return V[s] if not war else norm(s, d[[x for x in SCEN if x != s][0]][hist]) if war == "inny" else norm(s, d[f"{s}|{war}"])
    serwo_test = lambda war: norm("serwo", d[f"serwo|{war}"]) if war else V["serwo"]
    za, zs = ("dzwiek", D.PASMA * D.FAZY), ("serwo", 5 * D.FAZY)
    plan = {"A": (), "E": ("serwo",), "E_id": ("idealne",)}
    for s in SCEN:
        plan.update({f"B|{s}": (s,), f"C|{s}": (s + "*",), f"F|{s}": ("serwo", s), f"G|{s}": ("serwo", s + "*")})
    opis = lambda q: tuple(zs if x in ("serwo", "idealne") else za for x in q)
    h_D, h_E = szerokosc((), n_par(Zmysly(0, (za,)))), szerokosc((zs,), n_par(Zmysly(0, (zs, za))))
    zad = [("ORACLE", (), dict(oracle=True)), ("A", (), {}), ("D", (), dict(h=h_D)), ("E", plan["E"], {}), ("E+", plan["E"], dict(h=h_E)), ("E_id", plan["E_id"], {})] + [(k, v, {}) for k, v in plan.items() if "|" in k]
    ucz_q = lambda q: [U[x[:-1]][pom_u] if x.endswith("*") else U[x] for x in q]
    test_q = lambda q, dz="", se="": [Hh(dzwiek_test(x[:-1], dz)[pom_t] if x.endswith("*") else serwo_test(se) if x == "serwo" else V[x] if x == "idealne" else dzwiek_test(x, dz)) for x in q]
    for nm, q, kw in zad:
        if nm in r["blad"]:
            continue
        t1 = time.time()
        M = ucz(Zmysly(seed, opis(q), **kw), d, ucz_q(q), seed)
        r["parametry"][nm] = n_par(M)
        r["blad"][nm] = ocen(M, d, test_q(q), pod).tolist()
        if nm.split("|")[0] in ("B", "E", "F") or nm == "E+":
            r["odpornosc"][nm] = {w: ocen(M, d, test_q(q, *ar), pod, KS[1:6]).tolist() for w, ar in WARUNKI.items() if w != "nominalne"}
        if q and nm.split("|")[0] in ("B", "E", "F"):  # utrata zmysłu w teście: sygnał zastąpiony średnią z nauki (dopisek 2)
            r.setdefault("utrata", {})[nm] = {("serwo" if x == "serwo" else "dzwiek"): ocen(M, d, [v * 0 if y == x else v for y, v in zip(q, test_q(q))], pod).tolist() for x in q}
        fw = Path(out) / "wagi" / f"s{seed}_{nm.replace('|', '_')}.pt"
        fw.parent.mkdir(parents=True, exist_ok=True)
        torch.save(M.state_dict(), fw)
        r["czasy"][nm] = time.time() - t1
        zapisz()
    for nm, q, kw in zad:
        if nm in ("ORACLE", "A", "E", "F|slaby", "F|silny") and nm not in r["budzet1000"]:
            M = ucz(Zmysly(seed, opis(q), **kw), d, ucz_q(q), seed, N_UCZ // 2, KROKI // 2)
            r["budzet1000"][nm] = ocen(M, d, test_q(q), pod).tolist()
            zapisz()
    XY = np.concatenate([d["X"], d["Y"] / SK, np.abs(d["Y"] / SK)], 1)
    r["odczyt"] = {k: odczyt(d["ob"], F, n) for k, F in (("skutki", XY), ("serwo", d["serwo"]), ("idealne", d["idealne"]), *((s, d[s]) for s in SCEN))}
    r["czasy"]["calosc"] = time.time() - t0
    r["rss_mb"] = T.E17.rss_mb()
    zapisz()
    return f.name


def odczyt(ob, F, n):
    """Diagnostyka z etykietami (poza uczeniem robota): korelacja odczytu log tarcia i log masy na nowych przedmiotach, średnia cech z k pierwszych pchnięć."""
    o = {}
    for k in (1, 3, 5, 20):
        A, B = F[:n].reshape(N_UCZ, HIST, -1)[:, :k].mean(1), F[n:].reshape(N_TEST, 2 * HIST, -1)[:, :k].mean(1)
        ya, yb = ob[:n].reshape(N_UCZ, HIST, 2)[:, 0], ob[n:].reshape(N_TEST, 2 * HIST, 2)[:, 0]
        m, s = A.mean(0), A.std(0) + 1e-6
        A, B = (A - m) / s, (B - m) / s
        p = B @ np.linalg.solve(A.T @ A + 30 * np.eye(A.shape[1]), A.T @ (ya - ya.mean(0)))
        o[str(k)] = dict(tarcie=float(np.corrcoef(p[:, 0], yb[:, 0])[0, 1]), masa=float(np.corrcoef(p[:, 1], yb[:, 1])[0, 1]))
    return o


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["bieg"])
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args()
    out = str(OUT / "pilot") if a.pilot else str(OUT)
    Z, t0 = [(s, out) for s in ([PILOT] if a.pilot else SEEDY)], time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
