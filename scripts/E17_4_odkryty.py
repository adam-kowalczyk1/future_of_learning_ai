"""E17-4, ramię EKSPLORACYJNE „ODKRYTY” (PREREG Iteracja 115, dopisek 2): kontekst jako ukryta liczba, której wartości robot odkrywa sam, bez etykiet i bez podanej liczby światów.
Naprzemiennie: (1) uczenie modelu f(pchnięcie, c), (2) wnioskowanie c_t całego dzieciństwa z wiarygodności (w przód i w tył, siatka 9 wartości, ryzyko zmiany 1/40). Start: wygładzone reszty MIX.
Ocena: filtr tylko w przód, jak BAYES, ale pod modelem bez etykiet. Czyta dane, MIX i sondy z E17-4.
  python scripts/E17_4_odkryty.py bieg [--zestaw A,B,A1000] [--pilot] [-P 4]"""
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

SI = np.linspace(-1, 1, 9)
RUNDY = 6


def wiar(M, X, Y, czesc=4000):
    x, y, out = T.T32(X.reshape(-1, 8)).expand(T.E_, -1, -1), T.T32(Y.reshape(-1, 3) / T.SK), []
    with torch.no_grad():
        for c in SI:
            mu, lv = M.przod(x, torch.full((T.E_, x.shape[1], 1), float(c)))
            out.append(torch.logsumexp((-0.5 * (lv + (y - mu) ** 2 / lv.exp())).sum(-1), 0))
    return torch.stack(out, -1).numpy().reshape(*X.shape[:-1], len(SI)).astype(float)


def krok_p(p):
    return (1 - T.HAZARD) * p + T.HAZARD / len(SI)


def filtr(L):
    """[sesja, k, siatka] → rozkład po k pchnięciach [sesja, siatka], tylko w przód."""
    p = np.full((len(L), len(SI)), 1 / len(SI))
    for t in range(L.shape[1]):
        p = krok_p(p) * np.exp(L[:, t] - L[:, t].max(-1, keepdims=True))
        p /= p.sum(-1, keepdims=True)
    return p


def wygladz(L):
    """[n, siatka] → rozkład c_t z całego strumienia (w przód i w tył)."""
    e, n = np.exp(L - L.max(-1, keepdims=True)), len(L)
    a, b = np.zeros_like(e), np.ones_like(e)
    p = np.full(len(SI), 1 / len(SI))
    for t in range(n):
        p = krok_p(p) * e[t]; p /= p.sum(); a[t] = p
    for t in range(n - 2, -1, -1):
        b[t] = krok_p(b[t + 1] * e[t + 1]); b[t] /= b[t].sum()
    g = a * b
    return g / g.sum(-1, keepdims=True)


def start(mix, X, Y):
    """Pierwsze przybliżenie c_t: główna składowa reszt wygładzonych w czasie, przycięta do −1…+1."""
    r, w = np.clip(T.reszty_stol(mix, X, Y), -3, 3), np.exp(-np.abs(np.arange(-30, 31)) / 8)
    r = r / r.std(0)  # każda składowa w jednostkach własnego szumu; bez tego dominuje szum obrotu (błąd znaleziony w pilocie)
    s = np.stack([np.convolve(r[:, i], w, "same") / np.convolve(np.ones(len(r)), w, "same") for i in range(3)], 1)
    s -= s.mean(0)
    v = np.linalg.svd(s, full_matrices=False)[2][0]
    q = s @ v
    lo, hi = np.percentile(q, [10, 90])
    return np.clip(2 * (q - lo) / (hi - lo) - 1, -1, 1)


