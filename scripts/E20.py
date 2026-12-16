"""E20 (PREREG Iteracja 120): nowe czynności w nieznanych warunkach fizycznych. Zamrożony model z dzieciństwa (0° i 14°, jeden prostokąt) + ODKRYTY kontekst + planista E19, w światach o innym nachyleniu, tarciu, masie, kształcie i ich kombinacjach.
Pełny bieg zatwierdzony przez użytkownika 2026-12-16 (dopisek 2: ramiona drugorzędne dla 4000, 0/1/2 pchnięć diagnostycznych i SPEC).
  python scripts/E20.py bieg --pilot | --pelny [-P 5]"""
import argparse
import copy
import dataclasses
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
import E17_4_odkryty as O  # noqa: E402
import E19 as P  # noqa: E402
from E17_4_falsyfikacja import reszta_x, skala_c  # noqa: E402
from src.sim.kontrola_danych import sprawdz, wymagaj  # noqa: E402

E9, PR = T.E9, T.E9.PROSTOKAT
OUT, SEEDY, PILOT = Path("logs/E20"), list(range(430, 454)), 120
BUDZETY, K_DIAG, N_KONF, N_PRAWDA = (200, 500, 1000, 4000), 5, 6, 3
T.KROKI.update({f"b{b}": 12 * b for b in BUDZETY})  # tyle samo prezentacji na przykład

sw = lambda deg, mu=0.3, masa=1.0, skala=(1.0, 1.0): dict(deg=deg, mu=mu, masa=masa, skala=skala)
SWIATY = {"znany 14°": sw(14), "nachylenie 7°": sw(7), "nachylenie 16°": sw(16), "14°, tarcie 0,6": sw(14, mu=0.6), "14°, masa ×3": sw(14, masa=3.0), "14°, krótszy klocek": sw(14, skala=(0.75, 1.0)), "kombinacja": sw(10, 0.25, 2.0, (0.85, 1.0))}
NOWE = [s for s in SWIATY if s != "znany 14°"]


def klocek(p):
    return dataclasses.replace(PR, fric=p["mu"], mass=PR.mass * p["masa"], half=(PR.half[0] * p["skala"][0], PR.half[1] * p["skala"][1], PR.half[2]))


def swiat(p, os_seed):
    return P.Sledzony(klocek(p), seed=os_seed, zmiany=T.E16.spec("stol", float(p["deg"]), "x") if p["deg"] else [], lata=False)


class Cel(P.Cel):
    """Opis zadania z obrysem aktualnego klocka (robot widzi kształt)."""
    half = P.HALF

    def narusza(s, st, margines=0.0):
        stare, P.HALF = P.HALF, s.half
        try:
            return super().narusza(st, margines)
        finally:
            P.HALF = stare


def zadanie(nazwa, rng, half):
    c = P.zadanie(nazwa, rng)
    n = Cel(**{f.name: getattr(c, f.name) for f in dataclasses.fields(P.Cel)})
    n.half = np.asarray(half[:2])
    return n


# ---------------------------------------------------------------- uczniowie: reset() = początek nowej konfiguracji bez wiedzy o świecie
class Kontekst(P.Siec):
    """Zamrożona sieć ODKRYTY. tryb: odkryty | stale (podane c) | prosta (średnia reszta MIX przeliczona na c)."""

    def __init__(s, M, tryb, c=0.0, prosta=None):
        s.tryb, s.c, s.prosta = tryb, c, prosta
        super().__init__(M, "odkryty")

    def _licz(s):
        c = 0.0
        if s.tryb == "stale":
            c = s.c() if callable(s.c) else s.c
        elif s.hx:
            H = np.array(s.hx[-T.KMAX:])[None], np.array(s.hy[-T.KMAX:])[None]
            c = float(O.filtr(O.wiar(s.M, *H))[0] @ O.SI) if s.tryb == "odkryty" else float(s.prosta(*H)[0])
        s.M.z = torch.full((T.E_, 1), float(c))


