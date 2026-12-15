"""E17-4, EKSPLORACYJNIE (PREREG Iteracja 115, dopisek 3): czy kontekst odkryty na prostokącie działa po zmianie obiektu? Modele PR z zestawu A, wagi zamrożone.
  python scripts/E17_4_obiekt.py bieg [--pilot] [-P 5]"""
import dataclasses
import hashlib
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

PR, KW = T.E9.PROSTOKAT, T.E9.KWADRAT
r = dataclasses.replace
# sym = 2 także dla kwadratu: wejście modelu prostokąta zna tylko tę symetrię
OBIEKTY = dict(szorstki_ciezszy=r(PR, mass=0.2, fric=0.45), mniejszy=r(PR, half=tuple(0.8 * h for h in PR.half[:2]) + (PR.half[2],)), sliski=r(PR, fric=0.27), kwadrat=r(KW, sym=2))
ARMS = ("MIX", "ORACLE", "BAYES", "EST", "ENC", "ODKRYTY")


def dane(seed, ob, deg):
    f = T.OUT / "dane" / f"PR_s{seed}_obiekt_{ob}_{deg}.npz"
    if not f.exists():
        k, j = OBIEKTY[ob], list(OBIEKTY).index(ob)
        w = [T.E15.Ukryty(k, seed=40_000 + 100 * seed + 10 * j + deg + p, zmiany=T.E16.spec("stol", float(deg), "x") if deg else [], lata=False) for p in (0, 5000)]
        X, Y = T.E16.sonda(w[0], k, np.random.default_rng([seed, 178, j, deg]), T.N_TEST)
        g = np.random.default_rng([seed, 179, j, deg])
        S = [T.sesja(w[1], k, g, T.KMAX)[:2] for _ in range(T.N_SESJI)]
        T.zapisz_npz(f, X=X, Y=Y, SX=np.array([s[0] for s in S]), SY=np.array([s[1] for s in S]))
    return T.E16.lad(f)


class Oc(T.Oceniacz):
    def model(s, arm):
        return s.mod["ORACLE" if arm == "BAYES" else arm]

    def z(s, arm, deg, HX, HY):
        if arm != "ODKRYTY":
            return super().z(arm, deg, HX, HY)
        c = O.filtr(O.wiar(s.mod["ODKRYTY"], HX, HY)) @ O.SI if HX.shape[1] else np.zeros(len(HX))
        return T.T32(c)[None, :, None].expand(T.E_, -1, 1)


def skrot(mod):
    h = hashlib.sha256()
    for M in mod.values():
        for p in M.parametry:
            h.update(p.detach().numpy().tobytes())
    return h.hexdigest()


def auc(a, b):
    """P(b > a) + ½P(b = a)."""
    return float(np.mean((b[:, None] > a[None]) + 0.5 * (b[:, None] == a[None])))


def jednostka(a):
    seed, kat = a
    torch.set_num_threads(1)
    f = Path(kat) / "obiekt" / f"PR_s{seed}.json"
    if f.exists():
        return f.name
    t0, mod = time.time(), {}
    for nm in ("MIX", "ORACLE", "EST", "ENC"):
        mod[nm] = T.Kon(seed, 1e-3, nm)
        mod[nm].wczytaj(torch.load(Path(kat) / "wagi" / f"A_PR_s{seed}_{nm}.pt"))
    mod["ODKRYTY"] = T.Kon(seed, 1e-3, "ORACLE")
    mod["ODKRYTY"].wczytaj(torch.load(Path(kat) / "odkryty" / f"A_PR_s{seed}.pt"))
    h0 = skrot(mod)
    znak = np.sign(np.diff([json.loads((Path(kat) / "odkryty" / f"A_PR_s{seed}.json").read_text())["srednie_c"][d] for d in ("0", "14")])[0])
    r = dict(seed=seed, obiekty={})
    for ob in (None, *OBIEKTY):
        D = {d: T.ocenowe("PR", seed, d) if ob is None else dane(seed, ob, d) for d in (0, 14)}
        oc = Oc(mod, D, "A", seed)
        B = {arm: {str(d): [oc.blad(arm, d, D[d]["SX"][:, :k], D[d]["SY"][:, :k]) for k in T.KS] for d in D} for arm in ARMS}
        c = {d: [oc.z("ODKRYTY", d, D[d]["SX"][:, :k], D[d]["SY"][:, :k])[0, :, 0].numpy() * znak for k in T.KS] for d in D}
        r["obiekty"][ob or "prostokat_z_nauki"] = dict(blad=B, auc=[auc(x, y) for x, y in zip(c[0], c[14])], maks_przesuniecie_m=float(max(np.hypot(*D[d]["Y"][:, :2].T).max() for d in D)))
    assert skrot(mod) == h0, "wagi zmieniły się w ocenie"
    r.update(wagi_zamrozone=True, calosc_s=time.time() - t0)
    f.parent.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    return f.name


if __name__ == "__main__":
    pilot = "--pilot" in sys.argv
    kat, P = str(T.OUT / "pilot") if pilot else str(T.OUT), int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 5
    Z, t0 = [(s, kat) for s in ([T.PILOT] if pilot else T.SEEDY["PR"])], time.time()
    with Pool(P) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} obiekt {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
