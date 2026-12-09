"""R4b, rozpoznanie techniczne (bez uczniów, bez szumu): o ile cztery ukryte przyczyny zmieniają skutek TYCH SAMYCH pchnięć."""
import collections, dataclasses, json, sys
import numpy as np, mujoco
sys.path.insert(0, ".")
from src.sim import pchanie as P

def opoznij(sw, kroki):
    """Opóźnienie napędu: polecenie trafia do serw po `kroki` krokach symulacji."""
    kol = collections.deque([P.HOME[:5].copy()] * kroki)
    def jedz(q_from, q_to, T):
        n = max(1, int(round(T / sw.m.opt.timestep)))
        for i in range(n):
            a = (i + 1) / n
            kol.append(q_from[:5] + a * a * (3 - 2 * a) * (q_to[:5] - q_from[:5]))
            sw.d.ctrl[:5] = kol.popleft()
            mujoco.mj_step(sw.m, sw.d)
        return q_to
    sw._jedz = jedz

out = {}
for nazwa, kl in (("KW", P.KWADRAT), ("PR", P.PROSTOKAT)):
    rng = np.random.default_rng(7)
    sw = P.Pchanie(kl, seed=0, lata=False, sigma_xy=0.0, sigma_th=0.0)
    proby = []
    while len(proby) < 100:
        st = sw.losowy_stan(); phi, s, d = rng.uniform(*P.PHI), rng.uniform(*P.S), rng.uniform(*P.D)
        if sw.mozna(st, np.array([phi]), np.array([s]), np.array([d]))[0]:
            proby.append((st, phi, s, d))
    def seria(klocek, kroki_op=0, przes=np.zeros(3)):
        w = P.Pchanie(klocek, seed=0, lata=False, sigma_xy=0.0, sigma_th=0.0)
        if kroki_op: opoznij(w, kroki_op)
        R = []
        for st, phi, s, d in proby:
            w.reset(st)
            r = w.pchnij(phi, s, d, przed=st + przes)  # przes: błąd kalibracji kamery (robot widzi klocek przesunięty)
            po = w.stan()
            R.append([po[0] - st[0], po[1] - st[1], P.roznica_kata(po[2], st[2], klocek.sym), (not r["wykonane"]) or (not w.lezy())])
        return np.array(R, float)
    b = seria(kl)
    war = {"tarcie x0.5": seria(dataclasses.replace(kl, fric=kl.fric * 0.5)), "tarcie x2": seria(dataclasses.replace(kl, fric=kl.fric * 2)),
           "masa x2": seria(dataclasses.replace(kl, mass=kl.mass * 2)), "masa x5": seria(dataclasses.replace(kl, mass=kl.mass * 5)),
           "opoznienie +3 kroki sym.": seria(kl, 3), "opoznienie +30 krokow sym.": seria(kl, 30), "opoznienie +150 krokow sym.": seria(kl, 150),
           "kamera +5 mm x": seria(kl, 0, np.array([0.005, 0, 0])), "kamera +10 mm x": seria(kl, 0, np.array([0.010, 0, 0])), "kamera obrot 3 st.": seria(kl, 0, np.array([0, 0, np.radians(3)]))}
    out[nazwa] = dict(krok_symulacji_ms=1e3 * sw.m.opt.timestep)
    for n, R in war.items():
        ok = (R[:, 3] == 0) & (b[:, 3] == 0)
        dmm = 1e3 * np.hypot(*(R[ok, :2] - b[ok, :2]).T); ddeg = np.degrees(np.abs(R[ok, 2] - b[ok, 2]))
        out[nazwa][n] = dict(n=int(ok.sum()), nieudane=int(R[:, 3].sum()), roznica_mm_srednia=round(float(dmm.mean()), 2), roznica_mm_q90=round(float(np.quantile(dmm, .9)), 2), roznica_deg_srednia=round(float(ddeg.mean()), 2),
                             ponad_5mm_lub_5deg=round(float(((dmm > 5) | (ddeg > 5)).mean()), 3))
        print(nazwa, n, out[nazwa][n], flush=True)
    print(nazwa, "krok symulacji [ms]:", out[nazwa]["krok_symulacji_ms"], "nieudane w bazie:", int(b[:, 3].sum()), flush=True)
json.dump(out, open("logs/R4b/rozpoznanie.json", "w"), indent=1)
