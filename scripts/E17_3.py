"""E17-3 (PREREG Iteracja 114): czy ten sam model opisuje naraz stary świat i stół 14°? Specjaliści, SEQ (stary → stół), MIX (te same prezentacje, przetasowane); warunkowo ORACLE (identyfikator świata) i KTRL9.
Tylko symulacja, Mac. Wynik jednostki w logs/E17/e173/<body>_s<seed>.json, zapis po każdej ocenie, wznowienie pomija gotowe.
Wariant „ogr” (główny, dopisek 1): przesunięcie klocka w zapisanym skutku najwyżej 0,15 m; „surowe”: skutki bez zmian (jak E16–E17, zjazdy klocka z łaty o małym tarciu nawet 40 m).
  python scripts/E17_3.py bieg --etap a|b [--wariant ogr|surowe] [--pilot] [-P 5]"""
import argparse
import copy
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
from E16 import E15, E9  # noqa: E402

OUT = Path("logs/E17/e173")
LIMIT = 0.15  # m; największe przesunięcie w starym świecie w pilocie: 0,137 m
_skutek = E9.skutek
STOL = "e171_stol14"
SW = {"stary": None, "stol": STOL}
IDW = {"stary": -1.0, "stol": 1.0}
SEEDY, PILOT = list(range(44, 56)), 100
E_, B_ = 5, 64
K, K300, N300 = 24000, 3600, 300
N_TEST, N_CELOW = 400, 200
SIATKA = (0, 1000, 2000, 4000, 8000, 16000, 24000, 24100, 24250, 24500, 25000, 26000, 28000, 32000, 40000, 48000)


def skutek_ogr(przed, po, phi, sym):
    """Skutek pchnięcia z długością przesunięcia ograniczoną do LIMIT (kierunek i obrót bez zmian)."""
    y = _skutek(przed, po, phi, sym)
    r = np.linalg.norm(y[..., :2], axis=-1, keepdims=True)
    return np.concatenate([y[..., :2] * np.minimum(1.0, LIMIT / np.maximum(r, 1e-12)), y[..., 2:]], -1)


def kat(wariant, pilot):
    k = OUT if wariant == "ogr" else OUT / "surowe"
    return k / "pilot" if pilot else k


# ---------------------------------------------------------------- dane
def zbierz(body, seed, sw, wariant="ogr"):
    """2000 własnych pchnięć od losowych wag regułą dzieciństwa K0 (E15.faza1) w świecie sw. Zapis: X, Y (jednostki SK)."""
    f = OUT / ("dane_ogr" if wariant == "ogr" else "dane") / f"{body}_s{seed}_{sw}.npz"
    if not f.exists():
        E17.swiaty()
        orig = E9.Pchanie
        E9.Pchanie = lambda k, seed, lata: E15.Ukryty(k, seed=seed, zmiany=E15.ZMIANY.get(SW[sw], []), lata=lata)
        try:
            M, _, czas = E15.faza1("K0", body, seed)
        finally:
            E9.Pchanie = orig
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez(str(f) + ".tmp.npz", X=np.array(M.X), Y=np.array(M.Y), czas=czas)
        os.replace(str(f) + ".tmp.npz", f)
    d = E16.lad(f)
    return d["X"], d["Y"], float(d["czas"])


def odlozone(body, seed, sw):
    """400 odłożonych losowych pchnięć z losowych stanów (osobne ziarna, nigdy w treningu)."""
    E17.swiaty()
    w, k = E15.swiat(body, seed, SW[sw], 6500 + 10 * seed + list(SW).index(sw))
    return E16.sonda(w, k, np.random.default_rng([seed, 173, list(SW).index(sw)]), N_TEST)


def prezentacje(body, seed, n_o, n_t):
    """Numery przykładów [krok, sieć, wsad] w połączonym zbiorze (stary 0..n_o−1, stół n_o..): SEQ, MIX = te same prezentacje przetasowane osobno dla każdej sieci; to samo dla zestawu 300."""
    g = torch.Generator().manual_seed(1_730_000 + 10 * seed + (body == "PR"))
    stary = torch.randint(n_o, (K, E_, B_), generator=g)
    stol = n_o + torch.randint(n_t, (K, E_, B_), generator=g)
    stol300 = n_o + torch.randint(min(N300, n_t), (K300, E_, B_), generator=g)

    def tasuj(a):
        n = a.shape[0] * B_
        return torch.stack([a[:, e].reshape(-1)[torch.randperm(n, generator=g)].reshape(-1, B_) for e in range(E_)], 1)
    seq, seq300 = torch.cat([stary, stol]), torch.cat([stary, stol300])
    return dict(stary=stary, stol=stol, stol300=stol300, SEQ=seq, MIX=tasuj(seq), SEQ300=seq300, MIX300=tasuj(seq300))


