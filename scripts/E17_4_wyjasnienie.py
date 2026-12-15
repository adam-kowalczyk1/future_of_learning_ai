"""E17-4, EKSPLORACYJNIE (PREREG Iteracja 115, dopisek 5): czy ODKRYTY koduje nachylenie, czy dryf? Modele PR z zestawu A, wagi zamrożone.
  python scripts/E17_4_wyjasnienie.py bieg [--pilot] [-P 5] | analiza [--pilot]"""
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
from E17_4_falsyfikacja import dryf  # noqa: E402

PR = T.E9.PROSTOKAT
sw = lambda deg=0, mu=0.3, masa=1.0, naped=None, os_="x": dict(deg=deg, mu=mu, masa=masa, naped=naped, os=os_)
SIATKA = {f"{d}|{m}": sw(d, m) for d in (0, 7, 14) for m in (0.27, 0.30, 0.40, 0.60)}
INNE = {"masa x0,5 |0": sw(0, masa=0.5), "masa x2 |0": sw(0, masa=2.0), "masa x0,5 |14": sw(14, masa=0.5), "masa x2 |14": sw(14, masa=2.0), "naped 0,7 |0": sw(0, naped=0.7), "naped 0,7 |14": sw(14, naped=0.7), "-14": sw(-14), "bok 14": sw(14, os_="y")}
N_TEST = 200


def swiat(p, os_seed):
    zm = (T.E16.spec("stol", float(p["deg"]), p["os"]) if p["deg"] else []) + (T.E16.spec("naped", p["naped"]) if p["naped"] else [])
    k = dataclasses.replace(PR, fric=p["mu"], mass=PR.mass * p["masa"])
    return T.E15.Ukryty(k, seed=os_seed, zmiany=zm, lata=False), k


def jednostka(a):
    seed, kat = a
    torch.set_num_threads(1)
    kat = Path(kat)
    f = kat / "wyjasnienie" / f"PR_s{seed}.json"
    if f.exists():
        return f.name
    t0 = time.time()
    mix, odk = T.Kon(seed, 1e-3, "MIX"), T.Kon(seed, 1e-3, "ORACLE")
    mix.wczytaj(torch.load(kat / "wagi" / f"A_PR_s{seed}_MIX.pt")); odk.wczytaj(torch.load(kat / "odkryty" / f"A_PR_s{seed}.pt"))
    znak = float(np.sign(np.diff([json.loads((kat / "odkryty" / f"A_PR_s{seed}.json").read_text())["srednie_c"][d] for d in ("0", "14")])[0]))
    r = dict(seed=seed, swiaty={})
    for j, (nm, p) in enumerate({**SIATKA, **INNE}.items()):
        w, k = swiat(p, 100_000 + 100 * seed + j)
        X, Y = T.E16.sonda(w, k, np.random.default_rng([seed, 230, j]), N_TEST)
        g = np.random.default_rng([seed, 231, j])
        S = [T.sesja(w, k, g, T.KMAX)[:2] for _ in range(T.N_SESJI)]
        HX, HY = np.array([s[0] for s in S]), np.array([s[1] for s in S])
        L = O.wiar(odk, HX, HY)
        c = {q: O.filtr(L[:, :q]) @ O.SI for q in (5, 20)}
        r["swiaty"][nm] = dict(c5=(znak * c[5]).tolist(), c20=(znak * c[20]).tolist(), dryf=float(dryf(HX, HY).mean() * 50), maks_m=float(np.hypot(*HY.reshape(-1, 3)[:, :2].T).max()), MIX=float(np.minimum(((mix(X)[0] - Y) / T.SK) ** 2 @ np.ones(3), 50).mean()),
                               c=_blad(odk, X, Y, c[5]), najlepsze=float(min(_blad(odk, X, Y, [v]) for v in O.SI)), najlepsze_c=float(znak * O.SI[int(np.argmin([_blad(odk, X, Y, [v]) for v in O.SI]))]))
    r["calosc_s"] = time.time() - t0
    f.parent.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    return f.name


