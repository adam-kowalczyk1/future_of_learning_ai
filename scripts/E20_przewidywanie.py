"""E20, część drugorzędna (PREREG Iteracja 120, dopisek 2): błąd przewidywania w nowych światach po k = 0…20 pchnięciach diagnostycznych. Wagi z biegu głównego, bez nauki poza ramieniem D.
A (bez kontekstu), B (ODKRYTY), E (prosta statystyka), D (adaptacja wag, cztery szybkości uczenia), C (najlepsze stałe c), SPEC (uczona od zera w tym świecie); budżety 200–4000 (D, E: 1000 i 4000).
  python scripts/E20_przewidywanie.py [--pilot] [-P 5]"""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E20 as G  # noqa: E402

T, O = G.T, G.O
KS, N_SES, LR_D = (0, 1, 2, 5, 10, 20), 10, (0.3, 1.0, 3.0, 10.0)


def jednostka(a):
    seed, out = a
    torch.set_num_threads(1)
    f = Path(out) / "przewidywanie" / f"s{seed}.json"
    if f.exists():
        return f.name
    t0, (mod, _), r = time.time(), G.dziecinstwo(seed, out), dict(seed=seed, blad={}, c={}, skala={})
    for j, (nm, p) in enumerate(G.SWIATY.items()):
        kl = G.klocek(p)
        X, Y = T.E16.sonda(G.swiat(p, 110_000 + 100 * seed + j), kl, np.random.default_rng([seed, 240, j]), 200)  # te same odłożone pchnięcia co w biegu głównym
        w, rng = G.swiat(p, 150_000 + 100 * seed + j), np.random.default_rng([seed, 248, j])
        S = [T.sesja(w, kl, rng, max(KS))[:2] for _ in range(N_SES)]
        x, y = T.T32(X).expand(T.E_, -1, -1), Y / T.SK

        @torch.no_grad()
        def e(M, c=None):
            mu = M.przod(x, None if c is None else torch.full((T.E_, len(X), 1), float(c)))[0].mean(0).numpy()
            return float(np.minimum(((mu - y) ** 2).sum(1), 50).mean())
        b, cc = {}, {}
        for bud, m in mod.items():
            b[f"A{bud}"] = e(m["mix"])
            ec = [e(m["odk"], c) for c in O.SI]
            b[f"C{bud}"], cc[f"C{bud}"] = min(ec), float(O.SI[int(np.argmin(ec))])
            for k in KS:
                cs = [float(O.filtr(O.wiar(m["odk"], sx[None, :k], sy[None, :k]))[0] @ O.SI) if k else 0.0 for sx, sy in S]
                b[f"B{bud}|{k}"], cc[f"B{bud}|{k}"] = float(np.mean([e(m["odk"], c) for c in cs])), float(np.mean(cs))
            if bud in (1000, 4000):
                prosta = G.skala_c(lambda u, v, m=m: G.reszta_x(m["mix"], u, v), m["X"], m["Y"], m["c"])
                for k in KS[1:]:
                    b[f"E{bud}|{k}"] = float(np.mean([e(m["odk"], float(prosta(sx[None, :k], sy[None, :k])[0])) for sx, sy in S]))
                for q in LR_D:
                    D, ek = G.Adaptacja(m["mix"], m["X"], m["Y"], T.E15.lr_body("PR") * q), {k: [] for k in KS[1:]}
                    for sx, sy in S:
                        D.reset()
                        for t in range(max(KS)):
                            D.obserwuj(sx[t], sy[t])
                            if t + 1 in ek:
                                ek[t + 1].append(e(D.M))
                    b.update({f"D{bud}×{q}|{k}": float(np.mean(v)) for k, v in ek.items()})
        b["SPEC1000"] = e(G.specjalista(seed, j, p, out))
        r["blad"][nm], r["c"][nm], r["skala"][nm] = b, cc, float((y ** 2).sum(1).mean())
    r["czas_s"] = time.time() - t0
    f.parent.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    return f.name


if __name__ == "__main__":
    if "--pilot" in sys.argv:
        Z = [(G.PILOT, str(G.OUT / "pilot2"))]
    else:
        Z = [(s, str(G.OUT)) for s in G.SEEDY]
    t0 = time.time()
    with Pool(5) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} E20 przewidywanie {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
