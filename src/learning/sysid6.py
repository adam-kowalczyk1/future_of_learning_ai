"""Identyfikacja strukturalna ramienia o 6 stawach (SO-ARM100, sterowanie momentem) najmniejszymi kwadratami — TYLKO symulacja.

Założona wiedza: kinematyka i kształt brył z modelu CAD (położenia środków mas i proporcje tensorów bezwładności).
Nieznane, identyfikowane z danych: skala masy każdego z 6 ruchomych członów, bezwładność wirnika, tłumienie i tarcie
suche każdego stawu (24 parametry, w których dynamika jest LINIOWA) oraz opóźnienie aktuacji (wybierane po reszcie).
Kolumny regresora dla mas liczone są dynamiką odwrotną MuJoCo na modelu CAD: wkład członu b = tau(masa b × 2) − tau(nominalne).
Przyspieszenia, jak w src/learning/sysid.py, brane są ze zmiany prędkości na końcach okna W kroków."""
import copy
from dataclasses import replace

import mujoco
import numpy as np
import torch

from src.sim.so100 import So100Torque

NJ = 6


class WithFF:
    """Obiekt `base` z doliczonym członem wyprzedzającym ff_fn(cel), liczonym raz na epizod."""

    def __init__(s, base, ff_fn):
        s.base, s.ff_fn, s.p, s.nj, s.tasks = base, ff_fn, base.p, base.nj, base.tasks

    def rollout(s, ctrl, q0, qt, gen, hist=None, noise=0.0):
        ff = s.ff_fn(qt)
        return s.base.rollout(lambda q, dq, qt_, buf: ctrl(q, dq, qt_, buf) + ff, q0, qt, gen, hist=hist, noise=noise)


def cad_models():
    """Model CAD bez parametrów napędu (wirnik, tłumienie, tarcie = 0) + 6 kopii z podwojoną masą jednego członu."""
    m0 = copy.deepcopy(So100Torque().m)
    m0.dof_armature[:], m0.dof_damping[:], m0.dof_frictionloss[:] = 0, 0, 0
    bodies = [int(b) for b in m0.dof_bodyid]
    scaled = []
    for b in bodies:
        mb = copy.deepcopy(m0)
        mb.body_mass[b] *= 2
        mb.body_inertia[b] *= 2
        scaled.append(mb)
    return m0, scaled, bodies


def _regressor(models, datas, q, dq, acc):
    """q, dq, acc: (6,). Zwraca (6, 24): [wkłady mas 6 | wirnik 6 | tłumienie 6 | tarcie suche 6]."""
    taus = []
    for m, d in zip(models, datas):
        d.qpos[:], d.qvel[:], d.qacc[:] = q, dq, acc
        mujoco.mj_inverse(m, d)
        taus.append(d.qfrc_inverse.copy())
    Y = np.zeros((NJ, 4 * NJ))
    for b in range(NJ):
        Y[:, b] = taus[b + 1] - taus[0]
    Y[:, NJ : 2 * NJ], Y[:, 2 * NJ : 3 * NJ], Y[:, 3 * NJ :] = np.diag(acc), np.diag(dq), np.diag(np.tanh(dq / 0.05))
    return Y


def identify6(rec, p, W=5, max_delay=10, margin=0.03, ridge=1e-3):
    """rec: zapis z So100Torque.rollout; p: So100Params ze znanymi dt, liczbą podkroków, T i limitem akcji.
    Zwraca (So100Torque ze zidentyfikowanym modelem, info)."""
    q, dq, u = (torch.stack([r[i] for r in rec]).double().numpy() for i in (0, 1, 3))  # (T, n, 6)
    T, n = q.shape[:2]
    m0, scaled, bodies = cad_models()
    models = [m0, *scaled]
    datas = [mujoco.MjData(m) for m in models]
    starts = list(range(0, T - W, W))
    # Uderzenia w ograniczniki stawów nie są opisane równaniami ruchu: okna, w których którykolwiek staw jest bliżej
    # niż `margin` zakresu od ogranicznika, są pomijane (zakresy stawów znane z CAD).
    rng = m0.jnt_range
    near = ((q < rng[:, 0] + margin * (rng[:, 1] - rng[:, 0])) | (q > rng[:, 1] - margin * (rng[:, 1] - rng[:, 0]))).any(2)  # (T, n)
    Y, keep = np.zeros((len(starts), n, NJ, 4 * NJ)), np.zeros((len(starts), n), dtype=bool)
    for wi, t in enumerate(starts):
        dv = (dq[t + W] - dq[t]) / (W * p.dt)
        for e in range(n):
            keep[wi, e] = not near[t : t + W + 1, e].any()
            if keep[wi, e]:
                Y[wi, e] = np.mean([_regressor(models, datas, q[s, e], dq[s, e], dv[e]) for s in range(t, t + W)], 0)
    Yf, best = Y[keep].reshape(-1, 4 * NJ), None
    for d in range(max_delay + 1):
        up = np.concatenate([np.zeros((d, n, NJ)), u])  # up[t] = akcja działająca w kroku t (sprzed d kroków)
        tau = So100Torque.TAU_MAX * np.stack([up[t : t + W].mean(0) for t in starts])[keep].reshape(-1)
        # Słabo obserwowalne skale mas (np. człon obracający się wokół osi pionowej) ściąga do wartości z CAD (1,0)
        # mała kara grzbietowa; kierunki dobrze określone przez dane (grawitacja) pozostają praktycznie nietknięte.
        Yr = np.concatenate([Yf, np.sqrt(ridge) * np.eye(4 * NJ)[:NJ]])
        th, *_ = np.linalg.lstsq(Yr, np.concatenate([tau, np.sqrt(ridge) * np.ones(NJ)]), rcond=None)
        res = float(np.mean((Yf @ th - tau) ** 2))
        if best is None or res < best[0]:
            best = (res, d, th)
    res, d, th = best
    s_mass, arm_, damp, fric = th[:NJ], th[NJ : 2 * NJ], th[2 * NJ : 3 * NJ], th[3 * NJ :]
    ident = So100Torque(replace(p, delay=d))
    m = ident.m
    for b, s in zip(bodies, np.clip(s_mass, 0.05, 20)):
        m.body_mass[b] *= s
        m.body_inertia[b] *= s
    m.dof_armature[:], m.dof_damping[:], m.dof_frictionloss[:] = np.clip(arm_, 1e-4, None), np.clip(damp, 0, None), np.clip(fric, 0, None)
    info = {"delay": d, "reszta": res, "skale_mas": [round(float(x), 3) for x in s_mass], "wirnik": [round(float(x), 4) for x in arm_],
            "tlumienie": [round(float(x), 4) for x in damp], "tarcie": [round(float(x), 4) for x in fric], "probek": int(Yf.shape[0]), "okna_uzyte": round(float(keep.mean()), 3)}
    return ident, info