# ---------------------------------------------------------------- model
class Mod(E9.Model):
    """Model E9 trenowany offline na podanych prezentacjach. wej9: None | 'id' (prawdziwy świat) | 'stale' (+1)."""

    def __init__(s, seed, lr, wej9=None):
        super().__init__(seed, lr)
        s.wej9, s.swiat = wej9, None
        if wej9:  # wagi wspólne identyczne jak w modelu 8-wejściowym, nowy wiersz z osobnego generatora
            nowy = torch.randn(E_, 1, 64, generator=torch.Generator().manual_seed(seed + 9)) / 9 ** 0.5
            s.Z.W[0] = torch.nn.Parameter(torch.cat([s.Z.W[0].detach(), nowy], 1))
            s.opt = torch.optim.Adam(s.Z.parameters(), lr=lr)

    def _we(s, F, idw):
        F = np.atleast_2d(F)
        if not s.wej9:
            return F
        return np.column_stack([F, np.broadcast_to(1.0 if s.wej9 == "stale" else idw, len(F))])

    def __call__(s, F):
        return super().__call__(s._we(F, IDW[s.swiat] if s.wej9 == "id" else None))

    def trenuj(s, X, Y, W, idx, zapis=None, start=0):
        for i in range(len(idx) + 1):
            if zapis is not None and start + i in SIATKA:
                zapis(start + i)
            if i == len(idx):
                break
            j = idx[i]
            mu, lv = s.Z(X[j])
            loss = (W.gather(1, j)[..., None] * 0.5 * (lv + (Y[j] - mu) ** 2 / lv.exp())).mean()
            s.opt.zero_grad(); loss.backward(); s.opt.step()
        return s


def blad(M, sw, test):
    M.swiat = sw
    X, Y = test[sw]
    r = M(X)[0] - Y
    bez = np.linalg.norm(Y[:, :2], axis=1) < LIMIT - 1e-6  # pchnięcia bez zjazdu klocka
    return dict(blad_bez_zjazdow=float(np.minimum(((r[bez] / E16.SK) ** 2).sum(1), 50.0).mean()), n_zjazdow=int((~bez).sum()), blad=float(np.minimum(((r / E16.SK) ** 2).sum(1), 50.0).mean()), mm=float(np.linalg.norm(r[:, :2], axis=1).mean() * 1e3), deg=float(np.abs(np.degrees(r[:, 2])).mean()))


def sukces(M, body, seed, sw):
    M.swiat = sw
    we, k = E15.swiat(body, seed, SW[sw], 8000 + seed)
    we.rng = np.random.default_rng([seed, 0, 91])
    o = E9.ocen(lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, k.sym))[0], we, E15.cele15(body, seed, N_CELOW), np.random.default_rng([seed, 0, 92]), k.sym, E15.KRYT)
    return dict(sukces=o["sukces"], pchniec_na_cel=o["pchniec_na_cel"], mm_koniec=o["blad_mm"], deg_koniec=o["blad_deg"])