@torch.no_grad()
def _blad(M, X, Y, cs):
    """Średni błąd na odłożonych pchnięciach dla listy wartości kontekstu."""
    x, y = T.T32(X).expand(T.E_, -1, -1), Y / T.SK
    return float(np.mean([np.minimum(((M.przod(x, torch.full((T.E_, x.shape[1], 1), float(c)))[0].mean(0).numpy() - y) ** 2).sum(1), 50).mean() for c in cs]))


def analiza(pilot):
    import glob
    from E17_4_analiza import ci, wzgl
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(T.OUT / ("pilot/" if pilot else "") / "wyjasnienie/PR_s*.json")))]
    q = lambda r, s, k: float(np.mean(r["swiaty"][s][k]))
    r2 = lambda x, y: float(np.corrcoef(x, y)[0, 1] ** 2)
    kat, dr = [], []
    for r in R:
        c = [q(r, s, "c20") for s in SIATKA]
        kat.append(r2([p["deg"] for p in SIATKA.values()], c)); dr.append(r2([q(r, s, "dryf") for s in SIATKA], c))
    o = dict(n=len(R), R2_kat=ci(kat), R2_dryf=ci(dr), R2_dryf_minus_kat=ci(np.array(dr) - np.array(kat)), c_14st_tarcie027_minus_060=ci([q(r, "14|0.27", "c20") - q(r, "14|0.6", "c20") for r in R]),
             swiaty={s: dict(c20=ci([q(r, s, "c20") for r in R]), c5=ci([q(r, s, "c5") for r in R]), dryf_mm=ci([q(r, s, "dryf") for r in R]), c_wobec_MIX=wzgl([np.log(q(r, s, "c") / q(r, s, "MIX")) for r in R]), najlepsze_wobec_MIX=wzgl([np.log(q(r, s, "najlepsze") / q(r, s, "MIX")) for r in R]), najlepsze_c=ci([q(r, s, "najlepsze_c") for r in R]), blad_MIX=ci([q(r, s, "MIX") for r in R]), maks_m=max(r["swiaty"][s]["maks_m"] for r in R)) for s in R[0]["swiaty"]})
    o["c_zmiana_masa_0"] = ci([q(r, "masa x2 |0", "c20") - q(r, "masa x0,5 |0", "c20") for r in R]); o["c_zmiana_naped_0"] = ci([q(r, "naped 0,7 |0", "c20") - q(r, "0|0.3", "c20") for r in R])
    o["H_dryf"] = bool(o["R2_dryf_minus_kat"][1] > 0 and o["c_14st_tarcie027_minus_060"][1] > 0)
    Path("logs/E17/analiza_e174_wyjasnienie" + ("_pilot" if pilot else "") + ".json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    for k, v in o.items():
        if k != "swiaty":
            print(k, np.round(v, 3).tolist() if isinstance(v, list) else v)
    for s, v in o["swiaty"].items():
        print(f"{s:14s} c20 {v['c20'][0]:+.2f} [{v['c20'][1]:+.2f}; {v['c20'][2]:+.2f}] dryf {v['dryf_mm'][0]:+.1f} mm | błąd MIX {v['blad_MIX'][0]:.2f}, z c {100 * v['c_wobec_MIX'][0]:+.0f}% [{100 * v['c_wobec_MIX'][1]:+.0f}; {100 * v['c_wobec_MIX'][2]:+.0f}], najlepsze c {100 * v['najlepsze_wobec_MIX'][0]:+.0f}% (c = {v['najlepsze_c'][0]:+.2f}) maks {v['maks_m']:.2f} m")


if __name__ == "__main__":
    pilot = "--pilot" in sys.argv
    if sys.argv[1] == "analiza":
        sys.exit(analiza(pilot))
    kat, P = str(T.OUT / "pilot") if pilot else str(T.OUT), int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 5
    Z, t0 = [(s, kat) for s in ([T.PILOT] if pilot else T.SEEDY["PR"][:12])], time.time()
    with Pool(P) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} wyjaśnienie {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
