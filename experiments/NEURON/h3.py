"""H3 (prerejestracja experiments/E28/E28_PREREGISTRATION.md, część H): drganie poleceń + demodulacja odczytu enkoderów → wzmocnienie i opóźnienie.
Środowisko: ciało Cialo(s, zmiana) z E27 (SO-ARM100) albo z E28/so101 (SO-101), sterowane wprost po krokach fizyki; uczeń widzi tylko swoje polecenia
i odczyt enkoderów co 0,02 s (szum 0,003 rad). Zmiany jak w E27.2: 'wzmocnienie' (0,8 na kanale łokcia), 'opoznienie' (0,4 s wszystkich poleceń), 'masa' (+0,3 kg).
Przebieg 1: kanały ramienia drgają częstotliwościami F; przebieg 2: F + 0,1 Hz (wariant H3b′). Każdy przebieg: 1 s ustalenia (+0,4 s przy opóźnieniu) i 20 s zapisu.
  python h3.py e27|so101 ZIARNA"""
import json
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
PLAT = sys.argv[1]
sys.path.insert(0, str(R / "experiments/E27"))
if PLAT == "so101":
    sys.path.insert(0, str(R / "experiments/E28/so101"))
import mujoco  # noqa: E402
from cialo import Cialo  # noqa: E402

F = np.array([0.5, 0.7, 1.1, 1.3, 1.7]); DF = 0.1; EPS = 0.02; DT_ODCZYT = 0.02; T_ZAPIS, T_USTAL = 20.0, 1.0; F_SZUM = (0.95, 1.55, 1.95, 2.15)  # częstotliwości bez drgania: szum demodulacji (dopisek po pilocie 99: 4 zamiast 1)
WARUNKI = ("brak", "brak_B", "wzmocnienie", "opoznienie", "masa")


def przebieg(c, c0, kan, f, r):
    """Drganie kanałów `kan` częstotliwościami f wokół polecenia c0. → zespolone demodulacje [6 kanałów × (f kanału)] i szum."""
    m, d = c.m, c.d; dt = m.opt.timestep; opoz = c.opoz; amp = np.zeros(6); amp[kan] = EPS / (c.half[c.perm[kan]] * c.wzm[kan])  # 0,02 rad na stawie (bez zmiany wzmocnienia)
    if c.zmiana == "wzmocnienie":
        amp[kan] = EPS / c.half[c.perm[kan]]  # uczeń wysyła to samo polecenie co przed zmianą; ciało mnoży je przez 0,8
    om = np.zeros(6); om[kan] = 2 * np.pi * f
    mujoco.mj_resetData(m, d); d.qpos[:] = c.cel(c0); d.ctrl[:] = d.qpos; mujoco.mj_forward(m, d)
    n_ust, n_zap = int((T_USTAL + opoz * dt) / dt), int(T_ZAPIS / dt); co = int(round(DT_ODCZYT / dt)); bufor = [c.cel(c0)] * (opoz + 1); t_l, e_l = [], []
    for k in range(n_ust + n_zap):
        t = k * dt; cmd = c0 + amp * np.sin(om * t); bufor.append(c.cel(cmd)); d.ctrl[:] = bufor.pop(0); mujoco.mj_step(m, d)
        if k >= n_ust and (k - n_ust) % co == 0:
            t_l.append(t); e_l.append(c.znak * d.qpos[c.perm] + c.off + r.normal(0, 0.003, 6))
    t, e = np.array(t_l), np.array(e_l); e = e - e.mean(0)
    z = np.array([2 * np.mean(e[:, i] * np.exp(-1j * om[i] * t)) for i in range(6)])
    szum = np.array([[2 * np.mean(e[:, i] * np.exp(-1j * 2 * np.pi * fs * t)) for fs in F_SZUM] for i in range(6)])
    return z, szum