class Adaptacja(P.Siec):
    """Klasyczna adaptacja wag (jak standard E17): model bez kontekstu uczy się po każdym pchnięciu 12 krokami, połowa wsadu z nowego świata, połowa z dzieciństwa. Każda konfiguracja zaczyna od wag z dzieciństwa."""

    def __init__(s, M, X, Y, lr):
        s.M0, s.X, s.Y, s.lr = M, T.T32(X), T.T32(Y / T.SK), lr
        super().__init__(M, None)

    def reset(s):
        s.M = copy.deepcopy(s.M0)
        s.opt, s.g = torch.optim.Adam(s.M.parametry, lr=s.lr), torch.Generator().manual_seed(0)
        s.nx, s.ny = [], []
        s.M.z = None

    def obserwuj(s, F, y):
        s.nx.append(F); s.ny.append(y / T.SK)
        nx, ny, pol = T.T32(np.array(s.nx)), T.T32(np.array(s.ny)), T.B_ // 2
        for _ in range(12):
            a, b = torch.randint(len(nx), (T.E_, pol), generator=s.g), torch.randint(len(s.X), (T.E_, pol), generator=s.g)
            x, y_ = torch.cat([nx[a], s.X[b]], 1), torch.cat([ny[a], s.Y[b]], 1)
            mu, lv = s.M.przod(x)
            loss = (0.5 * (lv + (y_ - mu) ** 2 / lv.exp())).mean()
            s.opt.zero_grad(); loss.backward(); s.opt.step()


class Zamrozony(P.Siec):
    """Zero-shot: kontekst neutralny przez całe zadanie, obserwacje ignorowane."""

    def obserwuj(s, F, y):
        pass


def diag(arm):
    """Liczba pchnięć diagnostycznych przed zadaniem: 5 dla ramion uczących się z obserwacji, 0 dla pozostałych."""
    if " k" in arm:
        return int(arm[-1])
    return K_DIAG if arm[0] in "BDE" and "zero-shot" not in arm else 0


# ---------------------------------------------------------------- jednostka
def dziecinstwo(seed, out):
    X, Y, C, _ = T.strumien("PR", seed, "A")
    wymagaj(X, Y, f"dzieciństwo s{seed}")
    W, mod, cz = torch.tensor(np.random.default_rng([seed, 174, 9]).poisson(1.0, (4000, T.E_)).T.copy(), dtype=torch.long), {}, {}
    for b in BUDZETY:
        mix, odk, t0 = T.Kon(seed, T.E15.lr_body("PR"), "MIX"), None, time.time()
        fm, fo = (Path(out) / "wagi" / f"s{seed}_{b}_{n}.pt" for n in ("MIX", "ODK"))
        if fm.exists() and fo.exists():
            mix.wczytaj(torch.load(fm)); odk = T.Kon(seed, 1e-3, "ORACLE"); odk.wczytaj(torch.load(fo))
        else:
            T.trenuj(mix, X[:b], Y[:b], C[:b], W[:, :b], T.KROKI[f"b{b}"], seed)
            odk, _ = O.ucz("PR", seed, f"b{b}", mix, X[:b], Y[:b], W[:, :b])
            fm.parent.mkdir(parents=True, exist_ok=True)
            torch.save(mix.stan(), fm); torch.save(odk.stan(), fo)
            cz[str(b)] = time.time() - t0
        c = O.wygladz(O.wiar(odk, X[:b], Y[:b])) @ O.SI
        mod[b] = dict(mix=mix, odk=odk, c=c, X=X[:b], Y=Y[:b], korelacja=float(abs(np.corrcoef(c, C[:b])[0, 1])))
    return mod, cz


