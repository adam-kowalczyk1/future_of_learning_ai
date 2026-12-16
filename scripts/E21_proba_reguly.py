"""E21, próba na sucho: czy ALARM z src/analysis/nowa_os.py działa na prawdziwych błędach naszych modeli? Wagi z E19-R (dzieciństwo: tylko nachylenie 0°/14°), nowe strumienie 1000 pchnięć, BEZ nauki.
Modele: bez kontekstu (MIX 4000) i z jedną odkrytą osią (ODKRYTY 4000, c z przeszłych pchnięć). Eksploracyjne.
  python scripts/E21_proba_reguly.py [-P 5] → logs/E21/proba_reguly.json"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4 as T  # noqa: E402
import E17_4_odkryty as O  # noqa: E402
import E20 as G  # noqa: E402
from src.analysis.nowa_os import alarm  # noqa: E402

SEEDY, N = list(range(454, 466)), 1000
STR = ("stały stół 0°", "stały stół 14°", "stały stół 0°, szum kamery ×3", "jednorazowa anomalia", "nachylenie 0°/14°", "nachylenie + tarcie", "cztery zmiany naraz")


def strumien(nm, seed):
    rng, X, Y = np.random.default_rng([seed, 215, STR.index(nm)]), [], []
    for b in range(N // T.BLOK):
        deg, mu, masa, droga = dict(zip(STR, ((0, .3, 1, 1), (14, .3, 1, 1), (0, .3, 1, 1), (14 if b == 12 else 0, .3, 1, 1), (14 * (b % 2), .3, 1, 1), (14 * rng.integers(2), rng.uniform(.28, .6), 1, 1), (rng.uniform(0, 12), rng.uniform(.26, .6), np.exp(rng.uniform(np.log(.5), np.log(3))), rng.uniform(.85, 1)))))[nm]
        p = G.sw(float(deg), float(mu), float(masa))
        w = G.swiat(p, 160_000 + 1000 * seed + 40 * STR.index(nm) + b)
        w._droga = float(droga)
        if "×3" in nm:
            w.sigma = 3 * w.sigma
        x, y, _ = T.sesja(w, G.klocek(p), rng, T.BLOK)
        X.append(x); Y.append(y)
    return np.concatenate(X), np.concatenate(Y)


def jednostka(seed):
    torch.set_num_threads(1)
    mix, odk, r = T.Kon(seed, 1e-3, "MIX"), T.Kon(seed, 1e-3, "ORACLE"), {}
    for m, n in ((mix, "MIX"), (odk, "ODK")):
        m.wczytaj(torch.load(f"logs/E19/replika/wagi/s{seed}_A_{n}.pt"))
    for nm in STR:
        X, Y = strumien(nm, seed)
        L, p, c = O.wiar(odk, X, Y), np.full(9, 1 / 9), []
        for t in range(N):  # c_t wyłącznie z pchnięć sprzed t
            p = O.krok_p(p); c.append(p @ O.SI)
            p = p * np.exp(L[t] - L[t].max()); p /= p.sum()
        x, r[nm] = T.T32(X).expand(T.E_, -1, -1), {}
        for a, (M, z) in dict(bez_kontekstu=(mix, None), jedna_os=(odk, T.T32(np.array(c))[None, :, None].expand(T.E_, -1, 1))).items():
            with torch.no_grad():
                mu, lv = M.przod(x, z)
            m, s = mu.mean(0).numpy(), np.sqrt((lv.exp().mean(0) + mu.var(0)).numpy())
            al, pp = alarm(X, (Y / T.SK - m) / s, seed=seed)
            r[nm][a] = dict(alarm=bool(al), p=pp, blad=float(np.minimum(((Y / T.SK - m) ** 2).sum(1), 50).mean()))
    return r


if __name__ == "__main__":
    P = int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 5
    with Pool(P) as p:
        R = p.map(jednostka, SEEDY, chunksize=1)
    wyn = {nm: {a: dict(alarm=float(np.mean([r[nm][a]["alarm"] for r in R])), blad=float(np.mean([r[nm][a]["blad"] for r in R]))) for a in R[0][nm]} for nm in STR}
    Path("logs/E21/proba_reguly.json").write_text(json.dumps(dict(n=len(R), wyniki=wyn, surowe=R), indent=1, ensure_ascii=False))
    for nm, v in wyn.items():
        print(f"{nm:32s}", {a: (round(q["alarm"], 2), round(q["blad"], 2)) for a, q in v.items()})
