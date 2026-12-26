"""E35: kręcenie jak w filmie użytkownika (rysik między „palcami”, końce zataczają kółka, środek stoi). Ruch wpisany ręcznie, BEZ sieci,
ale siły, tarcie i silniki liczy MuJoCo. python kolka.py KĄT_STOŻKA_ST OBROTY_NA_S [FILM.mp4]"""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E34"))
import mujoco, numpy as np
from scena import DL, KROK, PODKROKI, STAWY, model

dt = KROK / PODKROKI; ALFA, F = np.radians(float(sys.argv[1])), float(sys.argv[2]); T0, OBR = 1.0, 6; DOCISK = .5; TR = 2 / F; T = T0 + OBR / F + TR / 2 + 1.5
m0 = model(0, False, losuj=False, d415=True); d0 = mujoco.MjData(m0); qa = np.array([m0.joint(n).qposadr[0] for n in STAWY]); va = np.array([m0.joint(n).dofadr[0] for n in STAWY]); ra = m0.joint("rysik").qposadr[0]
SRODEK = np.array([.24, 0, .26]); OS = np.array([0, 0, 1.]); OS /= np.linalg.norm(OS); E1 = np.array([0, 1., 0]); E2 = np.cross(OS, E1)


def ik(q, p, o, n=30):
    """5 stawów na 5 warunków: miejsce chwytu i kierunek rysika."""
    for _ in range(n):
        d0.qpos[qa] = q; mujoco.mj_kinematics(m0, d0); mujoco.mj_comPos(m0, d0); s = d0.site("chwyt"); y = s.xmat.reshape(3, 3)[:, 1]; Jp, Jr = np.zeros((3, m0.nv)), np.zeros((3, m0.nv)); mujoco.mj_jacSite(m0, d0, Jp, Jr, s.id)
        b = np.r_[(p - s.xpos) * 5, np.cross(y, o)]; J = np.r_[Jp[:, va[:5]] * 5, Jr[:, va[:5]] - np.outer(y, y @ Jr[:, va[:5]])]; q = q.copy(); q[:5] += np.clip(np.linalg.solve(J.T @ J + 1e-4 * np.eye(5), J.T @ b), -.2, .2)
    return q, np.linalg.norm(b)


t = np.arange(0, T, KROK / 5); ramp = np.clip((t - T0) / TR, 0, 1); ramp = ramp * ramp * (3 - 2 * ramp); fi = 2 * np.pi * F * np.cumsum(np.where(t < T0, 0, ramp)) * (t[1] - t[0]); al = ALFA * ramp * np.clip((T - .8 - t) / .7, 0, 1)
q = np.array([0, -.6, .9, -.3, np.pi / 2, .25]); q, _ = ik(q, SRODEK, OS, 200); Q, bl = [], 0
for a, f in zip(al, fi): q, e = ik(q, SRODEK, np.cos(a) * OS + np.sin(a) * (np.cos(f) * E1 + np.sin(f) * E2), 6); Q.append(q); bl = max(bl, e)
Q = np.array(Q); poza = ((Q[:, :5] < m0.jnt_range[[m0.joint(n).id for n in STAWY[:5]], 0]) | (Q[:, :5] > m0.jnt_range[[m0.joint(n).id for n in STAWY[:5]], 1])).any(); v = np.degrees(np.abs(np.gradient(Q, t, axis=0)).max(0))[:5]
print(f"stożek {sys.argv[1]}°, {F} obr/s: błąd dojścia {bl:.3f}, poza zakresem stawu: {poza}, prędkości °/s {dict(zip(STAWY, v.round()))}")


def fizyka(ziarno, losuj=True):
    m = model(ziarno, False, losuj=losuj, d415=True); d = mujoco.MjData(m); d.eq_active[:] = 0; d.mocap_pos[0] = [2, 2, 2]; q = Q[0].copy(); sz = .6; rys, szcz = m.geom("rysik").id, m.body("moving_jaw_so101_v1").id
    while True:
        q[5] = sz; d.qpos[qa] = q; mujoco.mj_kinematics(m, d); s = d.site("chwyt"); R = s.xmat.reshape(3, 3); M = np.stack([R[:, 0], np.cross(R[:, 1], R[:, 0]), R[:, 1]], 1); u = np.zeros(4); mujoco.mju_mat2Quat(u, M.ravel()); d.qpos[ra:ra + 7] = np.r_[s.xpos - .010 * R[:, 2] + .003 * R[:, 0], u]; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_collision(m, d)
        if any(rys in (c.geom1, c.geom2) and szcz in (m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]) for c in d.contact[:d.ncon]) or sz < -.15: break  # styk rysika z ruchomą szczęką
        sz -= .01
    d.qpos[qa[5]] = sz + .01; S, O, G, tr = [], [], [], True; tt = np.arange(int(T / dt)) * dt; U = np.stack([np.interp(tt, t, Q[:, j]) for j in range(5)], 1)
    for k in range(len(tt)):
        d.ctrl[:5] = U[k]; d.ctrl[5] = sz - DOCISK; mujoco.mj_step(m, d)
        if k % 5 == 0: s = d.site("chwyt"); o = d.body("rysik").xmat.reshape(3, 3)[:, 2]; p = d.body("rysik").xpos; g = s.xpos - p; S.append(d.qpos.copy()); O.append(o.copy()); G.append(np.linalg.norm(g - np.clip(g @ o, -DL / 2, DL / 2) * o)); 
    O, G = np.array(O), np.array(G); tu = tt[::5]; w = (tu > T0 + TR) & (tu < T - 1.5); f = np.unwrap(np.arctan2(O @ E2, O @ E1)); kat = np.degrees(np.arccos(np.clip(O @ OS, -1, 1)))
    return np.array(S), dict(utrzymany=bool(np.nanmax(G) < .03 and np.isfinite(S).all()), wypadl_s=round(float(tu[(G > .03).argmax()]), 2) if (G > .03).any() else None, obroty=round(abs(f[w][-1] - f[w][0]) / 2 / np.pi, 2), powinno=round(F * (tu[w][-1] - tu[w][0]), 2), stozek_min_max=(round(kat[w].min()), round(kat[w].max()))), kat


W = [fizyka(9900 + i)[1] for i in range(8)]; print("8 losowych fizyk: utrzymany", sum(w["utrzymany"] for w in W), "| obroty", [w["obroty"] for w in W], "z", W[0]["powinno"], "| stożek", [w["stozek_min_max"] for w in W], "| wypadł w s", [w["wypadl_s"] for w in W])
S, w, _ = fizyka(0, False); print("fizyka środkowa:", w); np.save(f"logs/E35/kolka_{sys.argv[1]}_{sys.argv[2]}.npy", S)
