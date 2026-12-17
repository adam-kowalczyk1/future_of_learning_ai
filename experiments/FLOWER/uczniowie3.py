"""FLOWER-3: pamiec="okno:K" — model i spis prób tylko z K ostatnich prób (sprawdzenie hipotezy o modelu lokalnym). Reszta jak w FLOWER-2.

FLOWER-2 (rozbiór mechanizmu F, po wynikach trybu S). Kopia zamrożonego uczniowie.py z dodatkowymi regułami; reszta bez zmian.
 F1 oczekiwana poprawa bez niepewności (z jednego, uśrednionego rysunku modeli); FT jeden losowy model i jego najlepsza próba (Thompson); FO najśmielszy model, bez odniesienia do własnego rekordu;
 BG ciekawość skierowana na zamiar: niezgoda modeli co do błędu celu. pamiec="bez_pustych": próby z pustą kartką w ogóle nie trafiają do pamięci ani do modelu.

FLOWER: uczniowie. Wszyscy mają te same obserwacje, ten sam model świata, ten sam sposób zmieniania własnych prób i tyle samo prób. Różni ich tylko reguła wyboru następnej próby.
 A los; A2 los wokół własnych prób; B ciekawość: błąd przewidywania; B2 ciekawość: niezgoda modeli (jak w E26); C postęp modelu; D prosto do celu (model, średnia); E własne cele, postęp kompetencji;
 F nieudane próby → oczekiwana poprawa, a przy zastoju rzadkie własne skutki; F0 = F bez wyjścia z zastoju; N tylko rzadkie skutki (kamienie milowe); G CMA-ES na błędzie celu (do pierwszego śladu losuje); Z poprawianie jednej z 5 najlepszych własnych prób, bez modelu; H hindsight (polityka uczona na własnych wynikach); P = Z z podcelami OD CZŁOWIEKA: ręka przy kredce, kredka ruszona, ślad (punkt odniesienia)."""
import numpy as np
import torch

from kartka import K, T, W_, blad, cel, obraz

torch.set_num_threads(1); EN, START, SUKCES = 5, 20, 0.10
WT = torch.tensor(W_, dtype=torch.float32)


class Siec(torch.nn.Module):
    """EN niezależnych małych sieci naraz."""

    def __init__(s, n, h, o, g):
        super().__init__(); L = [n, h, h, o]; s.w = torch.nn.ParameterList([torch.nn.Parameter(torch.randn(EN, a, b, generator=g) * (1 / a) ** 0.5 * (1.4 if b == h else 0.1)) for a, b in zip(L, L[1:])]); s.b = torch.nn.ParameterList([torch.nn.Parameter(torch.zeros(EN, 1, b)) for b in L[1:]])

    def forward(s, x):
        for i, (w, b) in enumerate(zip(s.w, s.b)):
            x = torch.baddbmm(b, x, w); x = torch.nn.functional.silu(x) if i < 2 else x
        return x


