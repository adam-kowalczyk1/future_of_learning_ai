"""E35: film i kontrola znalezionego ruchu (fizyka MuJoCo, bez sieci). python film_ruchu.py RUCH.npy FILM.mp4|- SEKUNDY"""
import subprocess, sys
from szukaj_ruchu import *
from PIL import Image, ImageDraw, ImageFont

P = np.load(sys.argv[1]); TT = int(float(sys.argv[3]) / dt); tst = Proba([model(990100 + i, d415=True) for i in range(12)] + [model(0, losuj=False, d415=True)], 2); ob, cz, sr, Z = tst(np.repeat(P[None], 13, 0), np.arange(13), TT); nq = tst.m0.nq
q = Z[..., 1:1 + nq]; qd = Z[..., 1 + nq:1 + nq + tst.m0.nv]; va = [tst.m0.joint(n).dofadr[0] for n in STAWY]; k = q[..., tst.ra + 3:tst.ra + 7]; o = np.stack([2 * (k[..., 1] * k[..., 3] + k[..., 0] * k[..., 2]), 2 * (k[..., 2] * k[..., 3] - k[..., 0] * k[..., 1]), 1 - 2 * (k[..., 1] ** 2 + k[..., 2] ** 2)], -1); kat = np.degrees(np.arccos(np.clip(np.abs(o[..., 2]), 0, 1)))[:, int(2 / dt):]
print(f"{sys.argv[1]}: {sys.argv[3]} s, 12 nowych fizyk: utrzymane {(cz[:12] >= TT * dt - .01).sum()}, obroty {np.abs(ob).round(1).tolist()} | odchylenie rysika: najmniej {kat.min(1).round().tolist()} najwięcej {kat.max(1).round().tolist()}")
print("  najszybsze stawy naprawdę, °/s:", dict(zip(STAWY, np.degrees(np.abs(qd[:, int(2 / dt):][..., va])).max((0, 1)).round().astype(int).tolist())), "| środek rysika chodzi (odch. std) mm:", (sr * 1000).round().astype(int).tolist()[:4])
if sys.argv[2] != "-":
    W, H = 1280, 720; m = model(0, True, losuj=False, d415=True); m.vis.global_.offwidth, m.vis.global_.offheight = W, H; m.vis.headlight.ambient[:] = .4; d = mujoco.MjData(m); d.eq_active[:] = 0; d.mocap_pos[0] = [0, 0, -5]; b = m.geom("d415").id; m.geom_group[b] = 2; m.geom_matid[b] = -1; m.geom_rgba[b] = [.55, .56, .6, 1]
    for n in [f"grat{i}" for i in range(10)] + [f"kartka{i}" for i in range(4)] + ["drzwi1", "drzwi2"]: m.geom_rgba[m.geom(n).id, 3] = 0
    for n in ("sciana", "tlo0", "tlo1", "tlo2", "tlo3", "stol"): i = m.geom(n).id; m.geom_matid[i] = -1; m.geom_rgba[i] = [.07, .08, .11, 1] if n != "stol" else [.16, .17, .21, 1]
    cz_ = {n: ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", n) for n in (26, 40)}; r1, r2 = mujoco.Renderer(m, H, 760), mujoco.Renderer(m, H, 520); f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", sys.argv[2]], stdin=subprocess.PIPE)
    c1, c2 = mujoco.MjvCamera(), mujoco.MjvCamera(); sr_ = np.median(q[12, :, tst.ra:tst.ra + 3], 0); c1.lookat[:] = sr_ * [.75, 1, .9]; c1.distance, c1.azimuth, c1.elevation = .62, 140, -28; c2.lookat[:] = sr_; c2.distance, c2.azimuth, c2.elevation = .42, 180, -82; sl = []
    for i in range(0, TT, max(1, round(1 / 30 / dt))):
        d.qpos[:] = q[12, i]; mujoco.mj_forward(m, d); p, a = d.body("rysik").xpos.copy(), d.body("rysik").xmat.reshape(3, 3)[:, 2] * DL / 2; sl.append((p + a, p - a)); sl = sl[-22:]; O = []
        for r, c in ((r1, c1), (r2, c2)):
            r.update_scene(d, camera=c)
            for j in range(1, len(sl)):
                for s_, kol in ((0, (.2, .8, 1)), (1, (1, .45, .75))): x = r.scene.geoms[r.scene.ngeom]; mujoco.mjv_initGeom(x, mujoco.mjtGeom.mjGEOM_CAPSULE, np.zeros(3), np.zeros(3), np.zeros(9), np.array([*kol, .8 * j / len(sl)], np.float32)); mujoco.mjv_connector(x, mujoco.mjtGeom.mjGEOM_CAPSULE, .002 * j / len(sl) + .0004, sl[j - 1][s_], sl[j][s_]); x.emission = .8; r.scene.ngeom += 1
            O.append(r.render())
        I = Image.fromarray(np.hstack(O)); e = ImageDraw.Draw(I); st_ = dict(fill="white", stroke_width=2, stroke_fill="black"); e.text((24, 18), "Kręcenie rysikiem", font=cz_[40], **st_); e.text((784, 22), "Widok z góry", font=cz_[26], **st_); e.text((24, H - 42), "Fizyka policzona, ruch znaleziony szukaniem, bez sieci", font=cz_[26], **st_); f.stdin.write(np.asarray(I).tobytes())
    f.stdin.close(); f.wait()
