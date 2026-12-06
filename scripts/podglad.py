"""Podgląd (TYLKO symulacja): SO-ARM100 w MuJoCo (So100Torque, moment) śledzi ruchomy cel; klasyka z E5b przy napędzie
(PD + grawitacja, cel tylko z chwili planowania co M kroków, opóźnienie wiadomości d). Cel = półprzezroczysta kopia ramienia.
Użycie: .venv/bin/python scripts/podglad.py --out to_human/podglad/so100_klasyka.mp4 [--M 10 --d 5 --seed 3]
"""
import argparse
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

import mujoco
import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("E5b", ROOT / "scripts" / "E5b.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="to_human/podglad/so100_klasyka.mp4")
    ap.add_argument("--M", type=int, default=10)
    ap.add_argument("--d", type=int, default=5)
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--kp", type=float, default=22.4)
    ap.add_argument("--kd", type=float, default=2.4)
    a = ap.parse_args()
    torch.set_num_threads(1)
    body = E.BodyC2()
    m, T, every = body.sim.m, body.sim.p.T, 3
    q0, tgt = body._tasks(1, torch.Generator().manual_seed(a.seed), True)
    C = E.Klasyka(a.kp, a.kd, body.gravity(), body.umax)
    rec = []
    with torch.no_grad():
        J, _ = E.rollout(C, body.plant(body.world(a.d), q0), q0, torch.zeros_like(q0), tgt, T, a.d, a.M,
                         gen=torch.Generator().manual_seed(1), noise=1.0, rec=rec)
    # odtworzenie trajektorii w MuJoCo z zapisanych momentów (ta sama fizyka, ten sam start)
    d_rob, d_cel = mujoco.MjData(m), mujoco.MjData(m)
    d_rob.qpos[:] = q0[0].double().numpy()
    r = mujoco.Renderer(m, 480, 640)
    cam = mujoco.MjvCamera()
    d_mid = mujoco.MjData(m)
    d_mid.qpos[:] = ((body.lo + body.hi) / 2).double().numpy()
    mujoco.mj_forward(m, d_mid)
    cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = d_mid.xpos[1:].mean(0), 1.4 * m.stat.extent, 165, -14
    opt, pert = mujoco.MjvOption(), mujoco.MjvPerturb()
    font = None
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial Unicode.ttf"):
        if Path(f).exists():
            font = ImageFont.truetype(f, 18)
            break
    tmp = Path(tempfile.mkdtemp())
    err = 0.0
    for t in range(T):
        d_rob.ctrl[:] = body.sim.TAU_MAX * rec[t][3][0].double().numpy()
        mujoco.mj_step(m, d_rob, body.sim.p.sub)
        qt = tgt(t + 1)[0][0].double().numpy()
        err += float(np.abs(d_rob.qpos - qt).mean())
        if t % every:
            continue
        d_cel.qpos[:] = qt
        mujoco.mj_forward(m, d_cel)
        r.update_scene(d_rob, camera=cam)
        n0 = r.scene.ngeom
        mujoco.mjv_addGeoms(m, d_cel, opt, pert, mujoco.mjtCatBit.mjCAT_DYNAMIC, r.scene)
        for i in range(n0, r.scene.ngeom):  # cel: półprzezroczysta, zielona kopia ramienia
            r.scene.geoms[i].rgba[:] = (0.2, 0.85, 0.3, 0.35)
        px = r.render().copy()
        px[px.sum(2) == 0] = (58, 62, 70)  # tło: model nie ma podłogi ani nieba
        img = Image.fromarray(px)
        dr = ImageDraw.Draw(img)
        dr.text((12, 10), f"SO-ARM100 (MuJoCo), klasyka przy napędzie   t = {t / 100:.2f} s", fill=(255, 255, 255), font=font)
        dr.text((12, 34), f"zielony = cel (znany tylko co {a.M * 10} ms), opóźnienie {a.d * 10} ms", fill=(170, 240, 170), font=font)
        dr.text((12, 446), f"średni błąd stawów do tej chwili: {err / (t + 1):.3f} rad", fill=(255, 255, 255), font=font)
        img.save(tmp / f"{t // every:04d}.png")
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(round(100 / every)), "-i", str(tmp / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", str(out)], check=True)
    print(out, "J z pętli:", round(J.item(), 4), "J z odtworzenia:", round(err / T, 4))


if __name__ == "__main__":
    main()
