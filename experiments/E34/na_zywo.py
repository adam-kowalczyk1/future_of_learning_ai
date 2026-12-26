"""E34: podgląd ucznia na żywo w oknie. python na_zywo.py SIEC.pt FILM.mp4 [ile prób] [ziarno] [bez_okna]
Duży obraz: widok z boku. Małe: dokładnie to, co widzi sieć (z opóźnieniem kamer). Kolejne próby z losowania, bez wybierania. q zamyka. Etap 2: D415=1 przed poleceniem; plik nauczyciela też działa."""
import subprocess
import sys
import time

import cv2
import mujoco
import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont

import uczen as U
from scena import model, ustaw, wyglady

CZC = {k: ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", k) for k in (22, 34)}


def main():
    ile = int(sys.argv[3]) if len(sys.argv) > 3 else 8; z = int(sys.argv[4]) if len(sys.argv) > 4 else 8888; okno = len(sys.argv) < 6; WYG = 88_000_000; h1, w1 = 720, 960
    pl = torch.load(sys.argv[1], map_location=U.URZ); na = U.nauczyciel(sys.argv[1]) if "akt" in pl else None; s = None if na else U.nowy(pl["uczen"]).eval(); kl = U.Klasa(1, z, 1, wyg=WYG, poziom=1.0, ruch=.03, bank=300, watki=1); kl.sw.lmin = 1.0; kl.sw.reset([0]); kl.nowe(np.array([0]))
    m = model(0, True, losuj=False, d415=U.D415); m.vis.global_.offwidth, m.vis.global_.offheight = w1, h1; d = mujoco.MjData(m); wyg = wyglady(m, WYG + np.arange(400)); r = mujoco.Renderer(m, h1, w1)
    if U.D415: b = m.geom("d415").id; m.geom_group[b] = 2; m.geom_matid[b] = -1
    k = mujoco.MjvCamera(); k.lookat[:] = .2, 0, .14; k.distance, k.azimuth, k.elevation = .95, 140, -18
    film = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w1 + 400}x{h1}", "-r", "30", "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", sys.argv[2]], stdin=subprocess.PIPE); zegar = [time.time()]; wyn = []

    def pokaz(S, i1, i2, napis, kolor=(255, 255, 255)):
        q = S[:kl.nq].copy(); a = kl.sw.ra + 3; q[a:a + 4] /= np.linalg.norm(q[a:a + 4]); d.qpos[:] = q; d.mocap_pos[0], d.mocap_quat[0] = S[kl.nq:kl.nq + 3], S[kl.nq + 3:]
        if U.D415: m.geom_matid[b] = -1; m.geom_rgba[b] = [.75, .75, .78, 1]
        mujoco.mj_forward(m, d); r.update_scene(d, camera=k)
        o = np.full((h1, w1 + 400, 3), 25, np.uint8); o[:, :w1] = r.render(); 
        if U.D415: o[40:260, w1:] = cv2.resize(i1[0], (400, 220))
        else: o[40:340, w1:] = cv2.resize(i1[0], (400, 300)); o[400:700, w1:] = cv2.resize(i2[0], (400, 300))[:, :, None]
        p = Image.fromarray(o); e = ImageDraw.Draw(p); e.text((w1 + 8, 8), "Obraz z D415 na nadgarstku" if U.D415 else "Sieć widzi: kamera nieruchoma", font=CZC[22], fill="white")
        if U.D415:
            w = bool(kl.sw.wid[0]); e.text((w1 + 8, 280), "RYSIK W KADRZE" if w else ("pamięta, gdzie był" if kl.sw.tw[0] >= 0 else "SZUKA RYSIKA"), font=CZC[34], fill=(90, 230, 120) if w else (255, 200, 90))
            if na: e.multiline_text((w1 + 8, 340), "To jest nauczyciel: nie patrzy na\nobraz. Położenie rysika zna tylko\nwtedy, gdy ma go w kadrze.", font=CZC[22], fill=(180, 180, 180))
        else: e.text((w1 + 8, 368), "Sieć widzi: kamera na nadgarstku", font=CZC[22], fill="white")
        e.rectangle((0, 0, w1, 50), fill=(25, 25, 25)); e.text((12, 7), napis, font=CZC[34], fill=kolor)
        o = np.array(p)[:, :, ::-1].copy(); film.stdin.write(o.tobytes()); zegar[0] = max(zegar[0] + 1 / 30, time.time() - .1)
        if okno:
            cv2.imshow("E34 na zywo", o)
            if cv2.waitKey(max(1, int((zegar[0] - time.time()) * 1000))) == ord("q"): raise KeyboardInterrupt

    if okno: cv2.namedWindow("E34 na zywo"); cv2.setWindowProperty("E34 na zywo", cv2.WND_PROP_TOPMOST, 1)
    try:
        for nr in range(1, ile + 1):
            h = torch.zeros((1, 1, 512), device=U.URZ); ustaw(m, wyg[kl.oczy.wk[0] % 400]); S0 = kl._teraz()[0]
            while True:
                i1, i2, c = kl.widok()
                if na: a = na(torch.as_tensor(kl.sw.obs()), False)[2].detach().numpy()
                else: a, h = s.krok(i1, i2, c, h)
                t = kl.sw.t[0]; inf = kl.krok(a)[3]; kon = inf["koniec"][0]; S1 = S0 if kon else kl._teraz()[0]; pusc = kl.sw.eq[0] == 0
                for j in (1, 2, 3): pokaz(S0 + (S1 - S0) * j / 3, i1, i2, f"Próba {nr} z {ile}   {t / 10:.1f} s   " + ("dłoń puściła rysik" if pusc and not kon else ""))
                S0 = S1
                if kon: break
            ok = inf["udane"][0] > 0 and not inf["dlon"][0]; co = "złapany i utrzymany" if ok else "uderzenie w dłoń" if inf["dlon"][0] else "rysik upadł" if inf["upadl"][0] else "nie zdążył"; wyn.append((nr, co, float(t + 1) / 10))
            for _ in range(45): pokaz(S1, i1, i2, f"Próba {nr}: {co}", (90, 230, 120) if ok else (255, 130, 110))
    except KeyboardInterrupt: print("zamknięte przez użytkownika")
    kl.oczy.koniec(); film.stdin.close(); film.wait(); print(wyn)


if __name__ == "__main__": main()