def specjalista(seed, j, p, out):
    """Odniesienie: ta sama sieć bez kontekstu uczona od zera na 1000 losowych pchnięć wyłącznie w tym jednym świecie (tyle doświadczeń co dzieciństwo, sesje po 40 jak w dzieciństwie)."""
    M, f = T.Kon(seed, T.E15.lr_body("PR"), "MIX"), Path(out) / "wagi" / f"s{seed}_SPEC_{j}.pt"
    if f.exists():
        M.wczytaj(torch.load(f))
        return M
    w, kl, rng = swiat(p, 140_000 + 100 * seed + j), klocek(p), np.random.default_rng([seed, 247, j])
    S = [T.sesja(w, kl, rng, T.BLOK) for _ in range(1000 // T.BLOK)]
    X, Y = (np.concatenate([q[i] for q in S]) for i in (0, 1))
    W = torch.tensor(np.random.default_rng([seed, 174, 9]).poisson(1.0, (4000, T.E_)).T.copy(), dtype=torch.long)
    T.trenuj(M, X, Y, np.zeros(1000), W[:, :1000], T.KROKI["b1000"], seed)
    torch.save(M.stan(), f)
    return M


def jednostka(a):
    seed, out, z_prawda = a
    torch.set_num_threads(1)
    f = Path(out) / f"s{seed}.json"
    r = json.loads(f.read_text()) if f.exists() else dict(seed=seed, wyniki={}, czasy={}, swiaty={})
    if r["czasy"].get("calosc"):
        return f.name
    t00 = time.time()

    def zapisz():
        f.parent.mkdir(parents=True, exist_ok=True)
        Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    mod, cz = dziecinstwo(seed, out)
    r["czasy"].update({f"trening_{k}": v for k, v in cz.items()})
    r["korelacja_c"] = {str(b): m["korelacja"] for b, m in mod.items()}
    m1, m4 = mod[1000], mod[4000]
    prosta, prosta4 = (skala_c(lambda x, y, m=m: reszta_x(m["mix"], x, y), m["X"], m["Y"], m["c"]) for m in (m1, m4))
    naj, naj4, spec = {}, {}, {}
    for j, (nm, p) in enumerate(SWIATY.items()):  # wiedza uprzywilejowana: najlepsze stałe c i błąd przewidywania w tym świecie (200 pchnięć, niedostępne dla robota)
        X, Y = T.E16.sonda(swiat(p, 110_000 + 100 * seed + j), klocek(p), np.random.default_rng([seed, 240, j]), 200)
        e = lambda M, c: float(np.minimum((((M.przod(T.T32(X).expand(T.E_, -1, -1), None if c is None else torch.full((T.E_, len(X), 1), float(c)))[0].mean(0).detach().numpy() - Y / T.SK) ** 2).sum(1)), 50).mean())
        ec = [e(m1["odk"], c) for c in O.SI]
        naj[nm] = float(O.SI[int(np.argmin(ec))])
        r["swiaty"][nm] = dict(kontrola=sprawdz(X, Y), maks_m=float(np.hypot(Y[:, 0], Y[:, 1]).max()), blad_MIX=e(m1["mix"], None), blad_najlepsze_c=min(ec), blad_c0=e(m1["odk"], 0.0), najlepsze_c=naj[nm])
        spec[nm] = specjalista(seed, j, p, out)
        e4 = [e(m4["odk"], c) for c in O.SI]
        naj4[nm] = float(O.SI[int(np.argmin(e4))])
        r["swiaty"][nm].update(blad_SPEC=e(spec[nm], None), blad_MIX_4000=e(m4["mix"], None), blad_najlepsze_c_4000=min(e4), blad_c0_4000=e(m4["odk"], 0.0), najlepsze_c_4000=naj4[nm])
    los_c, los_c4 = np.random.default_rng([seed, 241]), np.random.default_rng([seed, 241, 4000])
    zrob = {**{f"A{b}": (lambda nm, b=b: Zamrozony(mod[b]["mix"])) for b in BUDZETY}, **{f"B{b}": (lambda nm, b=b: Kontekst(mod[b]["odk"], "odkryty")) for b in BUDZETY},
            "B1000 zero-shot": lambda nm: Kontekst(m1["odk"], "stale", 0.0), "C1000": lambda nm: Kontekst(m1["odk"], "stale", naj[nm]), "D1000": lambda nm: Adaptacja(m1["mix"], m1["X"], m1["Y"], T.E15.lr_body("PR")),
            "E1000": lambda nm: Kontekst(m1["odk"], "prosta", prosta=prosta), "F1000": lambda nm: Kontekst(m1["odk"], "stale", lambda: float(los_c.choice(m1["c"]))),
            # drugorzędne, dopisek 2: 0 / 1 / 2 pchnięcia diagnostyczne, komplet kontroli dla 4000, sieć uczona od zera w tym świecie
            **{f"B1000 k{k}": (lambda nm: Kontekst(m1["odk"], "odkryty")) for k in (0, 1, 2)},
            "B4000 zero-shot": lambda nm: Kontekst(m4["odk"], "stale", 0.0), "C4000": lambda nm: Kontekst(m4["odk"], "stale", naj4[nm]), "D4000": lambda nm: Adaptacja(m4["mix"], m4["X"], m4["Y"], T.E15.lr_body("PR")),
            "E4000": lambda nm: Kontekst(m4["odk"], "prosta", prosta=prosta4), "F4000": lambda nm: Kontekst(m4["odk"], "stale", lambda: float(los_c4.choice(m4["c"]))), "SPEC1000": lambda nm: Zamrozony(spec[nm]), "PRAWDA": lambda nm: P.Bogaty(min(SWIATY[nm]["deg"], 14))}
    for arm, fab in zrob.items():
        if arm in r["wyniki"] or (arm == "PRAWDA" and not z_prawda):
            continue
        t1, R = time.time(), []
        for j, (nm, p) in enumerate(SWIATY.items()):
            w, kl = swiat(p, 120_000 + 100 * seed + j), klocek(p)
            w2, model = swiat(p, 130_000 + 100 * seed + j) if arm == "PRAWDA" else None, fab(nm)
            for iz, zad in enumerate(P.ZADANIA):
                for q in range(N_KONF if arm != "PRAWDA" else N_PRAWDA):
                    cel = zadanie(zad, np.random.default_rng([seed, 242, j, iz, q]), kl.half)
                    model.reset()
                    k_diag, prob_diag = diag(arm), 0
                    if k_diag:  # losowe pchnięcia diagnostyczne, te same dla wszystkich adaptujących się ramion (k1 i k2 to początek tej samej piątki)
                        w.rng = np.random.default_rng([seed, 243, j, iz, q])
                        dx, dy, prob_diag = T.sesja(w, kl, np.random.default_rng([seed, 244, j, iz, q]), k_diag)
                        for x, y in zip(dx, dy):
                            model.obserwuj(x, y)
                    w.rng = np.random.default_rng([seed, 245, j, iz, q])
                    R.append(dict(swiat=nm, zadanie=zad, konf=q, diag=k_diag, prob_diag=int(prob_diag), **P.proba("PRAWDA" if arm == "PRAWDA" else arm, model, w, cel, np.random.default_rng([seed, 246, j, iz, q]), 4, w2)))
        r["wyniki"][arm] = R
        r["czasy"][arm] = time.time() - t1
        zapisz()
    r["czasy"]["calosc"], r["rss_mb"] = time.time() - t00, T.E17.rss_mb()
    zapisz()
    return f.name


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["bieg"])
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--pelny", action="store_true", help="pełny bieg: tylko po zgodzie użytkownika")
    ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args()
    if not (a.pilot or a.pelny):
        sys.exit("E20: podaj --pilot; pełny bieg wymaga zgody użytkownika (--pelny)")
    out = str(OUT / "pilot") if a.pilot else str(OUT)
    Z, t0 = [(s, out, a.pilot or s < SEEDY[12]) for s in ([PILOT] if a.pilot else SEEDY)], time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} E20 {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
