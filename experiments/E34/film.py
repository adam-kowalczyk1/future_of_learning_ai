"""E34: film z prób. python film.py SIEC.pt WYJSCIE.mp4 [ruch] [ile]   Rozpoznaje nauczyciela i ucznia po pliku; z lewej kamera nieruchoma, z prawej na nadgarstku (tak jak widzi uczeń, tylko ostrzej)."""
import subprocess
import sys

import cv2
import mujoco
import numpy as np
import torch

import uczen as U
from scena import model, ustaw, wyglady


def main():
    p = torch.load(sys.argv[1], map_location=U.URZ); ruch = float(sys.argv[3]) if len(sys.argv) > 3 else 0; n = int(sys.argv[4]) if len(sys.argv) > 4 else 6; cz = "uczen" in p
    kl = U.Klasa(n, 7777, 1, wyg=77_000_000, poziom=1.0, ruch=ruch, bank=300, watki=1); m = model(0, True, losuj=False); d = mujoco.MjData(m); wyg = wyglady(m, 77_000_000 + np.arange(400)); r = mujoco.Renderer(m, 240, 320); r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0
    i1, i2, c = kl.widok(); h = torch.zeros((1, n, 384), device=U.URZ)
    if cz:
        s = U.Uczen().to(U.URZ); s(U.T1(i1[:, None]), U.T2(i2[:, None]), torch.as_tensor(c[:, None], device=U.URZ), h); s.load_state_dict(p["uczen"]); s.eval()
    else: s = U.Aktor().to(U.URZ); s.load_state_dict(p["akt"])
    kl_f = [[] for _ in range(n)]; zyw = np.ones(n, bool); wyn = [""] * n; wk = kl.oczy.wk.copy()
    for t in range(121):
        S = kl._teraz()
        for i in np.flatnonzero(zyw):
            ustaw(m, wyg[wk[i] % 400]); d.qpos[:], d.mocap_pos[0], d.mocap_quat[0] = S[i, :kl.nq], S[i, kl.nq:kl.nq + 3], S[i, kl.nq + 3:]; mujoco.mj_forward(m, d); k = []
            for q in ("stala", "wrist_cam"): r.update_scene(d, camera=q); k.append(r.render().copy())
            k[1] = np.repeat(cv2.cvtColor(k[1], cv2.COLOR_RGB2GRAY)[:, :, None], 3, 2); o = np.hstack(k).copy(); cv2.putText(o, "TRZYMA" if kl.sw.trz[i] >= 10 else ("puszczony" if kl.sw.eq[i] == 0 else f"{t / 10:.1f} s"), (8, 230), 0, .6, (0, 200, 60) if kl.sw.trz[i] >= 10 else (255, 160, 0), 2); kl_f[i].append(o)
        with torch.no_grad():
            if cz: a, _, h = s(U.T1(i1[:, None]), U.T2(i2[:, None]), torch.as_tensor(c[:, None], device=U.URZ), h); a = a[:, 0].cpu().numpy()
            else: a = s(torch.as_tensor(kl.sw.obs(), device=U.URZ), False)[2].cpu().numpy()
        inf = kl.krok(a)[3]; k = zyw & inf["koniec"]
        for i in np.flatnonzero(k): wyn[i] = "złapany" if inf["udane"][i] else "nieudane"
        zyw &= ~inf["koniec"]; i1, i2, c = kl.widok()
        if not zyw.any(): break
    kl.oczy.koniec(); print(wyn, [len(k) / 10 for k in kl_f]); f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "640x240", "-r", "10", "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", sys.argv[2]], stdin=subprocess.PIPE)
    for k in kl_f:
        for o in k: f.stdin.write(o.tobytes())
    f.stdin.close(); f.wait()
    cv2.imwrite(sys.argv[2].replace(".mp4", ".png"), np.vstack([np.hstack([k[int(j)] for j in np.linspace(0, len(k) - 1, 4)]) for k in kl_f])[:, :, ::-1])


if __name__ == "__main__": main()
