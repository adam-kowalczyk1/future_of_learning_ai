"""E14 — analiza zgodna z prerejestracją (Iteracja 107).
Dla każdej komórki (ramię, rotacja, pula N, ziarno) i każdej warstwy T1, T2, T3a, T3b, T4 (+ G⁺ opisowo):
  ruchy do kryterium (31 = brak w 30) i odsetek wygranych; różnica względem TREN_BEZ_LAMP z TEJ SAMEJ komórki i TYCH SAMYCH gier
  (zysk = ruchy odniesienia − ruchy ramienia; > 0 = ramię lepsze).
Bootstrap sparowany po ziarnach: losujemy ziarna (każde z całą krzywą po N i z obiema porównywanymi ramionami).
Główne kryterium krzywej: interakcja ramię × pula — nachylenie zysku (A − B) od log10 N, na nowych prawach razem (T1–T4).
  python scripts/E14_analiza.py logs/E14/main/*.json"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

WARSTWY, NOWE = ("T0", "T1", "T2", "T3a", "T3b", "T4", "G+"), ("T1", "T2", "T3a", "T3b", "T4")
ROWNOWAZNOSC = 0.5  # [ruchy na dekadę N] — ODRZUCONE tylko, gdy cały przedział 95% interakcji leży w ±0,5


def miary(gry, k):
    x = [31 if g["kryterium"] is None else g["kryterium"] for g in gry if g["warstwa"] == k]
    return (float(np.mean(x)), float(np.mean([v < 31 for v in x]))) if x else (np.nan, np.nan)


def wczytaj(pliki):
    """kom[(ramię, rot, N, ziarno)] = {warstwa: (ruchy, wygrane, zysk względem TREN_BEZ_LAMP)}."""
    kom = {}
    for p in pliki:
        z = json.loads(Path(p).read_text())
        o = Path(p).parent / f"odn_r{z['rot']}_N{z['N']}_s{z['seed']}.json"
        ref = json.loads(o.read_text())["TREN_BEZ_LAMP"] if o.exists() else None
        d = {}
        for k in WARSTWY:
            r, w = miary(z["gry"], k)
            d[k] = (r, w, (miary(ref, k)[0] - r) if ref else np.nan)
        kom[z["ramie"], z["rot"], z["praw_w_puli"], z["seed"]] = d
    return kom


def zysk_nowe(d):
    return np.nanmean([d[k][2] for k in NOWE])


def nachylenie(Ns, y):
    ok = ~np.isnan(y)
    return np.polyfit(np.log10(np.array(Ns)[ok]), y[ok], 1)[0] if ok.sum() >= 2 else np.nan


def interakcja(kom, a, b, B=4000, seed=0):
    """Nachylenie od log10 N różnicy zysków (a − b) na nowych prawach; bootstrap po ziarnach (rotacja × ziarno), parami."""
    ziarna = sorted({(r, s) for (q, r, n, s) in kom if q == a and any((b, r, n2, s) in kom for n2 in [n])})
    Ns = sorted({n for (q, r, n, s) in kom if q == a})

    def stat(zs):
        y = np.array([np.nanmean([zysk_nowe(kom[a, r, n, s]) - zysk_nowe(kom[b, r, n, s]) for r, s in zs if (a, r, n, s) in kom and (b, r, n, s) in kom]) for n in Ns])
        return nachylenie(Ns, y)
    if not ziarna or len(Ns) < 2:
        return None
    rng = np.random.default_rng(seed)
    bs = [stat([ziarna[i] for i in rng.integers(len(ziarna), size=len(ziarna))]) for _ in range(B)]
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    werdykt = "POTWIERDZONE" if lo > 0 else ("ODRZUCONE" if -ROWNOWAZNOSC < lo and hi < ROWNOWAZNOSC else "NIEROZSTRZYGNIĘTE")
    # nachylenie > 0: przewaga a nad b rośnie z pulą (a poprawia się szybciej)
    return dict(nachylenie=float(stat(ziarna)), przedzial95=[float(lo), float(hi)], ziaren=len(ziarna), wielkosci_puli=Ns, werdykt=werdykt)


def wzgledem_odniesienia(kom, a, B=4000, seed=0):
    """Dla każdego N i warstwy: średni zysk ramienia względem TREN_BEZ_LAMP z przedziałem bootstrap po ziarnach."""
    out = {}
    for n in sorted({n for (q, r, n, s) in kom if q == a}):
        zs = [(r, s) for (q, r, nn, s) in kom if q == a and nn == n]
        rng = np.random.default_rng(seed)
        for k in NOWE:
            v = np.array([kom[a, r, n, s][k][2] for r, s in zs])
            bs = [np.nanmean(v[rng.integers(len(v), size=len(v))]) for _ in range(B)]
            lo, hi = np.nanpercentile(bs, [2.5, 97.5])
            out[f"N={n} {k}"] = dict(zysk=float(np.nanmean(v)), przedzial95=[float(lo), float(hi)], wygranych=float(np.nanmean([kom[a, r, n, s][k][1] for r, s in zs])),
                                    werdykt="lepsze od odniesienia" if lo > 0 else ("gorsze" if hi < 0 else "nierozstrzygnięte"))
    return out


def main(pliki):
    kom = wczytaj(pliki)
    ramiona = sorted({q for q, *_ in kom})
    out = dict(komorek=len(kom), wzgledem_TREN_BEZ_LAMP={a: wzgledem_odniesienia(kom, a) for a in ramiona},
               interakcja={f"{a}-B": interakcja(kom, a, "B") for a in ramiona if a not in ("B", "B_sw")})
    print("ruchy do kryterium / odsetek wygranych (średnio po ziarnach)")
    for (a, n) in sorted({(q, n) for q, r, n, s in kom}):
        zs = [(r, s) for q, r, nn, s in kom if q == a and nn == n]
        print(f"{a:3s} N={n:<4d}", "  ".join(f"{k}: {np.nanmean([kom[a, r, n, s][k][0] for r, s in zs]):4.1f}/{np.nanmean([kom[a, r, n, s][k][1] for r, s in zs]):.2f}" for k in WARSTWY), f"({len(zs)} ziaren)")
    for k, v in out["interakcja"].items():
        print("interakcja", k, v)
    return out


if __name__ == "__main__":
    o = main(sys.argv[1:])
    Path("logs/E14/analiza.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