class Swiat:
    """Model świata: ciało (polecenie → gdzie ręka) i skutki (ręka, kredka, listek, siła → ich ruch i ślad)."""

    def __init__(s, seed):
        s.g = torch.Generator().manual_seed(seed); s.cialo, s.sk = Siec(2, 32, 2, s.g), Siec(12, 64, 5, s.g); s.o = torch.optim.Adam([*s.cialo.parameters(), *s.sk.parameters()], 3e-3); s.X = []

    def dodaj(s, z):
        f = lambda k: torch.tensor(z[k], dtype=torch.float32); p, c, u, i, U = (f(k) for k in ("p", "c", "u", "i", "U")); pp = torch.cat([p[:, :1], p[:, :-1]], 1); fp = torch.cat([torch.ones_like(U[:, :1, 2]), U[:, :-1, 2]], 1)
        s.X.append((torch.cat([pp, c[:, :-1], u[:, :-1], fp[..., None], U], -1), torch.cat([p, c[:, 1:] - c[:, :-1], u[:, 1:] - u[:, :-1], i[..., None]], -1)))

    @staticmethod
    def wej(p, pp, c, u, fp, f):
        return torch.cat([(p - c) * 5, (p - u) * 2, (p - pp) * 5, (c - pp) * 5, fp, f, (p - c).norm(dim=-1, keepdim=True) * 5, (p - u).norm(dim=-1, keepdim=True) * 2], -1)

    def strata(s, x, y):
        pp, c, u, fp, U = x[..., :2], x[..., 2:4], x[..., 4:6], x[..., 6:7], x[..., 7:]; q = s.cialo(U[..., :2]); o = s.sk(s.wej(y[..., :2], pp, c, u, fp, U[..., 2:])); h = lambda a, b: torch.nn.functional.smooth_l1_loss(a, b, beta=0.05, reduction="none").mean(-1)
        return 10 * h(q, y[..., :2]) + 10 * h(o[..., :2] / 5, y[..., 2:4]) + h(o[..., 2:4], y[..., 4:6]) + torch.nn.functional.binary_cross_entropy_with_logits(o[..., 4], y[..., 6], reduction="none")

    def ucz(s, kroki, bs=128):
        X, Y = (torch.cat([a[k].flatten(0, 1) for a in s.X]) for k in (0, 1))
        for _ in range(kroki):
            i = torch.randint(len(X), (EN, bs), generator=s.g); l = s.strata(X[i], Y[i]).mean(); s.o.zero_grad(); l.backward(); s.o.step()

    @torch.no_grad()
    def wyobraz(s, A, c0, u0):
        """A [n,K,3] → p, c_koniec, u_koniec, ślad [EN, n, ...]; zmienność zsumowana z całego ruchu"""
        n = len(A); U = torch.einsum("tk,nkj->tnj", WT, torch.as_tensor(A, dtype=torch.float32)).expand(EN, -1, -1, -1); P = s.cialo(U[..., :2].reshape(EN, T * n, 2)).reshape(EN, T, n, 2); t = lambda v: torch.tensor(v, dtype=torch.float32).expand(EN, n, 2); c, u, fp, pp = t(c0), t(u0), torch.ones(EN, n, 1), P[:, 0]; I, C, L = [], [], []
        for k in range(T):
            p, f = P[:, k], U[:, k, :, 2:]; o = s.sk(s.wej(p, pp, c, u, fp, f)); c, u, pp, fp = c + o[..., :2] / 5, u + o[..., 2:4], p, f; I.append(torch.sigmoid(o[..., 4])); C.append(c); L.append(u)
        return dict(p=P.transpose(1, 2), i=torch.stack(I, 2), c=torch.stack(C, 2), u=torch.stack(L, 2))

    def rysunki(s, A, c0, u0):
        z = s.wyobraz(A, c0, u0); return obraz(z["p"].numpy(), z["i"].numpy()), z


def zmien(r, A):
    """Zmiana własnej próby: połowa węzłów, siła zmiany losowa (od 1% do 30% zakresu)."""
    A = np.asarray(A); n = len(A); return np.clip(A + (r.random((n, K, 1)) < 0.5) * r.normal(size=A.shape) * 2 * np.exp(r.uniform(np.log(0.01), np.log(0.3), (n, 1, 1))), -1, 1)