# ---------------------------------------------------------------- jednostka
def jednostka(a):
    body, seed, etap, wariant, out = a
    torch.set_num_threads(1)
    E9.skutek = skutek_ogr if wariant == "ogr" else _skutek
    f = Path(out) / f"{body}_s{seed}.json"
    r = json.loads(f.read_text()) if f.exists() else dict(body=body, seed=seed, ramiona={}, krzywe={}, czasy={})
    if r["czasy"].get(f"etap_{etap}"):
        return f.name
    t0 = time.time()

    def zapisz():
        f.parent.mkdir(parents=True, exist_ok=True)
        Path(str(f) + ".tmp").write_text(json.dumps(r))
        os.replace(str(f) + ".tmp", f)
    D = {sw: zbierz(body, seed, sw, wariant) for sw in SW}
    n_o, n_t = len(D["stary"][0]), len(D["stol"][0])
    X8 = np.concatenate([D["stary"][0], D["stol"][0]])
    idw = np.r_[np.full(n_o, IDW["stary"]), np.full(n_t, IDW["stol"])]
    Y = torch.tensor(np.concatenate([D["stary"][1], D["stol"][1]]), dtype=torch.float32)
    W = torch.tensor(np.random.default_rng([seed, 173, 9]).poisson(1.0, (n_o + n_t, E_)).T.copy(), dtype=torch.long)
    test = {sw: odlozone(body, seed, sw) for sw in SW}
    r.update(wariant=wariant, zjazdy_w_treningu={sw: int((np.linalg.norm(D[sw][1][:, :2] * E16.SK[:2], axis=1) >= LIMIT - 1e-6).sum()) for sw in SW}, przejscia=dict(stary=n_o, stol=n_t, stol300=min(N300, n_t)), n_test={sw: len(test[sw][0]) for sw in SW}, zbieranie_s={sw: D[sw][2] for sw in SW})
    P, lr = prezentacje(body, seed, n_o, n_t), E15.lr_body(body)

    def ramie(nm, M, idx, krzywa=False, start=0, ocen=True):
        """Trenuje M i ocenia w obu światach; gotowe ramię wczytuje z dysku."""
        fp = Path(out) / "wagi" / f"{body}_s{seed}_{nm}.pt"
        if fp.exists():
            z = torch.load(fp, weights_only=False)
            M.Z.load_state_dict(z["Z"]); M.opt.load_state_dict(z["opt"])
        else:
            t1, kr = time.time(), r["krzywe"].get("stary", {}).copy() if start else {}
            zap = (lambda t: kr.__setitem__(str(t), {sw: blad(M, sw, test)["blad"] for sw in SW})) if krzywa else None
            M.trenuj(torch.tensor(M._we(X8, idw), dtype=torch.float32), Y, W, idx, zap, start)
            if krzywa:
                r["krzywe"][nm] = kr
            r["czasy"][f"trening_{nm}"] = time.time() - t1
            zapisz()
            fp.parent.mkdir(parents=True, exist_ok=True)
            torch.save(dict(Z=M.Z.state_dict(), opt=M.opt.state_dict()), str(fp) + ".tmp")
            os.replace(str(fp) + ".tmp", fp)
        R = r["ramiona"].setdefault(nm, dict(kroki=start + len(idx), parametry_na_siec=sum(p.numel() for p in M.Z.parameters()) // E_))
        for sw in SW:
            if sw not in R:
                R[sw] = blad(M, sw, test)
                if ocen:
                    t1 = time.time()
                    R[sw].update(sukces(M, body, seed, sw), czas_oceny_s=time.time() - t1)
                zapisz()
        return M

    if etap == "a":
        So = ramie("stary", Mod(seed, lr), P["stary"], krzywa=True)
        ramie("stol", Mod(seed, lr), P["stol"])
        ramie("SEQ", copy.deepcopy(So), P["stol"], krzywa=True, start=K)
        ramie("MIX", Mod(seed, lr), P["MIX"], krzywa=True)
        ramie("stol300", Mod(seed, lr), P["stol300"])
        ramie("SEQ300", copy.deepcopy(So), P["stol300"], start=K)
        ramie("MIX300", Mod(seed, lr), P["MIX300"])
        g = torch.Generator().manual_seed(1_740_000 + 10 * seed + (body == "PR"))
        ramie("stary48", copy.deepcopy(So), torch.randint(n_o, (K, E_, B_), generator=g), start=K, ocen=False)
        St = Mod(seed, lr)
        z = torch.load(Path(out) / "wagi" / f"{body}_s{seed}_stol.pt", weights_only=False)
        St.Z.load_state_dict(z["Z"]); St.opt.load_state_dict(z["opt"])
        ramie("stol48", St, n_o + torch.randint(n_t, (K, E_, B_), generator=g), start=K, ocen=False)
    else:
        ramie("ORACLE", Mod(seed, lr, "id"), P["MIX"], krzywa=True)
        ramie("KTRL9", Mod(seed, lr, "stale"), P["MIX"], krzywa=True)
    r["czasy"][f"etap_{etap}"] = time.time() - t0
    r["rss_mb"] = max(r.get("rss_mb", 0), E17.rss_mb())
    zapisz()
    return f.name


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["bieg"])
    ap.add_argument("--etap", choices=["a", "b"], required=True)
    ap.add_argument("--wariant", choices=["ogr", "surowe"], default="ogr")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args()
    out = str(kat(a.wariant, a.pilot))
    Z = [(b, s, a.etap, a.wariant, out) for s in ([PILOT] if a.pilot else SEEDY) for b in ("KW", "PR")]
    t0 = time.time()
    with Pool(a.P) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} {a.wariant} etap {a.etap}: {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
