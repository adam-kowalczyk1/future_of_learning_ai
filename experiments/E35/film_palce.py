"""E35: film dwóch palców (fizyka MuJoCo). python film_palce.py RUCH.npy A|B|C SEKUNDY FILM.mp4 [ZIARNO_FIZYKI] ; zawsze zapisuje też arkusz klatek FILM.png"""
import subprocess, sys
from palce import *
from PIL import Image, ImageDraw, ImageFont

P = np.load(sys.argv[1]); war = sys.argv[2]; TT = int(float(sys.argv[3]) / DT); z = int(sys.argv[5]) if len(sys.argv) > 5 else None; m = model(z or 0, "z-", losuj=z is not None)
Z, ob, cz, sl, kat, f = Proba([m])(P[None], np.zeros(1, int), war, TT); print(f"obroty {ob[0]:.1f}, trzyma {cz[0]:.1f} s, ślizg {sl[0] * 1000:.0f} mm, kąt {kat[0].min():.0f}–{kat[0].max():.0f}°")
W, H_ = 640, 720; m.vis.global_.offwidth, m.vis.global_.offheight = W, H_; m.vis.headlight.ambient[:] = .45; m.geom("rys").rgba[:] = [.97, .97, .97, 1]; d = mujoco.MjData(m); r = mujoco.Renderer(m, H_, W); cam = []
for az, el, di in ((60, -25, .42), (90, 89, .42)): c = mujoco.MjvCamera(); c.lookat[:] = [0, .06, -.01]; c.azimuth, c.elevation, c.distance = az, el, di; cam.append(c)
F = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * W}x{H_}", "-r", "50", "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", sys.argv[4]], stdin=subprocess.PIPE); sl, ark = [], []; cz_ = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
for n, i in enumerate(range(0, TT, 10)):
    d.qpos[:] = Z[0, i, 1:1 + m.nq]; mujoco.mj_forward(m, d); a = d.body("rysik").xmat.reshape(3, 3)[:, 2] * HL; p = d.body("rysik").xpos.copy(); sl = (sl + [(p + a, p - a)])[-16:]; O = []
    for c in cam:
        r.update_scene(d, camera=c)
        for j in range(1, len(sl)):
            for s_, kol in ((0, (.2, .8, 1)), (1, (1, .4, .2))): x = r.scene.geoms[r.scene.ngeom]; mujoco.mjv_initGeom(x, mujoco.mjtGeom.mjGEOM_CAPSULE, np.zeros(3), np.zeros(3), np.zeros(9), np.array([*kol, .8 * j / len(sl)], np.float32)); mujoco.mjv_connector(x, mujoco.mjtGeom.mjGEOM_CAPSULE, .0015, sl[j - 1][s_], sl[j][s_]); r.scene.ngeom += 1
        O.append(r.render())
    I = Image.fromarray(np.hstack(O)); e = ImageDraw.Draw(I); e.text((16, 12), "Z boku", font=cz_, fill="white", stroke_width=2, stroke_fill="black"); e.text((W + 16, 12), "Od dołu", font=cz_, fill="white", stroke_width=2, stroke_fill="black"); F.stdin.write(np.asarray(I).tobytes())
    if n >= 25 and n % 4 == 0 and len(ark) < 12: ark.append(I.resize((W // 1, H_ // 2)))
F.stdin.close(); F.wait(); k = Image.new("RGB", (W * 3, H_ // 2 * 4)); [k.paste(x, (W * (i % 3), H_ // 2 * (i // 3))) for i, x in enumerate(ark)]; k.save(sys.argv[4].replace(".mp4", ".png"))
