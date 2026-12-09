"""R4b, rozpoznanie techniczne 3 (bez uczniów, bez szumu): przyczyna SPOZA listy — pochylony stół (kierunek grawitacji).
Odsetek TYCH SAMYCH pchnięć, których skutek zmienia się o > 5 mm lub > 5°. Wynik: logs/R4b/rozpoznanie3.json"""
import json, sys
import numpy as np
sys.path.insert(0, ".")
from src.sim import pchanie as P

out = {}
for nazwa, kl in (("KW", P.KWADRAT), ("PR", P.PROSTOKAT)):
    rng = np.random.default_rng(7)
    sw = P.Pchanie(kl, seed=0, lata=False, sigma_xy=0.0, sigma_th=0.0)
    proby = []
    while len(proby) < 100:
        st = sw.losowy_stan(); phi, s, d = rng.uniform(*P.PHI), rng.uniform(*P.S), rng.uniform(*P.D)
        if sw.mozna(st, np.array([phi]), np.array([s]), np.array([d]))[0]:
            proby.append((st, phi, s, d))

    def seria(deg=0.0, os="x"):
        w = P.Pchanie(kl, seed=0, lata=False, sigma_xy=0.0, sigma_th=0.0)
        a, g = np.radians(deg), 9.81
        w.m.opt.gravity[:] = [g * np.sin(a), 0, -g * np.cos(a)] if os == "x" else [0, g * np.sin(a), -g * np.cos(a)]
        R = []
        for st, phi, s, d in proby:
            w.reset(st)
            przed = w.stan()  # po resecie klocek może już zjechać — wtedy pchnięcie liczę od stanu, który widzi robot
            r = w.pchnij(phi, s, d, przed=przed)
            po = w.stan()
            R.append([po[0] - st[0], po[1] - st[1], P.roznica_kata(po[2], st[2], kl.sym), (not r["wykonane"]) or (not w.lezy()), np.hypot(*(przed[:2] - st[:2]))])
        return np.array(R, float)

    b = seria()
    out[nazwa] = {}
    for deg in (2, 4, 6, 10):
        for os in ("x", "y"):
            R = seria(deg, os)
            ok = (R[:, 3] == 0) & (b[:, 3] == 0)
            dmm = 1e3 * np.hypot(*(R[ok, :2] - b[ok, :2]).T); ddeg = np.degrees(np.abs(R[ok, 2] - b[ok, 2]))
            out[nazwa][f"stol pochylony {deg} st. wokol osi {os}"] = dict(n=int(ok.sum()), nieudane=int(R[:, 3].sum()), nieudane_w_bazie=int(b[:, 3].sum()), mm_srednia=round(float(dmm.mean()), 2), mm_q90=round(float(np.quantile(dmm, .9)), 2),
                deg_srednia=round(float(ddeg.mean()), 2), ponad_5mm_lub_5deg=round(float(((dmm > 5) | (ddeg > 5)).mean()), 3), zjazd_przed_pchnieciem_mm_max=round(float(1e3 * R[:, 4].max()), 2))
            print(nazwa, deg, os, out[nazwa][f"stol pochylony {deg} st. wokol osi {os}"], flush=True)
json.dump(out, open("logs/R4b/rozpoznanie3.json", "w"), indent=1)