def ucz(body, seed, zestaw, mix, X, Y, W):
    """EM na strumieniu dzieciństwa. Losowania przykładów te same co w pozostałych ramionach, łączna liczba kroków ta sama."""
    M = T.Kon(seed, T.E15.lr_body(body), "ORACLE")
    g, Xt, Yt, c = torch.Generator().manual_seed(1_750_000 + seed), T.T32(X), T.T32(Y / T.SK), start(mix, X, Y)
    for r in range(RUNDY):
        ct = T.T32(c)[:, None]
        for _ in range(T.KROKI[zestaw] // RUNDY):
            idx = torch.randint(len(X), (T.E_, T.B_), generator=g)
            torch.randint(T.KMAX + 1, (T.E_, T.B_, 1), generator=g)
            mu, lv = M.przod(Xt[idx], ct[idx])
            loss = (W.gather(1, idx)[..., None] * 0.5 * (lv + (Yt[idx] - mu) ** 2 / lv.exp())).mean()
            M.opt.zero_grad(); loss.backward(); M.opt.step()
        if r < RUNDY - 1:
            c = wygladz(wiar(M, X, Y)) @ SI
    return M, c


class Oc(T.Oceniacz):
    def model(s, arm):
        return s.mod["ODKRYTY"]

    def z(s, arm, deg, HX, HY):
        c = filtr(wiar(s.mod["ODKRYTY"], HX, HY)) @ SI if HX.shape[1] else np.zeros(len(HX))
        return T.T32(c)[None, :, None].expand(T.E_, -1, 1)


def jednostka(a):
    body, seed, zestaw, kat = a
    torch.set_num_threads(1)
    f = Path(kat) / "odkryty" / f"{zestaw}_{body}_s{seed}.json"
    if f.exists():
        return f.name
    t0 = time.time()
    X, Y, C, _ = T.strumien(body, seed, zestaw)
    W = torch.tensor(np.random.default_rng([seed, 174, 9]).poisson(1.0, (4000, T.E_))[: len(X)].T.copy(), dtype=torch.long)
    mix = T.Kon(seed, 1e-3, "MIX")
    mix.wczytaj(torch.load(Path(kat) / "wagi" / f"{zestaw}_{body}_s{seed}_MIX.pt"))
    M, c = ucz(body, seed, zestaw, mix, X, Y, W)
    r = dict(body=body, seed=seed, zestaw=zestaw, trening_s=time.time() - t0, korelacja_c_z_pochyleniem=float(abs(np.corrcoef(c, C)[0, 1])), srednie_c={str(d): float(c[C == d].mean()) for d in T.POCH[zestaw]}, odch_c={str(d): float(c[C == d].std()) for d in T.POCH[zestaw]})
    widz = T.POCH[zestaw]
    D = {d: T.ocenowe(body, seed, d) for d in (*widz, *(T.NOWE if body == "PR" and zestaw != "A1000" else ()))}
    oc = Oc(dict(MIX=mix, ODKRYTY=M), D, zestaw, seed)
    r["blad"] = {str(d): [oc.blad("ODKRYTY", d, D[d]["SX"][:, :k], D[d]["SY"][:, :k]) for k in T.KS] for d in D}
    r["c_po_20"] = {str(d): float(oc.z("", d, D[d]["SX"], D[d]["SY"])[0].mean()) for d in D}
    if zestaw == "A":
        r["zmiana"] = {f"{p}->{q}": [oc.blad("ODKRYTY", q, *(np.concatenate([D[p][n], D[q][n][:, :k]], 1)[:, -T.KMAX:] for n in ("SX", "SY"))) for k in T.KS] for p, q in ((0, 14), (14, 0))}
    if zestaw != "B":
        r["sukces"] = {f"{k}|{d}": T.zadanie(oc, "ODKRYTY", body, seed, d, k) for k in (5,) for d in widz}
    r["calosc_s"] = time.time() - t0
    f.parent.mkdir(parents=True, exist_ok=True)
    torch.save(M.stan(), str(f)[:-5] + ".pt")
    Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    return f.name


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["bieg"])
    ap.add_argument("--zestaw", default="A,B,A1000")
    ap.add_argument("--body", default="PR,KW")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--dostepne", action="store_true")
    ap.add_argument("-P", type=int, default=4)
    a = ap.parse_args()
    kat = str(T.OUT / "pilot") if a.pilot else str(T.OUT)
    Z = [(b, s, z, kat) for z in a.zestaw.split(",") for b in a.body.split(",") for s in ([T.PILOT] if a.pilot else T.SEEDY[b]) if not (z == "B" and b == "KW")]
    if a.dostepne:  # tylko jednostki, których MIX i dane już są na dysku
        Z = [z for z in Z if (Path(kat) / "wagi" / f"{z[2]}_{z[0]}_s{z[1]}_MIX.pt").exists() and (Path(kat) / f"{z[2]}_{z[0]}_s{z[1]}.json").exists() and not (Path(kat) / "odkryty" / f"{z[2]}_{z[0]}_s{z[1]}.json").exists()]
    t0 = time.time()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} odkryty {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
