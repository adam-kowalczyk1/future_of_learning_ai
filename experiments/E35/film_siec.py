"""E35: film sieci kręcącej w dwóch palcach; kolejne próby z losowania, bez wybierania. [TWARDE=1] python film_siec.py WAR CHWYT_MM MALA.npy DUZA.pt|- FILM.mp4 [SEK] [ILE] [ZIARNO] [LOT 0|1]"""
import subprocess, sys
import mujoco, numpy as np, torch, nauczyciel_palce as N
from PIL import Image, ImageDraw, ImageFont

A = sys.argv; war = A[1]; N.CEL_A = float(A[2]) / 1000; SEK = float(A[6]) if len(A) > 6 else 8; n = int(A[7]) if len(A) > 7 else 4; zi = int(A[8]) if len(A) > 8 else 970; lot = float(A[9]) if len(A) > 9 else 0
sw = N.Swiat(n, zi, war, bank=n, lot=lot, watki=1, baza=7_000_000); sw.idx[:] = np.arange(n); sw.W = np.load(A[3]); ak = None
if A[4] != "-": ak = N.Aktor(len(N.STER[war])); P = torch.load(A[4], map_location="cpu", weights_only=False); ak.load_state_dict(P["akt"]); sw.pop = P.get("pop", .7)
W, H = 640, 720; F = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * W}x{H}", "-r", "50", "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", A[5]], stdin=subprocess.PIPE); cz = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
S, O = [], []; z = np.ones(n, bool); ob = np.zeros(n); kon = np.full(n, int(SEK / N.KROK))
for t in range(int(SEK / N.KROK)):
    S.append(sw.stan.copy()); O.append(ob.copy()); a = np.zeros((n, len(N.STER[war])))
    if ak is not None:
        with torch.no_grad(): a = ak(torch.as_tensor(sw.obs()), False)[0].numpy()
    _, up, i = sw.krok(a); kon[z & up] = t; z &= ~up; ob += i["obr"] * z
print("obroty", ob.round(1).tolist(), "trzyma do końca", z.tolist(), "wypadł po s", [None if y else round(k * N.KROK, 1) for y, k in zip(z, kon)]); ark = []
for j in range(n):
    m = sw.m[j]; m.vis.global_.offwidth, m.vis.global_.offheight = W, H; m.vis.headlight.ambient[:] = .45; d = mujoco.MjData(m); r = mujoco.Renderer(m, H, W); cam = []; sl = []
    for az, el, di in ((60, -25, .42), (90, 89, .42)): c = mujoco.MjvCamera(); c.lookat[:] = [0, .06, -.01]; c.azimuth, c.elevation, c.distance = az, el, di; cam.append(c)
    for t in range(min(len(S), kon[j] + 25)):
        d.qpos[:] = S[t][j, 1:1 + m.nq]; mujoco.mj_kinematics(m, d); mujoco.mj_camlight(m, d); a = d.body("rysik").xmat.reshape(3, 3)[:, 2] * N.HL; p = d.body("rysik").xpos.copy(); sl = (sl + [(p + a, p - a)])[-16:]; K = []
        for c in cam:
            r.update_scene(d, camera=c)
            for k in range(1, len(sl)):
                for s_, kol in ((0, (.2, .8, 1)), (1, (1, .4, .2))): x = r.scene.geoms[r.scene.ngeom]; mujoco.mjv_initGeom(x, mujoco.mjtGeom.mjGEOM_CAPSULE, np.zeros(3), np.zeros(3), np.zeros(9), np.array([*kol, .8 * k / len(sl)], np.float32)); mujoco.mjv_connector(x, mujoco.mjtGeom.mjGEOM_CAPSULE, .0015, sl[k - 1][s_], sl[k][s_]); r.scene.ngeom += 1
            K.append(r.render())
        I = Image.fromarray(np.hstack(K)); e = ImageDraw.Draw(I); e.text((16, 12), f"Próba {j + 1} z {n}   {t * N.KROK:.1f} s   obroty: {O[t][j]:.1f}" + ("   WYPADŁ" if t >= kon[j] else ""), font=cz, fill="white", stroke_width=2, stroke_fill="black"); e.text((W + 16, 12), "Od dołu", font=cz, fill="white", stroke_width=2, stroke_fill="black"); F.stdin.write(np.asarray(I).tobytes())
        if j == 0 and 100 <= t < 100 + 12 * 4 and t % 4 == 0: ark.append(I.resize((W, H // 2)))
    r.close()
F.stdin.close(); F.wait(); k = Image.new("RGB", (W * 3, H // 2 * 4)); [k.paste(x, (W * (i % 3), H // 2 * (i // 3))) for i, x in enumerate(ark)]; k.save(A[5].replace(".mp4", ".png"))
