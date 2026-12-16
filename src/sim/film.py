"""Film z nagrania (src/sim/nagrywanie.py): rysowanie offline, napisy, montaż do MP4 przez ffmpeg. Do użycia w kolejnych eksperymentach.

    s = Scena3D(opis_sceny, rozm=(800, 1240)); rgb = s.klatka(qpos)
    with Mp4("film.mp4") as f: f.klatka(rgb)      # 1080p, 30 kl./s, H.264"""
import functools
import subprocess

import cv2
import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import kamera as K
from . import pchanie as P

W, H, FPS = 1920, 1080, 30
TLO, TEKST, SZARY, LINIA, AKC, POM, ZIEL, CZERW = (14, 17, 22), (240, 242, 245), (150, 158, 170), (44, 50, 60), (90, 165, 255), (255, 150, 70), (70, 205, 130), (240, 90, 90)


class Mp4:
    def __init__(s, plik, rozm=(W, H), fps=FPS, crf=19, koduj="libx264"):
        s.rozm, s.n, s.fps = rozm, 0, fps
        s.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{rozm[0]}x{rozm[1]}", "-r", str(fps), "-i", "-", "-an", "-c:v", koduj, "-threads", "2", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(plik)], stdin=subprocess.PIPE)

    def klatka(s, x, ile=1):
        assert x.shape == (s.rozm[1], s.rozm[0], 3), x.shape
        for _ in range(ile):
            s.p.stdin.write(x.tobytes()); s.n += 1

    def __enter__(s):
        return s

    def __exit__(s, *a):
        s.p.stdin.close()
        if s.p.wait():
            raise RuntimeError("ffmpeg")


@functools.lru_cache(None)
def czcionka(r, gruba=False):
    return ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", r, index=1 if gruba else 0)


@functools.lru_cache(3000)
def _napis(t, r, gruba):
    f = czcionka(r, gruba); b = f.getbbox(t or " "); im = Image.new("L", (b[2] + 4, b[3] + 6), 0); ImageDraw.Draw(im).text((0, 0), t, font=f, fill=255); return np.asarray(im, np.float32)[..., None] / 255


def napis(x, t, xy, r=26, kol=TEKST, gruba=False, od="l", alfa=1.0):
    """Tekst z polskimi znakami. xy: lewy (l), środkowy (s) albo prawy (p) górny róg."""
    m = _napis(str(t), r, gruba); a, b = int(xy[0] - dict(l=0, s=m.shape[1] / 2, p=m.shape[1])[od]), int(xy[1]); x0, y0 = max(a, 0), max(b, 0); x1, y1 = min(a + m.shape[1], x.shape[1]), min(b + m.shape[0], x.shape[0])
    if x1 > x0 and y1 > y0:
        q = m[y0 - b : y1 - b, x0 - a : x1 - a] * alfa; w = x[y0:y1, x0:x1]; w[:] = (w * (1 - q) + np.array(kol, np.float32) * q).astype(np.uint8)
    return m.shape[1]


def ramka(x, xy, rozm, kol, alfa=1.0):
    a, b = int(xy[0]), int(xy[1]); w = x[max(b, 0) : b + int(rozm[1]), max(a, 0) : a + int(rozm[0])]; w[:] = (w * (1 - alfa) + np.array(kol, np.float32) * alfa).astype(np.uint8)


def linia(x, p, kol, gr=2, zamk=False, przer=0):
    """Łamana z wygładzaniem; przer > 0: kreskowana."""
    p = np.asarray(p, float)
    if len(p) < 2:
        return
    if przer:
        q = np.r_[p, p[:1]] if zamk else p; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        for a in np.arange(0, d[-1], 2 * przer):
            t = np.linspace(a, min(a + przer, d[-1]), 5); linia(x, np.column_stack([np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]), kol, gr)
        return
    cv2.polylines(x, [np.round(p * 8).astype(np.int32)], zamk, kol, gr, cv2.LINE_AA, 3)


def pole(x, p, kol, alfa):
    y = x.copy(); cv2.fillPoly(y, [np.round(np.asarray(p, float) * 8).astype(np.int32)], kol, cv2.LINE_AA, 3); x[:] = cv2.addWeighted(y, alfa, x, 1 - alfa, 0)


class Scena3D:
    """Widok z zewnątrz, tylko dla widza. Ten sam robot i klocek co w nagraniu, ładniejsze światło i stół."""

    def __init__(s, opis, rozm, warunki=None, patrz=(0.0, -0.155, 0.06), odl=0.74, azym=128.0, elew=-27.0, fovy=38):
        k = P.Klocek(half=tuple(opis["half"]), ksztalt=opis.get("ksztalt", "box")); war = warunki or K.Warunki(); t = K._xml(k, war)
        t = t.replace("</worldbody>", '<light name="boczna" pos="-0.5 -0.9 0.8" dir="0.5 0.75 -0.8" directional="false" castshadow="false" diffuse="0.28 0.30 0.34" specular="0.15 0.15 0.15"/></worldbody>')
        t = t.replace("<asset>", '<asset><texture name="niebo" type="skybox" builtin="gradient" rgb1="0.10 0.12 0.15" rgb2="0.04 0.05 0.065" width="256" height="256"/>', 1).replace("<worldbody>", f'<visual><global offwidth="{rozm[1]}" offheight="{rozm[0]}"/><quality shadowsize="4096" offsamples="4"/></visual><worldbody>', 1)
        s.m = mujoco.MjModel.from_xml_string(t); s.m.vis.global_.fovy = fovy; s.d, s.rozm = mujoco.MjData(s.m), rozm
        s.m.vis.headlight.ambient[:], s.m.vis.headlight.diffuse[:], s.m.vis.headlight.specular[:] = 0.30, 0.18, 0.05
        s.r = mujoco.Renderer(s.m, *rozm); s.c = mujoco.MjvCamera(); s.c.lookat[:], s.c.distance, s.c.azimuth, s.c.elevation = patrz, odl, azym, elew; s.fovy = fovy

    def klatka(s, qpos):
        s.d.qpos[:] = np.asarray(qpos, float)[: s.m.nq]; mujoco.mj_forward(s.m, s.d); s.r.update_scene(s.d, camera=s.c); return s.r.render().copy()

    def rzut(s, xyz):
        """Punkty świata → piksele widoku zewnętrznego (nakładki dla widza)."""
        g = s.r.scene.camera; c = np.mean([np.array(q.pos) for q in g], 0); f, u = np.array(g[0].forward), np.array(g[0].up); p = np.atleast_2d(xyz) - c; z = p @ f; sk = 0.5 * s.rozm[0] / np.tan(np.radians(s.fovy) / 2)
        return np.column_stack([s.rozm[1] / 2 + sk * (p @ np.cross(f, u)) / z, s.rozm[0] / 2 - sk * (p @ u) / z])