class CMA:
    def __init__(s, r, m, sig=0.4, lam=10):
        d = s.d = m.size; s.r, s.m, s.s, s.lam = r, m.ravel().copy(), sig, lam; mu = lam // 2; w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1)); s.w = w / w.sum(); s.mu = 1 / (s.w**2).sum()
        s.cs = (s.mu + 2) / (d + s.mu + 5); s.ds = 1 + s.cs + 2 * max(0, np.sqrt((s.mu - 1) / (d + 1)) - 1); s.cc = (4 + s.mu / d) / (d + 4 + 2 * s.mu / d); s.c1 = 2 / ((d + 1.3) ** 2 + s.mu); s.cm = min(1 - s.c1, 2 * (s.mu - 2 + 1 / s.mu) / ((d + 2) ** 2 + s.mu)); s.C, s.ps, s.pc, s.n, s.B = np.eye(d), np.zeros(d), np.zeros(d), np.sqrt(d) * (1 - 1 / (4 * d) + 1 / (21 * d * d)), []

    def daj(s):
        l, V = np.linalg.eigh(s.C); s.V = V @ np.diag(np.sqrt(np.maximum(l, 1e-12))) @ V.T; return np.clip(s.m + s.s * s.V @ s.r.normal(size=s.d), -1, 1)

    def wez(s, x, e):
        s.B.append((e, x))
        if len(s.B) == s.lam:
            X = np.array([b[1] for b in sorted(s.B, key=lambda b: b[0])[: len(s.w)]]); s.B = []; y = (X - s.m) / s.s; yw = s.w @ y; s.m = s.m + s.s * yw; s.ps = (1 - s.cs) * s.ps + np.sqrt(s.cs * (2 - s.cs) * s.mu) * np.linalg.solve(s.V, yw); s.pc = (1 - s.cc) * s.pc + np.sqrt(s.cc * (2 - s.cc) * s.mu) * yw
            s.C = (1 - s.c1 - s.cm) * s.C + s.c1 * np.outer(s.pc, s.pc) + s.cm * (y.T * s.w) @ y; s.s = min(1.0, s.s * np.exp(s.cs / s.ds * (np.linalg.norm(s.ps) / s.n - 1)))


def skutek(z):
    """Opis skutku próby, bez celu: koniec ręki, kredki i listka, ilość i środek śladu. Podział na rzeczy jest OD CZŁOWIEKA i taki sam dla E, F, N."""
    i = z["i"].sum(1); s = np.where(i[:, None] > 0, (z["p"] * z["i"][..., None]).sum(1) / np.maximum(i, 1)[:, None], 0); return np.concatenate([z["p"][:, -1], z["c"][:, -1], z["u"][:, -1], (i / T)[:, None] * 2, s], 1)


CZESCI = [slice(0, 2), slice(2, 4), slice(4, 6), slice(6, 9)]


def rzadkosc(F, k=5):
    """Jak odosobniony jest skutek każdej próby wśród własnych skutków: suma po rzeczach, odległość do k-tego sąsiada."""
    o = np.zeros(len(F))
    for c in CZESCI:
        d = np.linalg.norm(F[:, None, c] - F[None, :, c], axis=-1); o += np.sort(d, 1)[:, min(k, len(F) - 1)]
    return o


def sasiedzi(X, A, e, k=10):
    i = np.argsort(((A[:, None] - X[None]) ** 2).sum((-1, -2)), 1)[:, :k]; return e[i], i


