"""E26, etap 1: ogólne ruchy jednego robota roboczego. Świat, zapis co 0,05 s, punkty 3D, dwa sposoby zbierania doświadczeń (na oślep i z ciekawości) i dwa zestawy egzaminacyjne."""
import sys
from pathlib import Path

import mujoco
import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E25_ruch as U  # noqa: E402
import E25_swiaty as S  # noqa: E402

PP, LO, HI, K, T_S, T = S.PP, U.LO, U.HI, U.K, 0.8, 106  # 6 odcinków po 0,8 s i 0,5 s postoju = 106 kroków po 0,05 s; przy ruchach z E25 (0,4 s, krok 0,1 s) palec przeskakiwał przez przedmiot
KROK, POLE = 25, (-0.12, 0.12, -0.27, -0.13)


def fps(X, n, seed=0):
    i = [int(np.argmax(np.linalg.norm(X - X.mean(0), axis=1)))]; d = np.linalg.norm(X - X[i[0]], axis=1)
    while len(i) < n:
        i.append(int(np.argmax(d))); d = np.minimum(d, np.linalg.norm(X - X[i[-1]], axis=1))
    return np.array(i)


def powierzchnia(ks, h, n=160):
    """Punkty i normalne bryły (co ok. 4 mm, potem n równomiernych) oraz 24 punkty najbardziej rozrzucone."""
    g = lambda a: np.linspace(-a, a, max(2, int(np.ceil(2 * a / 0.004)) + 1)); X, N = [], []
    if ks == "box":
        for k in range(3):
            i, j = [q for q in range(3) if q != k]; A, B = np.meshgrid(g(h[i]), g(h[j]), indexing="ij")
            for s in (-1, 1):
                x = np.zeros((A.size, 3)); x[:, i], x[:, j], x[:, k] = A.ravel(), B.ravel(), s * h[k]; X.append(x); N.append(np.tile(s * np.eye(3)[k], (A.size, 1)))
    else:
        t = np.arange(32) * np.pi / 16
        for z in g(h[2]):
            X.append(np.column_stack([h[0] * np.cos(t), h[0] * np.sin(t), 0 * t + z])); N.append(np.column_stack([np.cos(t), np.sin(t), 0 * t]))
        for s in (-1, 1):
            for r in np.arange(0, h[0] + 1e-9, 0.004):
                X.append(np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t + s * h[2]])); N.append(np.tile([0, 0, s], (32, 1)))
    X, N = np.concatenate(X), np.concatenate(N).astype(float); i = fps(X, n); return X[i], N[i], fps(X[i], 24)


def chwytak(w, n=96):
    """Punkty obu palców (w układach szczęk) z brył zderzeń. → [(ciało, punkty)], znacznik szczęki"""
    m, o = w.m, []
    for nm, y0 in (("Fixed_Jaw", 0.01), ("Moving_Jaw", 0.02)):
        b, X = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, nm), []
        for g in np.flatnonzero((m.geom_bodyid == b) & (m.geom_group == 3)):
            R = U.R_(m.geom_quat[g])
            if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH:
                k = m.geom_dataid[g]; V_ = m.mesh_vert[m.mesh_vertadr[k] : m.mesh_vertadr[k] + m.mesh_vertnum[k]]; F = m.mesh_face[m.mesh_faceadr[k] : m.mesh_faceadr[k] + m.mesh_facenum[k]]
                a = V_[F]; q = np.concatenate([np.einsum("k,fkj->fj", np.array([i, j, 8 - i - j]) / 8, a) for i in range(9) for j in range(9 - i)])
            else:
                q = U.ROGI * m.geom_size[g]
            X.append(m.geom_pos[g] + q @ R.T)
        X = np.concatenate(X); X = X[X[:, 1] < y0]; o.append((b, X[fps(X, n)]))
    return o, np.repeat(np.eye(2), n, 0)