def robot(s):
    c0s = []; r = np.random.default_rng([s, 3]); c = Cialo(s)
    while len(c0s) < 5:
        x = r.uniform(-0.5, 0.5, 6); x[c.perm == 5] = 0
        if c.bezpieczne(x):
            c0s.append(x)
    kan = [int(np.flatnonzero(c.perm == j)[0]) for j in range(5)]; kan = [int(x) for x in np.array(kan)[r.permutation(5)]]  # losowe przypisanie częstotliwości
    o = dict(platforma=PLAT, seed=s, kanaly=kan, f=F.tolist(), kanal_lokcia=int(c.kanal_lokcia), warunki={})
    for w in WARUNKI:
        cw = Cialo(s, "brak" if w == "brak_B" else w); rw = np.random.default_rng([s, 4, WARUNKI.index(w)]); Z1, Z2, S1 = [], [], []
        for c0 in c0s:
            ff = np.zeros(6); ff[kan] = F; z1, s1 = przebieg(cw, c0, kan, F, rw); z2, _ = przebieg(cw, c0, kan, F + DF, rw)
            Z1.append(z1[kan]); Z2.append(z2[kan]); S1.append(s1[kan])
        o["warunki"][w] = dict(z1=[[[v.real, v.imag] for v in z] for z in Z1], z2=[[[v.real, v.imag] for v in z] for z in Z2], szum=np.stack([np.real(S1), np.imag(S1)], -1).tolist())
    return o


def zesp(a):
    a = np.array(a); return a[..., 0] + 1j * a[..., 1]


def ocena(o):
    """Uczeń: porównanie z pomiarem przed zmianą ('brak') w tych samych pozach. → szacunki i alarm."""
    W = o["warunki"]; p = {k: {q: zesp(v[q]) for q in ("z1", "z2", "szum")} for k, v in W.items()}; b = p["brak"]; kan = o["kanaly"]; i_l = kan.index(o["kanal_lokcia"])
    var = np.mean(np.abs(b["szum"]) ** 2, axis=(0, 2))  # wariancja demodulacji na kanał: 5 póz × 4 częstotliwości bez drgania
    prog = 11.6046  # kwantyl 0,99 rozkładu Gamma(5, 1) = χ²₁₀(0,99)/2: suma 5 póz, |Δz|²/(2σ²) ~ Exp(1) każda
    wyn = {}
    for w in WARUNKI[1:]:
        q = p[w]; zg = np.mean(np.abs(q["z1"]), 0) / np.mean(np.abs(b["z1"]), 0)
        dfaz1 = np.angle(np.mean(q["z1"] * np.conj(b["z1"]), 0)); dfaz2 = np.angle(np.mean(q["z2"] * np.conj(b["z2"]), 0))
        tau1 = -dfaz1 / (2 * np.pi * F); tau2 = -np.angle(np.exp(1j * (dfaz2 - dfaz1))) / (2 * np.pi * DF)
        stat = np.sum(np.abs(q["z1"] - b["z1"]) ** 2, 0) / (2 * var)
        wyn[w] = dict(wzmocnienie=zg.round(4).tolist(), wzm_lokiec=float(zg[i_l]), opoz_jedna_f=tau1.round(4).tolist(), opoz_dwie_f=tau2.round(4).tolist(),
                      alarm_kanaly=(stat > prog).tolist(), alarm=bool((stat > prog).any()), stat=stat.round(2).tolist())
    return wyn


if __name__ == "__main__":
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    z0, z1 = map(int, sys.argv[2].split("-")); OUT = R / "logs/NEURON/h3"; OUT.mkdir(parents=True, exist_ok=True)
    for s in range(z0, z1 + 1):
        f = OUT / f"{PLAT}_s{s}.json"
        o = json.load(open(f)) if f.exists() else robot(s)
        o["ocena"] = ocena(o); f.write_text(json.dumps(o))
        print(s, json.dumps({w: {k: v for k, v in q.items() if k in ("wzm_lokiec", "opoz_jedna_f", "opoz_dwie_f", "alarm")} for w, q in o["ocena"].items()}), flush=True)