def zycie(w, g, met, seed, N=400, szum=0.005, M=200, pamiec=None, ukryj=False, start=None):
    """N prób jednego ucznia z celem g. → słownik z zapisem wszystkich prób i prawdziwych wyników.
    Testy przyczynowe. pamiec: "tasowana" (do pamięci trafia wynik innej, losowej próby), "krotka" (tylko 5 ostatnich prób), "tak_nie" (o celu wiadomo tylko: udało się albo nie).
    ukryj: uczeń nie widzi kredki ani listka. start: (A, Z) próby z wcześniejszego życia."""
    r, rs = np.random.default_rng([seed, 11]), np.random.default_rng([seed, 12]); sw = Swiat(seed); X, Y, Fs, e, dz, ep, postep = np.zeros((0, K, 3)), np.zeros((0, len(g))), np.zeros((0, 9)), np.zeros(0), [], [], []
    modelowy = met in ("B", "B2", "C", "D", "F", "F0", "F1", "FT", "FO", "BG"); cma = None; pol = None; najl, zast, stan_E = 9.0, 0, [[] for _ in CZESCI]
    rp, pe, pZ, pA = np.random.default_rng([seed, 14]), [], [], []
    if start is not None:  # wcześniejsze doświadczenia: te same zapisy, błąd policzony do nowego celu
        X, Z0 = start; Y = obraz(Z0["p"], Z0["i"]); e = blad(Y, g); Fs = skutek(Z0); dz = [0.0] * len(X); najl = e.min()
        if modelowy:
            sw.dodaj(Z0); sw.ucz(2000); ep = [0.0] * len(X)
    ile0 = len(X)
    for i in range(ile0, ile0 + N):
        a, zr = r.uniform(-1, 1, (K, 3)), "los"
        if i >= START and met != "A":
            rod = None
            if met == "A2":
                a, zr = zmien(r, X[[r.integers(len(X))]])[0], "zmiana"
            elif met == "N":
                q = rzadkosc(Fs); j = r.choice(np.argsort(-q)[:10]); a, zr = (zmien(r, X[[j]])[0], "kamien") if r.random() > 0.2 else (a, "los")
            elif met in ("Z", "P"):
                q = e + (np.array(dz) if met == "P" else 0); a, zr = (zmien(r, X[[r.choice(np.argsort(q + 1e-9 * r.random(len(q)))[:5])]])[0], "poprawka") if r.random() > 0.1 else (a, "los")
            elif met == "G" and e.min() < 1 - 1e-6:
                cma = cma or CMA(r, X[int(np.argmin(e))]); a, zr = cma.daj().reshape(K, 3), "cma"
                if cma.s < 0.01:
                    cma = CMA(r, r.uniform(-1, 1, (K, 3))); a = cma.daj().reshape(K, 3)
            elif met == "H":
                ok = np.flatnonzero(Y.sum(1) > 0)
                if len(ok) >= 5:
                    if pol is None:
                        torch.manual_seed(seed); pol = torch.nn.Sequential(torch.nn.Linear(len(g), 64), torch.nn.SiLU(), torch.nn.Linear(64, 64), torch.nn.SiLU(), torch.nn.Linear(64, K * 3), torch.nn.Tanh()); op = torch.optim.Adam(pol.parameters(), 1e-3)
                    sk = g.sum() / len(g); t = lambda v: torch.tensor(v / sk, dtype=torch.float32)
                    for _ in range(20):
                        b = r.choice(ok, 32); l = ((pol(t(Y[b])) - torch.tensor(X[b], dtype=torch.float32).flatten(1)) ** 2).mean(); op.zero_grad(); l.backward(); op.step()
                    with torch.no_grad():
                        a = pol(t(g[None]))[0].numpy().reshape(K, 3).astype(float)
                    a, zr = zmien(r, a[None])[0], "polityka"
            elif met == "E":
                pr = np.array([abs(np.mean(q[-10:]) - np.mean(q[-20:-10])) if len(q) >= 20 else 1.0 for q in stan_E]) + 1e-6; m = r.integers(4) if r.random() < 0.2 else r.choice(4, p=pr / pr.sum())
                if m == 3 and r.random() < 0.5:
                    d = e; rod = int(np.argmin(d)); wl = (3, None)
                else:
                    c = CZESCI[m]; cw = Fs[r.integers(len(X)), c] + r.normal(0, 0.2, Fs[:, c].shape[1]); d = np.linalg.norm(Fs[:, c] - cw, axis=1); rod = int(np.argmin(d)); wl = (m, cw)
                a, zr = zmien(r, X[[rod]])[0], f"cel{m}"
            elif modelowy:
                k10 = lambda s_: np.argsort(s_)[-10:]; ep_ = np.array(ep)
                lp = lambda V: (lambda ee, ii: np.abs(np.where(np.argsort(np.argsort(ii, 1), 1) < 5, ee, 0).sum(1) - np.where(np.argsort(np.argsort(ii, 1), 1) >= 5, ee, 0).sum(1)) / 5)(*sasiedzi(X, V, ep_))
                kam = met == "F" and zast >= 10 and r.random() < 0.5
                if kam:
                    q = rzadkosc(Fs); a, zr = zmien(r, X[[r.choice(np.argsort(-q)[:10])]])[0], "kamien"
                elif r.random() > 0.1:
                    rodz = k10({"B": ep_, "B2": ep_, "C": lp(X) if met == "C" else ep_}[met] if met in ("B", "B2", "C") else -e); V = np.concatenate([r.uniform(-1, 1, (M // 2, K, 3)), zmien(r, X[r.choice(rodz, M // 2)])])
                    if met == "B":
                        s_ = sasiedzi(X, V, ep_)[0].mean(1)
                    elif met == "C":
                        s_ = lp(V)
                    else:
                        Yp, z_ = sw.rysunki(V, w.kredka, w.listek)
                        if met == "B2":
                            s_ = sum(((z_[k] - z_[k].mean(0)).norm(dim=-1)).clamp(max=0.5).mean((0, 2)).numpy() for k in ("p", "c", "u")) + (z_["i"].std(0).mean(1)).numpy()
                        else:
                            E_ = blad(Yp, g); E_ = (E_ >= SUKCES).astype(float) if pamiec == "tak_nie" else E_; s_ = -E_.mean(0) if met == "D" else np.maximum(0, najl - blad(Yp.mean(0), g)) if met == "F1" else -E_[r.integers(EN)] if met == "FT" else -E_.min(0) if met == "FO" else E_.std(0) if met == "BG" else np.maximum(0, najl - E_).mean(0); widzi = float((E_.min(1) < najl - 0.02).mean()); s_ = s_ if np.ptp(s_) > 1e-4 else r.random(len(V)); postep.append((i, widzi))
                    j = int(np.argmax(s_)); a, zr = V[j], "model"
        z = w.wykonaj(a[None], rs, szum); pe.append(float(blad(obraz(z["p"], z["i"]), g)[0])); pZ.append(z); pA.append(a)
        if pamiec == "bez_pustych" and i >= START and not z["i"].any():
            zast += 1; postep.append((i, zr)); continue
        if ukryj:
            z = dict(z, c=np.zeros_like(z["c"]), u=np.zeros_like(z["u"]))
        if pamiec == "tasowana" and i > START // 2:
            z = dict(pZ[rp.integers(len(pZ))], U=z["U"])
        y = obraz(z["p"], z["i"]); ei = float(blad(y, g)[0]); ei = ei if pamiec != "tak_nie" else float(ei >= SUKCES); f = skutek(z)
        if modelowy:
            sw.dodaj(z)
            with torch.no_grad():
                ep.append(float(sw.strata(*(v.flatten(0, 1).expand(EN, -1, -1) for v in sw.X[-1])).mean()))
        X, Y, Fs, e = np.concatenate([X, a[None]]), np.concatenate([Y, y]), np.concatenate([Fs, f]), np.append(e, ei); postep.append((i, zr)); dz.append(0.0 if z["i"].any() else 1 + (0 if np.linalg.norm(z["c"][0, -1] - w.kredka) > 0.05 else 1 + np.linalg.norm(z["p"][0] - w.kredka, axis=1).min()))
        if zr == "cma":
            cma.wez(a.ravel(), ei)
        if met == "E" and zr.startswith("cel"):
            stan_E[wl[0]].append(min(1.0, ei if wl[1] is None else float(np.linalg.norm(f[0, CZESCI[wl[0]]] - wl[1]))))
        zast = 0 if ei < najl - 0.005 else zast + 1; najl = min(najl, ei)
        ok_ = 5 if pamiec == "krotka" else int(pamiec[5:]) if pamiec and pamiec.startswith("okno:") else None
        if ok_ and len(X) > max(START, ok_):
            X, Y, Fs, e, dz, ep = X[-ok_:], Y[-ok_:], Fs[-ok_:], e[-ok_:], dz[-ok_:], ep[-ok_:]; sw.X = sw.X[-ok_:]; najl = e.min()
        if modelowy:
            sw.ucz(200 if i == START - 1 else 10 if i >= START else 0)
    Zs = {k: np.concatenate([q[k] for q in pZ]) for k in pZ[0]}; X, e = np.array(pA), np.array(pe); Y = obraz(Zs["p"], Zs["i"])
    return dict(X=X, Y=Y, e=e, Z=Zs, zr=[p[1] for p in postep if isinstance(p[1], str)], widzi=[p for p in postep if not isinstance(p[1], str)])


def planuj(sw, w, g, r, X, e, n=400, it=6):
    """Wspólny planista po życiu: od 10 najlepszych własnych prób i losowych, kolejne zmiany oceniane modelem. → program"""
    V = np.concatenate([r.uniform(-1, 1, (n // 2, K, 3)), X[np.argsort(e)[:10]], zmien(r, X[r.choice(np.argsort(e)[:10], n // 2)])])
    for _ in range(it):
        E_ = blad(sw.rysunki(V, w.kredka, w.listek)[0], g).mean(0); n_ = V[np.argsort(E_)[:20]]; V = np.concatenate([n_, zmien(r, n_[r.integers(20, size=n)])])
    E_ = blad(sw.rysunki(V, w.kredka, w.listek)[0], g).mean(0); return V[int(np.argmin(E_))]


def egzamin(w, g, o, seed, cele, kroki=2500):
    """Po życiu: model uczony od zera na wszystkich próbach; nowe rysunki bez żadnej próby; wiedza = błąd przewidywania na ruchach losowych i na ruchach, które rysują."""
    sw = Swiat(seed + 10_000); sw.dodaj(o["Z"]); sw.ucz(kroki); r = np.random.default_rng([seed, 13]); R = dict(nowe_model=[], nowe_pamiec=[])
    for gn, an in cele:
        en = blad(o["Y"], gn); a = planuj(sw, w, gn, r, o["X"], en); z = w.wykonaj(a[None], r); R["nowe_model"].append(float(blad(obraz(z["p"], z["i"]), gn)[0])); R["nowe_pamiec"].append(float(en.min()))
    for nm, A in (("wiedza_losowe", r.uniform(-1, 1, (200, K, 3))), ("wiedza_rysowanie", np.array([a for _, a in cele]))):
        z = w.wykonaj(A, r); sw.X = []; sw.dodaj(z)
        with torch.no_grad():
            R[nm] = float(sw.strata(*(v.flatten(0, 1).expand(EN, -1, -1) for v in sw.X[-1])).mean())
    return R


def bieg(tryb, met, seed, N=400, n_nowe=6, **kw):
    from kartka import Kartka
    import time
    t = time.time(); w = Kartka(seed, tryb); r = np.random.default_rng([seed, 1]); g, _ = cel(w, r); cele = [cel(w, np.random.default_rng([seed, 2, j])) for j in range(n_nowe)]; o = zycie(w, g, met, seed, N, **kw); t1 = time.time() - t; R = egzamin(w, g, o, seed, cele)
    return dict(tryb=tryb, met=met, seed=seed, e=np.round(o["e"], 4).tolist(), slad=(o["Z"]["i"].sum(1) > 0).astype(int).tolist(), ruszona=(np.linalg.norm(o["Z"]["c"][:, -1] - o["Z"]["c"][:, 0], axis=1) > 0.05).astype(int).tolist(), zr=o["zr"], widzi=o["widzi"], **R, czas_zycie=t1, czas=time.time() - t), o


if __name__ == "__main__":
    import sys
    for tr in sys.argv[1]:
        for m in sys.argv[2].split(","):
            q, _ = bieg(tr, m, 900, int(sys.argv[3])); e = np.array(q["e"]); print(tr, m, "najlepszy po 50/100/200/koniec", [round(float(e[:k].min()), 3) for k in (50, 100, 200, len(e))], "ślad", np.mean(q["slad"]).round(2), "ruszona", np.mean(q["ruszona"]).round(2), "nowe model/pamięć", np.mean(q["nowe_model"]).round(3), np.mean(q["nowe_pamiec"]).round(3), "wiedza", round(q["wiedza_losowe"], 3), round(q["wiedza_rysowanie"], 3), f"{q['czas_zycie']:.0f} s {q['czas']:.0f} s", flush=True)
