"""Podgląd E5b (TYLKO symulacja): uczniowie E5b na SO-ARM100 (So100Torque, MuJoCo) obok siebie na tym samym ruchomym celu.
Zielona półprzezroczysta kopia ramienia = cel. Jedno ziarno — ilustracja, nie wynik.
Użycie: .venv/bin/python scripts/podglad_E5b.py [--seed 0 --M 10 --task 3 --out to_human/podglad/E5b_C2_M10_s0.mp4]
"""
import argparse
import importlib.util
import json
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
NAMES = {"KLASYKA": "klasyka (PD przy napędzie)", "OSOBNO": "OSOBNO", "RAZEM_pelne": "RAZEM, pełny gradient",
         "RAZEM_odciete": "RAZEM, gradient odcięty", "WYKONAWCA_SAM": "wykonawca bez planisty", "JEDEN": "jeden model"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--M", type=int, default=10)
    ap.add_argument("--task", type=int, default=3)
    ap.add_argument("--d", type=int, default=5)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    torch.set_num_threads(1)
    body, M, d = E.BodyC2(), a.M, a.d
    M1, m, T, every = E.m1_of(body, M), body.sim.m, body.sim.p.T, 3
    q0, tgt = body._tasks(1, torch.Generator().manual_seed(a.task), True)
    torques = {}
    for L in NAMES:
        stem = E.OUT / f"E5b_C2_{L}_M{M}_s{a.seed}"
        if L == "KLASYKA":
            k = json.load(open(f"{stem}.klasyka.json"))
            ctrl = E.Klasyka(k["kp"], k["kd"], body.gravity(), body.umax)
        else:
            ctrl = E.make(L, body, a.seed, M)
            ctrl.load_state_dict(torch.load(f"{stem}.pt"))
        rec = []
        with torch.no_grad():
            E.rollout(ctrl, body.plant(body.world(d), q0), q0, torch.zeros_like(q0), tgt, T, d, M, M1,
                      gen=torch.Generator().manual_seed(1), noise=1.0, rec=rec)
        torques[L] = [r[3][0].double().numpy() for r in rec]
    datas = {L: mujoco.MjData(m) for L in NAMES}
    for x in datas.values():
        x.qpos[:] = q0[0].double().numpy()
    d_cel, r = mujoco.MjData(m), mujoco.Renderer(m, 240, 320)
    d_mid = mujoco.MjData(m)
    d_mid.qpos[:] = ((body.lo + body.hi) / 2).double().numpy()
    mujoco.mj_forward(m, d_mid)
    cam = mujoco.MjvCamera()
    cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = d_mid.xpos[1:].mean(0), 1.4 * m.stat.extent, 165, -14
    opt, pert = mujoco.MjvOption(), mujoco.MjvPerturb()
    font = next((ImageFont.truetype(f, 14) for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial Unicode.ttf") if Path(f).exists()), None)
    big = next((ImageFont.truetype(f, 17) for f in ("/System/Library/Fonts/Supplemental/Arial.ttf",) if Path(f).exists()), font)
    err, tmp = {L: 0.0 for L in NAMES}, Path(tempfile.mkdtemp())
    for t in range(T):
        qt = tgt(t + 1)[0][0].double().numpy()
        for L, x in datas.items():
            x.ctrl[:] = body.sim.TAU_MAX * torques[L][t]
            mujoco.mj_step(m, x, body.sim.p.sub)
            err[L] += float(np.abs(x.qpos - qt).mean())
        if t % every:
            continue
        d_cel.qpos[:] = qt
        mujoco.mj_forward(m, d_cel)
        tiles = []
        for L, x in datas.items():
            r.update_scene(x, camera=cam)
            n0 = r.scene.ngeom
            mujoco.mjv_addGeoms(m, d_cel, opt, pert, mujoco.mjtCatBit.mjCAT_DYNAMIC, r.scene)
            for i in range(n0, r.scene.ngeom):
                r.scene.geoms[i].rgba[:] = (0.2, 0.85, 0.3, 0.35)
            px = r.render().copy()
            px[px.sum(2) == 0] = (58, 62, 70)
            im = Image.fromarray(px)
            dr = ImageDraw.Draw(im)
            dr.text((8, 6), NAMES[L], fill=(255, 255, 255), font=font)
            dr.text((8, 218), f"średni błąd: {err[L] / (t + 1):.3f} rad", fill=(170, 240, 170), font=font)
            tiles.append(np.asarray(im))
        grid = np.concatenate([np.concatenate(tiles[:3], 1), np.concatenate(tiles[3:], 1)], 0)
        head = Image.new("RGB", (960, 34), (30, 32, 38))
        ImageDraw.Draw(head).text((10, 8), f"E5b, SO-ARM100 (MuJoCo): plan co {M * 10} ms, opóźnienie {d * 10} ms, ziarno {a.seed} (ilustracja)   t = {t / 100:.2f} s",
                                  fill=(255, 255, 255), font=big)
        Image.fromarray(np.concatenate([np.asarray(head), grid], 0)).save(tmp / f"{t // every:04d}.png")
    out = ROOT / (a.out or f"to_human/podglad/E5b_C2_M{M}_s{a.seed}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(round(100 / every)), "-i", str(tmp / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", str(out)], check=True)
    print(out, {L: round(v / T, 4) for L, v in err.items()})


if __name__ == "__main__":
    main()
