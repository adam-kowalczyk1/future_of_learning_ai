"""E35: czy SO-101 zdąży przesuwać chwytak tak, jak robi to mała sieć RD. Sama geometria: odwrócona kinematyka ruchu chwytaka → prędkości i zakresy stawów. TWARDE=1 python czy_ramie_zdazy.py"""
import sys
from pathlib import Path
import mujoco, numpy as np, nauczyciel_palce as N
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E34"))
import scena

N.CEL_A = .010; n = 32; sw = N.Swiat(n, 970, "RD", bank=n, lot=0., watki=2, baza=7_000_000); sw.idx[:] = np.arange(n); sw.W = np.load("logs/E35/ewo_RD_10_3.npy"); z = np.ones(n, bool); H = []
for _ in range(300): _, up, _ = sw.krok(np.zeros((n, 4))); z &= ~up; H.append(sw.stan[:, 1:4].copy())
H = np.array(H)[:, z][100:]; print(f"{z.sum()} prób; zakres chwytaka mm (x: w bok szczęk, y: wzdłuż, z: góra) {np.median(np.ptp(H, axis=0), 0).round(4) * 1000}, prędkość największa {np.median(np.abs(np.diff(H, axis=0) / N.KROK).max(0), 0).round(2)} m/s, przyspieszenie {np.median(np.abs(np.diff(H, 2, axis=0) / N.KROK ** 2).max(0), 0).round(1)} m/s²")
m = scena.model(0, d415=True); d = mujoco.MjData(m); s = m.site("chwyt").id; qa = [m.joint(k).qposadr[0] for k in scena.STAWY[:5]]; va = [m.joint(k).dofadr[0] for k in scena.STAWY[:5]]; lo, hi = m.jnt_range[[m.joint(k).id for k in scena.STAWY[:5]]].T; J, Jr = np.zeros((3, m.nv)), np.zeros((3, m.nv)); r = np.random.default_rng(0); naj = []
def ik(q, cel, Rc, wo, it):
    for _ in range(it):
        d.qpos[qa] = q; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_jacSite(m, d, J, Jr, s); R = d.site_xmat[s].reshape(3, 3); eo = .5 * sum(np.cross(R[:, i], Rc[:, i]) for i in range(3)); A = np.vstack([J[:, va], wo * Jr[:, va]]); q = np.clip(q + np.linalg.solve(A.T @ A + 1e-7 * np.eye(5), A.T @ np.r_[cel - d.site_xpos[s], wo * eo]), lo, hi)
    d.qpos[qa] = q; mujoco.mj_kinematics(m, d); return q, np.linalg.norm(cel - d.site_xpos[s]), np.degrees(np.arccos(np.clip((np.trace(Rc.T @ d.site_xmat[s].reshape(3, 3)) - 1) / 2, -1, 1)))
for zas in (.20, .25, .30, .35):
    for wys in (.15, .20, .25, .30):
        for zn in (1, -1):  # palce poziomo na zewnątrz, oś rysika pionowo; który bok do góry
            zz = np.array([1., 0, 0]) * np.sign(-scena.CHWYT[2] * -1); zz = np.array([-1., 0, 0]); y = np.array([0, 0, 1.]) * zn; Rc = np.stack([np.cross(y, zz), y, zz], 1); p0 = np.array([zas, 0, wys]); b = min((ik(r.uniform(lo, hi), p0, Rc, .1, 60) for _ in range(12)), key=lambda x: x[1] * 100 + x[2] / 10)
            if b[1] > .003 or b[2] > 15: continue
            V, Z, E, O = [], [], [], []
            for j in range(min(6, H.shape[1])):
                q = b[0]; Q = []
                for h in H[:, j]: q, e, o = ik(q, p0 + np.array([h[1], -h[0], h[2]]), Rc, .01, 3); Q.append(q); E.append(e); O.append(o)
                Q = np.degrees(Q); V.append(np.percentile(np.abs(np.diff(Q, axis=0)) / N.KROK, 99, axis=0)); Z.append(np.ptp(Q, axis=0))
            naj.append((np.max(np.median(V, 0)), zas, wys, zn, np.median(V, 0).round(), np.median(Z, 0).round(), max(E) * 1000, max(O)))
for x in sorted(naj, key=lambda x: x[0])[:5]: print(f"zasięg {x[1]:.2f} m, wysokość {x[2]:.2f} m, bok {x[3]:+d}: prędkości stawów °/s {x[4]}, zakresy ° {x[5]}, błąd {x[6]:.1f} mm, obrót chwytaka do {x[7]:.0f}°")
print("ustawień możliwych", len(naj))
