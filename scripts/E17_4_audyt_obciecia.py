"""E17-4, kontrola (b) z PREREG Iteracja 115: czy ograniczenie zjazdów do 0,15 m w E17-3 było poprawne i czy zdradza świat. Istniejące dane i modele E17-3, bez nowych pchnięć. → logs/E17/e174/audyt_obciecia.json"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_3 as T  # noqa: E402

E9, E15, E16, STOL, SK = T.E9, T.E15, T.E16, T.E15.STOL, T.E16.SK
torch.set_num_threads(5)


def do_krawedzi(X, Y):
    """Droga środka klocka wzdłuż zapisanego kierunku przesunięcia do granicy dozwolonego obszaru stołu [m]."""
    p = np.stack([X[:, 0] * 0.12, X[:, 1] * 0.055 - 0.195], 1)
    c, s = X[:, 2], X[:, 3]
    v = np.stack([Y[:, 0] * c - Y[:, 1] * s, Y[:, 0] * s + Y[:, 1] * c], 1)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    lo, hi = np.array([STOL[0], STOL[2]]), np.array([STOL[1], STOL[3]])
    with np.errstate(divide="ignore"):
        t = np.where(v > 0, (hi - p) / v, (lo - p) / v)
    return np.maximum(t.min(1), 0), v


def logp(M, X, Y, idw):
    x = torch.tensor(np.column_stack([X, np.full(len(X), idw)]), dtype=torch.float32).expand(5, -1, -1)
    with torch.no_grad():
        mu, lv = M.Z(x)
    y = torch.tensor(Y / SK, dtype=torch.float32)
    return torch.logsumexp((-0.5 * (lv + (y - mu) ** 2 / lv.exp())).sum(-1), 0).numpy()


kr, kier, n_obc, n_all, R = [], [], {}, {}, []
E9.skutek = T.skutek_ogr
for body in ("PR", "KW"):
    for seed in T.SEEDY:
        for sw in T.SW:
            X, Y, _ = T.zbierz(body, seed, sw)
            Y = Y * SK
            o = np.linalg.norm(Y[:, :2], axis=1) >= T.LIMIT - 1e-6
            n_obc[sw], n_all[sw] = n_obc.get(sw, 0) + int(o.sum()), n_all.get(sw, 0) + len(X)
            if o.any():
                k, v = do_krawedzi(X[o], Y[o])
                kr += k.tolist(); kier += v[:, 0].tolist()
        M = T.Mod(seed, E15.lr_body(body), "id")
        M.Z.load_state_dict(torch.load(T.OUT / "wagi" / f"{body}_s{seed}_ORACLE.pt", weights_only=False)["Z"])
        rng = np.random.default_rng(seed)
        for sw in T.SW:
            X, Y = T.odlozone(body, seed, sw)
            d = logp(M, X, Y, 1.0) - logp(M, X, Y, -1.0)  # > 0: stół
            if sw == "stary":
                d = -d
            o = np.linalg.norm(Y[:, :2], axis=1) >= T.LIMIT - 1e-6
            w = dict(body=body, seed=seed, swiat=sw, obciete=int(o.sum()), zysk_mediana_obciete=float(np.median(d[o])) if o.any() else None, zysk_mediana_reszta=float(np.median(d[~o])))
            for nm, pula in (("wszystkie", d), ("bez_obcietych", d[~o])):
                for k in (1, 5, 20):
                    w[f"traf_{nm}_{k}"] = float((pula[rng.integers(len(pula), size=(2000, k))].sum(1) > 0).mean())
            R.append(w)
kr, kier = np.array(kr), np.array(kier)
sr = lambda b, c: float(np.mean([r[c] for r in R if r["body"] == b]))
out = dict(obciete=n_obc, przejscia=n_all, kierunek_w_dol_stolu=float((kier > 0.9).mean()), do_krawedzi_m=dict(zip(("p10", "mediana", "p90", "maks"), np.percentile(kr, [10, 50, 90, 100]).round(4).tolist())), odsetek_krawedz_blizej_niz_015=float((kr < T.LIMIT).mean()),
           zysk_obciete=float(np.mean([r["zysk_mediana_obciete"] for r in R if r["zysk_mediana_obciete"] is not None])), trafnosc={b: {c: sr(b, c) for c in R[0] if c.startswith("traf")} for b in ("PR", "KW")}, jednostki=R)
Path("logs/E17/e174/audyt_obciecia.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps({k: v for k, v in out.items() if k != "jednostki"}, indent=1, ensure_ascii=False))
