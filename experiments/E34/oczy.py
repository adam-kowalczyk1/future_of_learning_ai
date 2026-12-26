"""E34: rysowanie obrazów kamer w osobnych procesach. Każdy proces ma jeden model i podmienia w nim wygląd świata."""
import multiprocessing as mp
import os
from multiprocessing import shared_memory as sm

import numpy as np

D415 = os.environ.get("D415") == "1"  # etap 2: jedyny obraz to kolor z D415 na nadgarstku (I1), I2 puste
W, H, WN, HN = (160, 88, 96, 72) if D415 else (128, 96, 96, 72)  # kamera nieruchoma (kolor) i na nadgarstku (szara)


def _praca(rura, nazwy, n, nq, idx, ile_wyg, ziarno):
    import mujoco
    from scena import model, ustaw, wyglady
    m = model(0, True, losuj=False, d415=D415); d = mujoco.MjData(m); wyg = wyglady(m, ziarno + np.arange(ile_wyg)); ks = [m.camera(c).id for c in ("stala", "wrist_cam")]
    r1, r2 = mujoco.Renderer(m, H, W), mujoco.Renderer(m, HN, WN)
    for r in (r1, r2): r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0; r.scene.flags[mujoco.mjtRndFlag.mjRND_REFLECTION] = 0
    P = [sm.SharedMemory(x) for x in nazwy]; S1, S2 = (np.ndarray((n, nq + 7), float, p.buf) for p in P[:2]); wk = np.ndarray(n, np.int64, P[2].buf); I1 = np.ndarray((n, H, W, 3), np.uint8, P[3].buf); I2 = np.ndarray((n, HN, WN), np.uint8, P[4].buf)
    rura.send("gotowe")
    while rura.recv():
        for i in idx:
            ustaw(m, wyg[wk[i] % ile_wyg])
            for S, r, k, I in (((S1, r1, ks[1], I1),) if D415 else ((S1, r1, ks[0], I1), (S2, r2, ks[1], I2))):
                d.qpos[:] = S[i, :nq]; d.mocap_pos[0], d.mocap_quat[0] = S[i, nq:nq + 3], S[i, nq + 3:]; mujoco.mj_kinematics(m, d); mujoco.mj_camlight(m, d); r.update_scene(d, camera=k); o = r.render()
                I[i] = o if I.ndim == 4 else (o @ np.array([.299, .587, .114])).astype(np.uint8)
        rura.send(1)


class Oczy:
    def __init__(s, n, nq, procesy=4, ile_wyg=400, ziarno=0):
        ctx = mp.get_context("spawn"); roz = [n * (nq + 7) * 8] * 2 + [n * 8, n * H * W * 3, n * HN * WN]; s.P = [sm.SharedMemory(create=True, size=x) for x in roz]; nz = [p.name for p in s.P]
        s.S1, s.S2 = (np.ndarray((n, nq + 7), float, p.buf) for p in s.P[:2]); s.wk = np.ndarray(n, np.int64, s.P[2].buf); s.I1 = np.ndarray((n, H, W, 3), np.uint8, s.P[3].buf); s.I2 = np.ndarray((n, HN, WN), np.uint8, s.P[4].buf)
        s.r = []
        for k in range(procesy):
            a, b = ctx.Pipe(); ctx.Process(target=_praca, args=(b, nz, n, nq, np.arange(k, n, procesy), ile_wyg, ziarno + 100_000 * k), daemon=True).start(); s.r.append(a)
        for a in s.r: a.recv()

    def zacznij(s):
        for a in s.r: a.send(1)

    def odbierz(s):
        for a in s.r: a.recv()
        return s.I1, s.I2

    def rysuj(s): s.zacznij(); return s.odbierz()

    def koniec(s):
        for a in s.r: a.send(0)
        for p in s.P: p.close(); p.unlink()


if __name__ == "__main__":
    import time, sys, cv2, mujoco
    from swiat import Swiat
    s = Swiat(64, 3, watki=1, bank=100, poziom=1.0); nq = s.m0.nq; t = time.time(); o = Oczy(64, nq, 4, 50); print("start oczu", round(time.time() - t, 1))
    o.S1[:] = o.S2[:] = np.concatenate([s.stan[:, 1:1 + nq], s.dp, s.dq], 1); o.wk[:] = np.arange(64); o.rysuj(); t = time.time()
    for _ in range(10): o.rysuj()
    print("par obrazów/s", round(640 / (time.time() - t)))
    a = np.vstack([np.hstack(o.I1[k:k + 8]) for k in (0, 8, 16)]); b = np.vstack([np.hstack(o.I2[k:k + 8]) for k in (0, 8, 16)]); b = np.repeat(b[:, :, None], 3, 2)
    cv2.imwrite(sys.argv[1], np.vstack([a, cv2.resize(b, (a.shape[1], int(b.shape[0] * a.shape[1] / b.shape[1])))])[:, :, ::-1]); o.koniec()