class Robot:
    """Ramię nad stołem z jednym przedmiotem. Ruch zadany jak w E25 (6 punktów × 6 liczb); ramię nie wraca po ruchu do spoczynku."""

    def __init__(s, ks, h):
        S.BRYLY["los"] = (tuple(h), "", f'type="box" size="{h[0]} {h[1]} {h[2]}"' if ks == "box" else f'type="cylinder" size="{h[0]} {h[2]}"')
        s.w, _ = S.swiat("los", 1.0, 5); w = s.w; s.ks, s.h = ks, np.array(h, float); w.m.geom_conaffinity[mujoco.mj_name2id(w.m, mujoco.mjtObj.mjOBJ_GEOM, "stol")] = 4
        s.P, s.N, s.kt = powierzchnia(ks, h); s.ch, s.jaw = chwytak(w); s.d2 = mujoco.MjData(w.m)

    def poloz(s, r=None, st=None):
        s.w.reset(st if st is not None else np.array([r.uniform(-0.06, 0.06), r.uniform(-0.22, -0.175), r.uniform(-np.pi, np.pi)])); mujoco.mj_step(s.w.m, s.w.d, 50)

    def poza(s):
        b = s.w.d.qpos[s.w.bq : s.w.bq + 7]; return b[:3].copy(), U.R_(b[3:])

    def w_polu(s):
        c, _ = s.poza(); return bool(PP.w_prostokacie(c[:2], POLE)) and c[2] < 0.2

    def polecenia(s, A):
        """Tor zadanych kątów [2650, 6] z obecnego ustawienia ramienia."""
        w, cur = s.w, s.w.d.ctrl[:6].copy(); o = s.poza()[0]; n = int(T_S / w.m.opt.timestep); t = (np.arange(n)[:, None] + 1) / n; Q = []
        for a in np.clip(A, LO, HI):
            q = U.ik(w, np.r_[o[:2] + a[:2], a[2:]], cur); Q.append(cur + t * t * (3 - 2 * t) * (q - cur)); cur = q
        return np.concatenate(Q + [np.tile(cur, (250, 1))])

    def _punkty(s, d):
        return np.concatenate([d.xpos[b] + X @ d.xmat[b].reshape(3, 3).T for b, X in s.ch])

    def w_powietrzu(s, Q):
        """Model własnego ciała: gdzie byłby chwytak, gdyby niczego nie dotknął. [T+1, 48, 3]"""
        m, d, e = s.w.m, s.d2, s.w.d; d.qpos[:], d.qvel[:], d.act[:] = e.qpos, 0, e.act; d.qvel[:6] = e.qvel[:6]; d.qpos[s.w.bq : s.w.bq + 3] = [0, -5.0, s.h[2]]; d.qpos[s.w.bq + 3 : s.w.bq + 7] = [1, 0, 0, 0]; mujoco.mj_kinematics(m, d); G = [s._punkty(d)]
        for i, q in enumerate(Q):
            d.ctrl[:6] = q; mujoco.mj_step(m, d)
            if i % KROK == KROK - 1:
                G.append(s._punkty(d))
        return np.array(G)

    def wykonaj(s, A, Q=None, G=None):
        Q = s.polecenia(A) if Q is None else Q; G = s.w_powietrzu(Q) if G is None else G; w = s.w; C, R, Gp = [s.poza()[0]], [s.poza()[1]], [s._punkty(w.d)]
        for i, q in enumerate(Q):
            w.d.ctrl[:6] = q; mujoco.mj_step(w.m, w.d)
            if i % KROK == KROK - 1:
                c, r = s.poza(); C.append(c); R.append(r); Gp.append(s._punkty(w.d))
        return dict(c=np.array(C), R=np.array(R), G=G, Gp=np.array(Gp), P=s.P, N=s.N, kt=s.kt, A=np.asarray(A))


def przedmiot(r):
    """Dzieciństwo i egzamin: prostopadłościany i walce o losowych wymiarach (płaskie, wysokie, kostki)."""
    if r.random() < 0.35:
        a = r.uniform(0.012, 0.021); return "walec", (a, a, r.uniform(0.012, 0.05))
    return "box", (r.uniform(0.012, 0.03), r.uniform(0.010, 0.018), r.uniform(0.010, 0.05))


def rodzaj(z):
    """Co się naprawdę stało (tylko do oceny): uniesiony | przewrócony | przesunięty | nietknięty."""
    c, R = z["c"], z["R"]; X = c[:, None] + z["P"] @ np.swapaxes(R, 1, 2); dol = X[-1][:, 2].min(); pr = np.degrees(np.arccos(np.clip((R[0][:, 2] * R[-1][:, 2]).sum(), -1, 1))); m = np.linalg.norm(X[-1] - X[0], axis=1).max()
    return "uniesiony" if dol > 0.015 else "przewrócony" if pr > 45 else "przesunięty" if m > 0.005 else "nietknięty"


def paczka(L, jaw):
    f = lambda k: torch.tensor(np.array([z[k] for z in L]), dtype=torch.int64 if k == "kt" else torch.float32); return dict({k: f(k) for k in ("c", "R", "G", "P", "N", "kt")}, jaw=torch.tensor(jaw, dtype=torch.float32)[None])


def chwyt_recznie(r):
    """TYLKO EGZAMIN: najedź z góry, zamknij, podnieś; losowy obrót i wysokość, więc część chwytów się nie udaje. Nie trafia do nauki."""
    z, o, b = r.uniform(0.008, 0.02), r.uniform(0.5, 0.9), r.uniform(-2.7, 2.7); dx = r.normal(0, 0.003, 2); f = lambda z_, s_: [*dx, z_, 0, b, s_]
    return np.array([f(0.12, o), f(z, o), f(z, o), f(z, 0.0), f(z, 0.0), f(r.uniform(0.06, 0.1), 0.0)])
