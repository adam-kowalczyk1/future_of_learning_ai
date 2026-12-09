"""R4b, rozpoznanie techniczne 2 (bez uczniów, bez szumu): nowa przyczyna „napęd nie dojeżdża” i obrót całego obrazu kamery.
Odsetek TYCH SAMYCH pchnięć, których skutek zmienia się o > 5 mm lub > 5°. Wynik: logs/R4b/rozpoznanie2.json"""
import json, sys
import numpy as np
sys.path.insert(0, ".")
from src.sim import pchanie as P

SRODEK = np.array([0.0, -0.195])  # środek stołu = punkt, wokół którego obraca się obraz


def obrot_obrazu(st, deg, przes=(0.0, 0.0)):
    """Pomiar kamery obróconej o `deg` wokół środka stołu i przesuniętej o `przes` [m]."""
    a = np.radians(deg)
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return np.r_[R @ (st[:2] - SRODEK) + SRODEK + np.asarray(przes), st[2] + a]


out = {}
for nazwa, kl in (("KW", P.KWADRAT), ("PR", P.PROSTOKAT)):
    rng = np.random.default_rng(7)
    sw = P.Pchanie(kl, seed=0, lata=False, sigma_xy=0.0, sigma_th=0.0)
    proby = []
    while len(proby) < 100:
        st = sw.losowy_stan(); phi, s, d = rng.uniform(*P.PHI), rng.uniform(*P.S), rng.uniform(*P.D)
        if sw.mozna(st, np.array([phi]), np.array([s]), np.array([d]))[0]:
            proby.append((st, phi, s, d))

    def seria(kp=1.0, droga=1.0, kamera=None):
        w = P.Pchanie(kl, seed=0, lata=False, sigma_xy=0.0, sigma_th=0.0)
        w.m.actuator_gainprm[:5, 0] *= kp; w.m.actuator_biasprm[:5, 1] *= kp  # słabszy napęd: mniejsze wzmocnienie pętli pozycji
        if droga != 1.0:  # napęd przejeżdża tylko część zadanego ruchu stawów (licząc od pozycji home)
            ik = w.ik
            w.ik = lambda target, q0, iters=200: (lambda q, ok: (P.HOME[:len(q)] + droga * (q - P.HOME[:len(q)]), ok))(*ik(target, q0, iters))
        R, uch = [], []
        for st, phi, s, d in proby:
            w.reset(st)
            r = w.pchnij(phi, s, d, przed=st if kamera is None else kamera(st))
            po = w.stan()
            R.append([po[0] - st[0], po[1] - st[1], P.roznica_kata(po[2], st[2], kl.sym), (not r["wykonane"]) or (not w.lezy())])
        return np.array(R, float)

    b = seria()
    war = {f"naped kp x{g}": seria(kp=g) for g in (0.5, 0.3, 0.2, 0.1)}
    war.update({f"ruch stawow x{g}": seria(droga=g) for g in (0.98, 0.95, 0.9)})
    war.update({"obraz obrot 3 st.": seria(kamera=lambda st: obrot_obrazu(st, 3)), "obraz obrot 5 st.": seria(kamera=lambda st: obrot_obrazu(st, 5)),
                "obraz +5 mm": seria(kamera=lambda st: obrot_obrazu(st, 0, (0.005, 0))), "obraz +10 mm": seria(kamera=lambda st: obrot_obrazu(st, 0, (0.010, 0)))})
    out[nazwa] = {}
    for n, R in war.items():
        ok = (R[:, 3] == 0) & (b[:, 3] == 0)
        dmm = 1e3 * np.hypot(*(R[ok, :2] - b[ok, :2]).T); ddeg = np.degrees(np.abs(R[ok, 2] - b[ok, 2]))
        out[nazwa][n] = dict(n=int(ok.sum()), nieudane=int(R[:, 3].sum()), nieudane_w_bazie=int(b[:, 3].sum()), mm_srednia=round(float(dmm.mean()), 2), mm_q90=round(float(np.quantile(dmm, .9)), 2), deg_srednia=round(float(ddeg.mean()), 2),
                             ponad_5mm_lub_5deg=round(float(((dmm > 5) | (ddeg > 5)).mean()), 3), przesuniecie_mm=round(float(1e3 * np.hypot(*R[ok, :2].T).mean()), 1), przesuniecie_mm_baza=round(float(1e3 * np.hypot(*b[ok, :2].T).mean()), 1))
        print(nazwa, n, out[nazwa][n], flush=True)
json.dump(out, open("logs/R4b/rozpoznanie2.json", "w"), indent=1)
