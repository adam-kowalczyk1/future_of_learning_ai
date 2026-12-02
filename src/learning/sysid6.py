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
DELTA = 0.01  # przesunięcie środka masy [m] użyte do wyznaczenia kolumn pierwszych momentów


class WithFF:
    """Obiekt `base` z doliczonym członem wyprzedzającym ff_fn(cel), liczonym raz na epizod."""

    def __init__(s, base, ff_fn):
        s.base, s.ff_fn, s.p, s.nj, s.tasks = base, ff_fn, base.p, base.nj, base.tasks

    def rollout(s, ctrl, q0, qt, gen, hist=None, noise=0.0):
        ff = s.ff_fn(qt)
        return s.base.rollout(lambda q, dq, qt_, buf: ctrl(q, dq, qt_, buf) + ff, q0, qt, gen, hist=hist, noise=noise)


def cad_models(com=False):
    """Model CAD bez parametrów napędu (wirnik, tłumienie, tarcie = 0) + kopie do wyznaczania kolumn regresora:
    6 z podwojoną masą jednego członu oraz (com=True) 18 ze środkiem masy jednego członu przesuniętym o DELTA w osi k."""
    m0 = copy.deepcopy(So100Torque().m)
    m0.dof_armature[:], m0.dof_damping[:], m0.dof_frictionloss[:] = 0, 0, 0
    bodies = [int(b) for b in m0.dof_bodyid]
    variants = []
    for b in bodies:
        mb = copy.deepcopy(m0)
        mb.body_mass[b] *= 2
        mb.body_inertia[b] *= 2
        variants.append(mb)
    if com:
        for b in bodies:
            for k in range(3):
                mb = copy.deepcopy(m0)
                mb.body_ipos[b, k] += DELTA
                variants.append(mb)
    return m0, variants, bodies


def _regressor(models, datas, q, dq, acc):
    """q, dq, acc: (6,). Zwraca (6, P): [wkłady mas 6 | (przesunięcia środków mas 18) | wirnik 6 | tłumienie 6 | tarcie suche 6]."""
    taus = []
    for m, d in zip(models, datas):
        d.qpos[:], d.qvel[:], d.qacc[:] = q, dq, acc
        mujoco.mj_inverse(m, d)
        taus.append(d.qfrc_inverse.copy())
    nv = len(models) - 1
    Y = np.zeros((NJ, nv + 3 * NJ))
    for b in range(nv):
        Y[:, b] = taus[b + 1] - taus[0]
    Y[:, nv : nv + NJ], Y[:, nv + NJ : nv + 2 * NJ], Y[:, nv + 2 * NJ :] = np.diag(acc), np.diag(dq), np.diag(np.tanh(dq / 0.05))
    return Y


def _resid_basis(q):
    """q: (N, 6) → (N, 6, 24): w wierszu stawu j niezerowe są tylko jego 4 kolumny [1, q_j, sin q_j, cos q_j]."""
    B = np.zeros((q.shape[0], NJ, 4 * NJ))
    for j in range(NJ):
        B[:, j, 4 * j : 4 * j + 4] = np.stack([np.ones(q.shape[0]), q[:, j], np.sin(q[:, j]), np.cos(q[:, j])], 1)
    return B


