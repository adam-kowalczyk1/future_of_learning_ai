"""E17-4 (PREREG Iteracja 115): samodzielne rozpoznawanie kontekstu fizycznego (pochylenie stołu) z historii własnych pchnięć. Tylko symulacja, Mac.
Świat bez łaty losowego tarcia (jedyne źródło zjazdów), skutki nieobcinane. Wagi w ocenie zamrożone; zmienia się tylko kontekst.
Ramiona: MIX, ORACLE, EST (reszty MIX), ENC (uczony enkoder historii), POM (historia pomieszana), BAYES (filtr po siatce pod modelem ORACLE).
Zestawy: A (0° i 14°, 4000 pchnięć), B (0, 4, 10, 14°, 4000 pchnięć), A1000 (pierwsze 1000 pchnięć A).
  python scripts/E17_4.py bieg [--zestaw A|B|A1000] [--body PR|KW] [--pilot] [-P 5] | czas"""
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
import E16  # noqa: E402
import E17  # noqa: E402
from E16 import E15, E9, SK  # noqa: E402

OUT = Path("logs/E17/e174")
SEEDY = {"PR": list(range(56, 80)), "KW": list(range(56, 68))}
PILOT = 100
E_, B_, KMAX = 5, 64, 20
KS = (0, 1, 2, 3, 5, 10, 20)
BLOK, N_BLOKOW = 40, 100
N_TEST, N_SESJI, N_CELOW = 400, 20, 100
POCH = {"A": (0, 14), "B": (0, 4, 10, 14), "A1000": (0, 14)}
NOWE = (2, 7, 12, 16)  # pochylenia niewidziane w treningu
KROKI = {"A": 48000, "B": 48000, "A1000": 12000}
RAMIONA = ("MIX", "ORACLE", "EST", "ENC", "POM")
NZ = dict(MIX=0, ORACLE=1, EST=3, ENC=4, POM=4)
SIATKA = {"A": (0, 14), "A1000": (0, 14), "B": tuple(range(17))}
HAZARD = 1 / BLOK
skala = lambda deg: np.asarray(deg, float) / 7.0 - 1.0  # 0° → −1, 14° → +1
T32 = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32)


# ---------------------------------------------------------------- dane
def swiat(body, deg, os_seed):
    k = E9.BODIES[body]
    return E15.Ukryty(k, seed=os_seed, zmiany=E16.spec("stol", float(deg), "x") if deg else [], lata=False), k


def sesja(w, k, rng, n):
    """n wykonanych losowych pchnięć z ciągłego stanu (reset tylko na początku i po zepchnięciu klocka)."""
    w.reset()
    pol, X, Y, proby = E15.Cwicz(None, k, w, rng, "los"), [], [], 0
    while len(X) < n:
        r = pol.krok()
        proby += 1
        if r is not None:
            X.append(r[0]); Y.append(r[1])
    return np.array(X), np.array(Y), proby


def zapisz_npz(f, **d):
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.parent / f"tmp{os.getpid()}_{f.name}"
    np.savez(tmp, **d)
    os.replace(tmp, f)


