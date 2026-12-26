"""E35: ANIMACJA pokazowa, jak mogłoby wyglądać kręcenie rysikiem. Ruch wpisany ręcznie, bez nauki i bez symulacji sił: pozy są po prostu ustawiane.
Sprawdza tylko prędkości stawów i to, czy rysik nie przechodzi przez chwytak. python animacja.py FILM.mp4"""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E34"))
import mujoco, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scena import DL, STAWY, model

W, H, FPS, G = 1280, 720, 30, 9.81; rad = np.radians; CZ = {k: ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", k) for k in (24, 44)}
m = model(0, True, losuj=False, d415=True); m.vis.global_.offwidth, m.vis.global_.offheight = W, H; m.vis.headlight.ambient[:] = .35; d = mujoco.MjData(m); d.eq_active[:] = 0; d.mocap_pos[0] = [0, 0, -5]
b = m.geom("d415").id; m.geom_group[b] = 2; m.geom_matid[b] = -1; m.geom_rgba[b] = [.75, .75, .78, 1]; gr = m.geom("rysik").id; qa = [m.joint(n).qposadr[0] for n in STAWY]; ra = m.joint("rysik").qposadr[0]
for n in [f"grat{i}" for i in range(10)] + [f"kartka{i}" for i in range(4)] + ["drzwi1", "drzwi2"]: m.geom_rgba[m.geom(n).id, 3] = 0
for n in ("sciana", "tlo0", "tlo1", "tlo2", "tlo3", "stol"): i = m.geom(n).id; m.geom_matid[i] = -1; m.geom_rgba[i] = [.07, .08, .11, 1] if n != "stol" else [.16, .17, .21, 1]

# klatki: (stawy, kąt rysika w szczękach, stan lotu albo None, napis)
kl = []; ZAM, OTW = .13, .40
def pose(lift, elbow, flex, roll, g=ZAM, pan=0.0): return np.array([pan, lift, elbow, flex, rad(roll), g])
def seg(T, q, f, tyt):
    q0, f0 = (kl[-1][0], kl[-1][1]) if kl else (q, f); n = max(1, round(T * FPS))
    for i in range(1, n + 1): a = i / n; a = a * a * (3 - 2 * a); kl.append((q0 + a * (q - q0), f0 + a * (f - f0), None, tyt))
def lot(T, q, obrot, tyt):
    """Podrzut: rysik leci swobodnie (prawdziwe g), szczęki otwarte; ramię wraca w to samo miejsce i łapie."""
    q0, f0 = kl[-1][0], kl[-1][1]; n = round(T * FPS)
    for i in range(1, n + 1):
        a = i / n; p = q0 + np.sin(np.pi * a) * (q - q0); p[5] = ZAM + (OTW - ZAM) * min(1, 5 * min(a, 1 - a)); kl.append((p, f0 + obrot * a, .5 * G * (a * T) * (T - a * T), tyt))

P = np.pi; A = (-.9, .9, 0.0)
T1, T2, T3 = "1. Śmigło", "2. Wahadło między szczękami", "3. Podrzut z pół obrotem"
seg(1.0, pose(*A, 0), P, ""); seg(1.7, pose(*A, -150), P, T1); seg(2.4, pose(-.7, .75, -.05, 155), P, T1); seg(2.4, pose(-1.0, 1.0, .05, -150), P, T1); seg(2.0, pose(*A, 90), P, T1)
for s in (1, -1, 1, -1): seg(.65, pose(-.9 + .05 * s, .9, .3 * s, 90 - 30 * s), P - rad(30) - rad(28) * s, T2)
seg(.8, pose(*A, 90), P, T2)
for _ in range(3): seg(.4, pose(-.8, 1.1, .1, 90), P, T3); seg(.22, pose(-.95, .85, -.05, 90), kl[-1][1], T3); lot(.42, pose(-.9, 1.0, 0, 90), P, T3); seg(.3, pose(-.85, 1.05, .05, 90), kl[-1][1], T3); P = kl[-1][1]
seg(2.2, pose(*A, -150), P, "Finał"); seg(1.8, pose(-1.1, .7, 0, 0), P, "Finał"); seg(1.0, pose(-1.1, .7, 0, 0), P, "Finał")

Q = np.array([k[0] for k in kl]); v = np.degrees(np.abs(np.diff(Q, axis=0)) * FPS); print("najszybsze stawy °/s:", dict(zip(STAWY, v.max(0).round())), "(silnik w modelu: ok. 200)")
r = mujoco.Renderer(m, H, W); k = mujoco.MjvCamera(); k.lookat[:] = .2, 0, .24; k.distance, k.elevation = .62, -8; cel = np.array([.24, 0, .26])
film = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", sys.argv[1]], stdin=subprocess.PIPE)
slad, zle, start, dal = [], {}, None, 0.
for nr, (q, f, h, tyt) in enumerate(kl):
    d.qpos[qa] = q; mujoco.mj_kinematics(m, d); s = d.site("chwyt"); R = s.xmat.reshape(3, 3).copy(); g = s.xpos.copy()
    if h is None: start = (g, R)
    else: g, R = start[0] + [0, 0, h], start[1]
    o = np.cos(f) * R[:, 1] + np.sin(f) * R[:, 2]; M = np.stack([R[:, 0], np.cross(o, R[:, 0]), o], 1); u = np.zeros(4); mujoco.mju_mat2Quat(u, M.ravel()); d.qpos[ra:ra + 7] = np.r_[g, u]; mujoco.mj_forward(m, d)
    for c in d.contact[:d.ncon]:
        if gr in (c.geom1, c.geom2) and c.dist < -.003: zle.setdefault(tyt, []).append(round(-c.dist * 1000, 1))
    slad.append((g + o * DL / 2, g - o * DL / 2)); slad = slad[-14:]; cel += .06 * ((g if h is None else start[0] + [0, 0, .06]) * [.8, 1, .9] - cel); dal += .06 * ((1. if tyt == T3 else 0.) - dal); k.lookat[:] = cel + [0, 0, .09 * dal]; k.distance = .62 + .22 * dal; k.azimuth = 148 + 12 * np.sin(nr / len(kl) * 2 * np.pi); r.update_scene(d, camera=k)
    for i in range(1, len(slad)):
        for j, kol in ((0, (.2, .8, 1)), (1, (1, .45, .75))):
            x = r.scene.geoms[r.scene.ngeom]; mujoco.mjv_initGeom(x, mujoco.mjtGeom.mjGEOM_CAPSULE, np.zeros(3), np.zeros(3), np.zeros(9), np.array([*kol, .75 * i / len(slad)], np.float32)); mujoco.mjv_connector(x, mujoco.mjtGeom.mjGEOM_CAPSULE, .0022 * i / len(slad) + .0004, slad[i - 1][j], slad[i][j]); x.emission = .8; r.scene.ngeom += 1
    p = Image.fromarray(r.render()); e = ImageDraw.Draw(p); e.text((28, 22), tyt, font=CZ[44], fill="white", stroke_width=2, stroke_fill="black"); e.text((28, H - 46), "Animacja: tak to mogłoby wyglądać. Ruch wpisany ręcznie, nie nauczony.", font=CZ[24], fill="white", stroke_width=2, stroke_fill="black"); film.stdin.write(np.asarray(p).tobytes())
film.stdin.close(); film.wait(); print("sekund", round(len(kl) / FPS, 1), "| klatki, w których rysik wchodzi w chwytak ponad 3 mm:", {a: (len(b), max(b)) for a, b in zle.items()})