def identify6(rec, p, W=5, max_delay=10, margin=0.03, ridge=1e-3, com=False, resid=False):
    """rec: zapis z So100Torque.rollout; p: So100Params ze znanymi dt, liczbą podkroków, T i limitem akcji.
    com=True: dodatkowo identyfikowane są pierwsze momenty (położenia środków mas) członów — 18 parametrów więcej,
    dzięki czemu ładunek o nieznanej masie i środku masy mieści się w klasie modeli.
    resid=True: dodatkowo ogólna „reszta” momentu zależna od położenia — na staw: stała, q, sin q, cos q (24 parametry);
    pochłania efekty spoza równań bryłowych o tej postaci (sprężystość, stałe przesunięcie momentu).
    Zwraca (So100Torque ze zidentyfikowanym modelem i metodą static_ff, info)."""
    q, dq, u = (torch.stack([r[i] for r in rec]).double().numpy() for i in (0, 1, 3))  # (T, n, 6)
    T, n = q.shape[:2]
    m0, variants, bodies = cad_models(com)
    models = [m0, *variants]
    datas = [mujoco.MjData(m) for m in models]
    nv, nr = len(variants), 4 * NJ * bool(resid)
    P = nv + nr + 3 * NJ
    starts = list(range(0, T - W, W))
    # Uderzenia w ograniczniki stawów nie są opisane równaniami ruchu: okna, w których którykolwiek staw jest bliżej
    # niż `margin` zakresu od ogranicznika, są pomijane (zakresy stawów znane z CAD).
    rng = m0.jnt_range
    near = ((q < rng[:, 0] + margin * (rng[:, 1] - rng[:, 0])) | (q > rng[:, 1] - margin * (rng[:, 1] - rng[:, 0]))).any(2)  # (T, n)
    Y, keep = np.zeros((len(starts), n, NJ, P)), np.zeros((len(starts), n), dtype=bool)
    for wi, t in enumerate(starts):
        dv = (dq[t + W] - dq[t]) / (W * p.dt)
        for e in range(n):
            keep[wi, e] = not near[t : t + W + 1, e].any()
            if keep[wi, e]:
                Yb = np.mean([_regressor(models, datas, q[s, e], dq[s, e], dv[e]) for s in range(t, t + W)], 0)
                Y[wi, e, :, :nv], Y[wi, e, :, nv + nr :] = Yb[:, :nv], Yb[:, nv:]
                if resid:
                    Y[wi, e, :, nv : nv + nr] = _resid_basis(q[t : t + W, e]).mean(0)
    Yf, best = Y[keep].reshape(-1, P), None
    prior = np.concatenate([np.ones(NJ), np.zeros(nv - NJ + nr)])  # CAD: skale mas 1, przesunięcia środków mas 0; reszta 0
    for d in range(max_delay + 1):
        up = np.concatenate([np.zeros((d, n, NJ)), u])  # up[t] = akcja działająca w kroku t (sprzed d kroków)
        tau = So100Torque.TAU_MAX * np.stack([up[t : t + W].mean(0) for t in starts])[keep].reshape(-1)
        # Słabo obserwowalne parametry bryłowe ściąga do wartości z CAD mała kara grzbietowa; kierunki dobrze określone
        # przez dane (grawitacja) pozostają praktycznie nietknięte.
        Yr = np.concatenate([Yf, np.sqrt(ridge) * np.eye(P)[: nv + nr]])
        th, *_ = np.linalg.lstsq(Yr, np.concatenate([tau, np.sqrt(ridge) * prior]), rcond=None)
        res = float(np.mean((Yf @ th - tau) ** 2))
        if best is None or res < best[0]:
            best = (res, d, th)
    res, d, th = best
    s_mass, h_com = th[:NJ], th[NJ:nv].reshape(-1, 3)
    th_r, th = th[nv : nv + nr].reshape(-1, 4), np.concatenate([th[:nv], th[nv + nr :]])
    arm_, damp, fric = th[nv : nv + NJ], th[nv + NJ : nv + 2 * NJ], th[nv + 2 * NJ :]
    ident = So100Torque(replace(p, delay=d))
    m = ident.m
    s_clip = np.clip(s_mass, 0.05, 20)
    for i, (b, s) in enumerate(zip(bodies, s_clip)):
        m.body_mass[b] *= s
        m.body_inertia[b] *= s
        if com:  # kolumny liczone przy masie nominalnej: h = (masa · przesunięcie) / (masa nominalna · DELTA)
            m.body_ipos[b] += h_com[i] * DELTA / s
    m.dof_armature[:], m.dof_damping[:], m.dof_frictionloss[:] = np.clip(arm_, 1e-4, None), np.clip(damp, 0, None), np.clip(fric, 0, None)
    info = {"delay": d, "reszta": res, "skale_mas": [round(float(x), 3) for x in s_mass], "wirnik": [round(float(x), 4) for x in arm_],
            "tlumienie": [round(float(x), 4) for x in damp], "tarcie": [round(float(x), 4) for x in fric], "probek": int(Yf.shape[0]), "okna_uzyte": round(float(keep.mean()), 3)}
    if resid:  # moment, który napęd musi dołożyć: R(q); w symulatorze działa jako siła bierna -R(q)
        R = lambda qq: (_resid_basis(np.atleast_2d(qq)) @ th_r.reshape(-1)).reshape(np.shape(qq))
        ident.passive = lambda qpos: -R(qpos)
        ident.static_ff = lambda qt: ident.gravity_ff(qt) + torch.tensor(R(qt.double().numpy()), dtype=torch.float32) / So100Torque.TAU_MAX
        info["reszta_param"] = [[round(float(x), 4) for x in row] for row in th_r]
    else:
        ident.static_ff = ident.gravity_ff
    if com:
        info["przesuniecia_cm"] = [[round(float(x) * DELTA / sc * 100, 2) for x in row] for row, sc in zip(h_com, s_clip)]
    return ident, info