def strumien(body, seed, zestaw):
    """Dzieciństwo: 100 bloków po 40 pchnięć; pochylenie zmienia się między blokami bez zapowiedzi. Zwraca X, Y (metry, radiany), pochylenie, liczbę prób."""
    z = "A" if zestaw == "A1000" else zestaw
    f = OUT / "dane" / f"{body}_s{seed}_strumien_{z}.npz"
    if not f.exists():
        rng = np.random.default_rng([seed, 174, ord(z), body == "PR"])
        kol = np.concatenate([rng.permutation(POCH[z]) for _ in range(N_BLOKOW // len(POCH[z]))])
        sw = {d: swiat(body, d, 10_000 + 100 * seed + d) for d in POCH[z]}
        X, Y, C, pr = [], [], [], 0
        for d in kol:
            x, y, p = sesja(*sw[d], rng, BLOK)
            X.append(x); Y.append(y); C.append(np.full(BLOK, d)); pr += p
        zapisz_npz(f, X=np.concatenate(X), Y=np.concatenate(Y), C=np.concatenate(C), proby=pr)
    d = E16.lad(f)
    n = 1000 if zestaw == "A1000" else len(d["X"])
    return d["X"][:n], d["Y"][:n], d["C"][:n], int(d["proby"])


def ocenowe(body, seed, deg):
    """Dane oceny dla pochylenia: 400 odłożonych pchnięć z losowych stanów i 20 sesji diagnostycznych po 20 pchnięć. Osobne ziarna, wspólne dla ramion."""
    f = OUT / "dane" / f"{body}_s{seed}_ocena_{deg}.npz"
    if not f.exists():
        w, k = swiat(body, deg, 20_000 + 100 * seed + deg)
        X, Y = E16.sonda(w, k, np.random.default_rng([seed, 175, deg]), N_TEST)
        w, k = swiat(body, deg, 30_000 + 100 * seed + deg)
        rng = np.random.default_rng([seed, 176, deg])
        S = [sesja(w, k, rng, KMAX)[:2] for _ in range(N_SESJI)]
        zapisz_npz(f, X=X, Y=Y, SX=np.array([s[0] for s in S]), SY=np.array([s[1] for s in S]))
    return E16.lad(f)


# ---------------------------------------------------------------- model
class Kon:
    """Zespół E9 (5 × 2×64) z opcjonalnym kontekstem doklejonym do wejścia. Wagi części wspólnej startują identycznie we wszystkich ramionach."""

    def __init__(s, seed, lr, typ):
        s.typ, s.nz = typ, NZ[typ]
        s.Z = E9.Zespol(seed=seed)
        g = torch.Generator().manual_seed(seed + 9)
        par = torch.nn.Parameter
        if s.nz:
            s.Z.W[0] = par(torch.cat([s.Z.W[0].detach(), torch.randn(E_, s.nz, 64, generator=g) / (8 + s.nz) ** 0.5], 1))
        s.K = {}
        if typ == "EST":
            s.K = dict(lam=par(torch.full((E_, 1, 1), 2.0)), kap=par(torch.zeros(E_, 1, 1)))  # λ = sigmoid, κ = softplus
        elif typ in ("ENC", "POM"):
            w = lambda a, b: par(torch.randn(E_, a, b, generator=g) / a ** 0.5)
            z = lambda b: par(torch.zeros(E_, 1, b))
            s.K = dict(W1=w(12, 32), b1=z(32), W2=w(32, 32), b2=z(32), Wg=w(32, 1), bg=z(1), Wo=w(32, s.nz))
        s.parametry = [*s.Z.parameters(), *s.K.values()]
        s.opt = torch.optim.Adam(s.parametry, lr=lr)
        s.z = None  # kontekst używany przez planistę: [sieć, nz]

    def kontekst(s, h, m):
        """h [sieć, B, K, cechy] od najnowszego, m [sieć, B, K] maska → [sieć, B, nz]. Pusta historia daje zero."""
        m = m.float()
        if s.typ == "EST":
            w = m * torch.sigmoid(s.K["lam"]) ** torch.arange(h.shape[2])
            return (w[..., None] * h).sum(2) / (w.sum(2, keepdim=True) + torch.nn.functional.softplus(s.K["kap"]))
        K, (e, b, k, c) = s.K, h.shape
        f = torch.tanh(h.reshape(e, b * k, c) @ K["W1"] + K["b1"])
        f = torch.tanh(f @ K["W2"] + K["b2"])
        g = torch.sigmoid(f @ K["Wg"] + K["bg"]).reshape(e, b, k) * m
        return ((g[..., None] * f.reshape(e, b, k, -1)).sum(2) / (g.sum(2, keepdim=True) + 1.0)) @ K["Wo"]

    def przod(s, x, z=None):
        return s.Z(x if z is None else torch.cat([x, z], -1))

    @torch.no_grad()
    def __call__(s, F):
        """Interfejs planisty: średni przewidziany skutek w metrach i radianach dla bieżącego kontekstu s.z."""
        x = T32(np.atleast_2d(F)).expand(E_, -1, -1)
        return (s.przod(x, None if s.z is None else s.z[:, None].expand(-1, x.shape[1], -1))[0].mean(0).numpy() * SK,)

    def stan(s):
        return dict(Z=s.Z.state_dict(), K={k: v.detach() for k, v in s.K.items()})

    def wczytaj(s, d):
        s.Z.load_state_dict(d["Z"])
        with torch.no_grad():
            for k, v in d["K"].items():
                s.K[k].copy_(v)


def reszty_stol(mix, X, Y):
    """Reszty MIX (skutek − przewidywanie) w układzie stołu: x, y w jednostkach 5 cm, obrót w 0,3 rad."""
    r = Y - mix(X.reshape(-1, 8))[0].reshape(Y.shape)
    c, n = X[..., 2], X[..., 3]
    return np.stack([(r[..., 0] * c - r[..., 1] * n) / 0.05, (r[..., 0] * n + r[..., 1] * c) / 0.05, r[..., 2] / 0.3], -1)


def wpisy(typ, X, Y, mix):
    """Cechy przejść w historii (bez wieku): EST — reszty; ENC / POM — pchnięcie i skutek."""
    return reszty_stol(mix, X, Y) if typ == "EST" else np.concatenate([X, Y / SK], -1)


WIEK = torch.arange(KMAX, dtype=torch.float32) / KMAX


def z_wiekiem(typ, h):
    return h if typ == "EST" else torch.cat([h, WIEK[: h.shape[-2], None].expand(*h.shape[:-1], 1)], -1)


def trenuj(M, X, Y, C, W, kroki, seed, mix=None):
    """Wspólne losowania przykładów i długości historii dla wszystkich ramion (generator zależny tylko od ziarna)."""
    g, gh = torch.Generator().manual_seed(1_750_000 + seed), torch.Generator().manual_seed(1_760_000 + seed)
    n, Xt, Yt = len(X), T32(X), T32(Y / SK)
    H = T32(wpisy(M.typ, X, Y, mix)) if M.typ in ("EST", "ENC", "POM") else None
    c = T32(skala(C))[:, None]
    j = torch.arange(KMAX)
    for _ in range(kroki):
        idx = torch.randint(n, (E_, B_), generator=g)
        dl = torch.randint(KMAX + 1, (E_, B_, 1), generator=g)
        z = None
        if M.typ == "ORACLE":
            z = c[idx]
        elif H is not None:
            ih = idx[..., None] - 1 - j
            m = (j < dl) & (ih >= 0)
            ih = torch.randint(n, (E_, B_, KMAX), generator=gh) if M.typ == "POM" else ih.clamp(min=0)
            z = M.kontekst(z_wiekiem(M.typ, H[ih]), m)
        mu, lv = M.przod(Xt[idx], z)
        loss = (W.gather(1, idx)[..., None] * 0.5 * (lv + (Yt[idx] - mu) ** 2 / lv.exp())).mean()
        M.opt.zero_grad(); loss.backward(); M.opt.step()
    return M


# ---------------------------------------------------------------- kontekst w ocenie
@torch.no_grad()
def kontekst_z_historii(M, HX, HY, mix):
    """HX, HY [sesja, k, ...] w kolejności czasu → kontekst [sieć, sesja, nz]."""
    S, k = HX.shape[:2]
    if k == 0:
        return torch.zeros(E_, S, M.nz)
    h = T32(wpisy(M.typ, HX, HY, mix)[:, ::-1][:, :KMAX].copy())
    h = z_wiekiem(M.typ, h).expand(E_, -1, -1, -1)
    return M.kontekst(h, torch.ones(h.shape[:3], dtype=torch.bool))


@torch.no_grad()
def wiarygodnosc(ora, X, Y, siatka):
    """log p(skutek | pchnięcie, pochylenie) dla każdego pochylenia siatki, mieszanina 5 sieci ORACLE → [..., siatka]."""
    x, y = T32(X.reshape(-1, 8)).expand(E_, -1, -1), T32(Y.reshape(-1, 3) / SK)
    out = []
    for d in siatka:
        mu, lv = ora.przod(x, torch.full((E_, x.shape[1], 1), float(skala(d))))
        out.append(torch.logsumexp((-0.5 * (lv + (y - mu) ** 2 / lv.exp() + np.log(2 * np.pi))).sum(-1), 0) - np.log(E_))
    return torch.stack(out, -1).numpy().reshape(*X.shape[:-1], len(siatka))


def bayes(L, siatka):
    """L [sesja, k, siatka] → średnie pochylenie a posteriori (w skali wejścia ORACLE) dla każdej sesji. Ryzyko niezapowiedzianej zmiany HAZARD na pchnięcie."""
    p = np.full((len(L), len(siatka)), 1 / len(siatka))
    for t in range(L.shape[1]):
        p = (1 - HAZARD) * p + HAZARD / len(siatka)
        p = p * np.exp(L[:, t] - L[:, t].max(-1, keepdims=True))
        p /= p.sum(-1, keepdims=True)
    return p @ skala(siatka)


def pomieszana(D, deg_lista, k, seed):
    """Historia dla POM: każda pozycja z losowej sesji i chwili losowego świata zestawu."""
    rng = np.random.default_rng([seed, 177, k])
    d, s, t = (rng.integers(a, size=(N_SESJI, k)) for a in (len(deg_lista), N_SESJI, KMAX))
    SX, SY = (np.stack([D[x][q] for x in deg_lista]) for q in ("SX", "SY"))
    return SX[d, s, t], SY[d, s, t]


class Oceniacz:
    """Kontekst dowolnego ramienia z dowolnej historii; BAYES używa sieci ORACLE."""

    def __init__(s, mod, D, zestaw, seed):
        s.mod, s.D, s.zestaw, s.seed = mod, D, zestaw, seed

    def model(s, arm):
        return s.mod["ORACLE" if arm == "BAYES" else arm]

    def z(s, arm, deg, HX, HY):
        """[sieć, sesja, nz] albo None (MIX)."""
        if arm == "MIX":
            return None
        if arm == "ORACLE":
            return torch.full((E_, len(HX), 1), float(skala(deg)))
        if arm == "BAYES":
            sk = SIATKA[s.zestaw]
            return T32(bayes(wiarygodnosc(s.mod["ORACLE"], HX, HY, sk), sk))[None, :, None].expand(E_, -1, 1)
        if arm == "POM":
            HX, HY = pomieszana(s.D, POCH[s.zestaw], HX.shape[1], s.seed)
        return kontekst_z_historii(s.mod[arm], HX, HY, s.mod["MIX"])

    @torch.no_grad()
    def blad(s, arm, deg, HX, HY, z="licz"):
        """Średni błąd na odłożonych pchnięciach pochylenia deg, uśredniony po sesjach."""
        M, d = s.model(arm), s.D[deg]
        z = s.z(arm, deg, HX, HY) if isinstance(z, str) else z
        x, y, ee = T32(d["X"]).expand(E_, -1, -1), d["Y"] / SK, []
        for i in range(1 if z is None or arm == "ORACLE" else z.shape[1]):
            mu = M.przod(x, None if z is None else z[:, i : i + 1].expand(-1, x.shape[1], -1))[0].mean(0).numpy()
            ee.append(np.minimum(((mu - y) ** 2).sum(1), 50.0).mean())
        return float(np.mean(ee))


def zadanie(oc, arm, body, seed, deg, k, w_locie=False):
    """Skuteczność planisty na 100 celach (kopia pętli E9.ocen); cel g dostaje kontekst z sesji g mod 20. w_locie: kontekst z pchnięć wykonanych w tym celu."""
    M, d = oc.model(arm), oc.D[deg]
    z = None if w_locie else oc.z(arm, deg, d["SX"][:, :k], d["SY"][:, :k])
    we, kl = swiat(body, deg, 8000 + seed)
    we.rng = np.random.default_rng([seed, 0, 91])
    rng, sym, wyn = np.random.default_rng([seed, 0, 92]), kl.sym, []
    for g, (st0, cel) in enumerate(E15.cele15(body, seed, N_CELOW)):
        we.reset(st0)
        n, hx, hy = 0, [], []
        M.z = torch.zeros(E_, M.nz) if w_locie else (None if z is None else z[:, g % N_SESJI])
        while True:
            st = we.obs()
            p, a = E9.koszt(st, cel, sym)
            if E9.blisko(p, a, E15.KRYT) or n == E9.MAX_NA_CEL:
                break
            c = E9.kandydaci(we, st, rng)
            if c is None:
                break
            F = E9.cechy(st, *c, sym)
            pk, ak = E9.koszt(E9.nastepny(st, c[0], M(F)[0]), cel, sym)
            i = int(np.argmin(pk + ak))
            n += 1
            r = we.pchnij(c[0][i], c[1][i], c[2][i], przed=st)
            if r["poza"]:
                break
            if w_locie and r["wykonane"]:
                hx.append(F[i]); hy.append(E9.skutek(st, r["po"], c[0][i], sym))
                M.z = kontekst_z_historii(M, np.array(hx)[None], np.array(hy)[None], oc.mod["MIX"])[:, 0]
        p, a = E9.koszt(we.stan(), cel, sym)
        wyn.append((bool(E9.blisko(p, a, E15.KRYT) and we.lezy()), n))
    M.z = None
    w = np.array(wyn, float)
    return dict(sukces=float(w[:, 0].mean()), sukces3=float((w[:, 0] * (w[:, 1] <= 3)).mean()), pchniec=float(w[:, 1].mean()))


def odczyt_pochylenia(oc, arm, widz, nowe):
    """Liniowy (grzbietowy) odczyt pochylenia z kontekstu po 20 pchnięciach: dopasowany na widzianych, sprawdzony na niewidzianych."""
    Z = {d: oc.z(arm, d, oc.D[d]["SX"], oc.D[d]["SY"]).permute(1, 0, 2).reshape(N_SESJI, -1).numpy() for d in (*widz, *nowe)}
    A, y = np.concatenate([Z[d] for d in widz]), np.repeat(widz, N_SESJI).astype(float)
    mx, sx = A.mean(0), A.std(0) + 1e-6
    B = (A - mx) / sx
    w = np.linalg.solve(B.T @ B + 1.0 * np.eye(B.shape[1]), B.T @ (y - y.mean()))
    pr = {d: (Z[d] - mx) / sx @ w + y.mean() for d in (*widz, *nowe)}
    return dict(srednia={str(d): float(v.mean()) for d, v in pr.items()}, odch={str(d): float(v.std()) for d, v in pr.items()}, mae_nowe=float(np.mean([np.abs(pr[d] - d).mean() for d in nowe])),
                mae_nowe_interp=float(np.mean([np.abs(pr[d] - d).mean() for d in nowe if d < 14])),
                korelacja_nowe=float(np.corrcoef(np.concatenate([pr[d] for d in nowe]), np.repeat(nowe, N_SESJI))[0, 1]))


# ---------------------------------------------------------------- jednostka
def jednostka(a):
    body, seed, zestaw, out = a
    torch.set_num_threads(1)
    f = Path(out) / f"{zestaw}_{body}_s{seed}.json"
    r = json.loads(f.read_text()) if f.exists() else dict(body=body, seed=seed, zestaw=zestaw, blad={}, sukces={}, czasy={})
    if r["czasy"].get("calosc"):
        return f.name
    t0 = time.time()

    def zapisz():
        f.parent.mkdir(parents=True, exist_ok=True)
        Path(str(f) + ".tmp").write_text(json.dumps(r))
        os.replace(str(f) + ".tmp", f)
    X, Y, C, proby = strumien(body, seed, zestaw)
    W = torch.tensor(np.random.default_rng([seed, 174, 9]).poisson(1.0, (4000, E_))[: len(X)].T.copy(), dtype=torch.long)
    widz, lr = POCH[zestaw], E15.lr_body(body)
    nowe = NOWE if body == "PR" and zestaw != "A1000" else ()
    r["koszt"] = dict(interakcje_treningu=len(X), proby_treningu=proby if zestaw != "A1000" else len(X), na_pochylenie={str(d): int((C == d).sum()) for d in widz}, kroki=KROKI[zestaw], maks_przesuniecie_m=float(np.hypot(Y[:, 0], Y[:, 1]).max()))
    r["czasy"].setdefault("dane_treningowe", time.time() - t0)
    mod = {}
    for nm in RAMIONA if zestaw != "A1000" else RAMIONA[:4]:
        M, fp = Kon(seed, lr, nm), Path(out) / "wagi" / f"{zestaw}_{body}_s{seed}_{nm}.pt"
        if fp.exists():
            M.wczytaj(torch.load(fp))
        else:
            t1 = time.time()
            trenuj(M, X, Y, C, W, KROKI[zestaw], seed, mod.get("MIX"))
            r["czasy"][f"trening_{nm}"] = time.time() - t1
            fp.parent.mkdir(parents=True, exist_ok=True)
            torch.save(M.stan(), str(fp) + ".tmp"); os.replace(str(fp) + ".tmp", fp)
            zapisz()
        mod[nm] = M
    r["parametry_na_siec"] = {nm: sum(p.numel() for p in M.parametry) // E_ for nm, M in mod.items()}
    D = {d: ocenowe(body, seed, d) for d in (*widz, *nowe)}
    oc = Oceniacz(mod, D, zestaw, seed)
    arms = [*mod, "BAYES"]
    t1 = time.time()
    if "blad_trening" not in r:  # przeuczenie: MIX na własnych danych treningowych
        mu = mod["MIX"](X)[0]
        r["blad_trening"] = {str(d): float(np.minimum((((mu - Y) / SK) ** 2).sum(1), 50).mean(where=C == d)) for d in widz}
    if not r["blad"]:
        B = {}
        for arm in arms:
            B[arm] = {str(d): ([oc.blad(arm, d, D[d]["SX"][:, :k], D[d]["SY"][:, :k]) for k in KS] if arm not in ("MIX", "ORACLE") else [oc.blad(arm, d, D[d]["SX"][:, :0], D[d]["SY"][:, :0])] * len(KS)) for d in D}
        r["blad"] = B
        neu = {d: mod["MIX"](D[d]["SX"].reshape(-1, 8))[0].reshape(D[d]["SY"].shape) for d in widz}
        r["blad_ENC_bez_skutkow"] = {str(d): [oc.blad("ENC", d, D[d]["SX"][:, :k], neu[d][:, :k]) for k in KS] for d in widz}
        if zestaw == "A":  # niezapowiedziana zmiana a → b, okno ostatnich 20
            r["zmiana"] = {f"{a_}->{b_}": {arm: [oc.blad(arm, b_, *(np.concatenate([D[a_][q], D[b_][q][:, :k]], 1)[:, -KMAX:] for q in ("SX", "SY"))) for k in KS] for arm in arms if arm != "POM"} for a_, b_ in ((0, 14), (14, 0))}
        if nowe:
            r["odczyt"] = {arm: odczyt_pochylenia(oc, arm, widz, nowe) for arm in ("EST", "ENC", "BAYES")}
        zapisz()
    r["czasy"].setdefault("ocena_bledu", time.time() - t1)
    if zestaw != "B":
        pelne = KS if zestaw == "A" else (5,)
        plan = [("MIX", 0), ("ORACLE", 0)] + [(arm, k) for arm in ("EST", "ENC") for k in pelne] + [("BAYES", k) for k in (5, 20) if zestaw == "A"] + [("POM", k) for k in (5, 20) if zestaw == "A"] + [(arm, "w_locie") for arm in ("EST", "ENC")]
        for arm, k in plan:
            for d in widz:
                kl = f"{arm}|{k}|{d}"
                if kl not in r["sukces"]:
                    r["sukces"][kl] = zadanie(oc, arm, body, seed, d, 0 if k == "w_locie" else k, k == "w_locie")
                    zapisz()
    r["czasy"]["calosc"] = time.time() - t0
    r["rss_mb"] = E17.rss_mb()
    zapisz()
    return f.name


def czas(body="PR", seed=PILOT, out=OUT / "pilot"):
    """Koszt działania na jednym wątku: decyzja planisty (512 kandydatów) i aktualizacja kontekstu z 20 pchnięć."""
    torch.set_num_threads(1)
    mod = {nm: Kon(seed, 1e-3, nm) for nm in RAMIONA}
    for nm, M in mod.items():
        M.wczytaj(torch.load(Path(out) / "wagi" / f"A_{body}_s{seed}_{nm}.pt"))
    D = {d: ocenowe(body, seed, d) for d in POCH["A"]}
    oc, F, wyn = Oceniacz(mod, D, "A", seed), np.random.default_rng(0).normal(size=(512, 8)), {}
    hx, hy = D[14]["SX"][:1], D[14]["SY"][:1]
    for arm in (*RAMIONA[:4], "BAYES"):
        M, N = oc.model(arm), 300
        t = time.perf_counter()
        for _ in range(N):
            z = oc.z(arm, 14, hx, hy)
        tk = (time.perf_counter() - t) / N * 1e3
        M.z = None if z is None else z[:, 0]
        t = time.perf_counter()
        for _ in range(N):
            M(F)
        par = sum(p.numel() for p in M.parametry) + (sum(p.numel() for p in mod["MIX"].parametry) if arm == "EST" else 0)
        wyn[arm] = dict(kontekst_ms=tk if arm not in ("MIX", "ORACLE") else 0.0, planista_ms=(time.perf_counter() - t) / N * 1e3, parametry=par, wagi_kB=4 * par / 1024, historia_kB=0 if arm in ("MIX", "ORACLE") else KMAX * 11 * 4 / 1024)
        M.z = None
    (OUT / "czas.json").write_text(json.dumps(wyn, indent=1))
    print(json.dumps(wyn, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["bieg", "czas"])
    ap.add_argument("--zestaw", default="A,B,A1000")
    ap.add_argument("--body", default="PR,KW")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args()
    if a.co == "czas":
        sys.exit(czas())
    out = str(OUT / "pilot") if a.pilot else str(OUT)
    Z = [(b, s, z, out) for z in a.zestaw.split(",") for b in a.body.split(",") for s in ([PILOT] if a.pilot else SEEDY[b]) if not (z == "B" and b == "KW")]
    t0 = time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
