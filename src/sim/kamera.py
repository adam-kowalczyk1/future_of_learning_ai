"""E23: prawdziwy obraz RGB z wirtualnej kamery (MuJoCo). Osobny model WYŁĄCZNIE do rysowania: dostaje pozycje ciał ze świata fizycznego i zwraca piksele. Fizyka (pchanie.py) bez zmian.
Kamery: „gora” (stała, nad stołem) i „nadgarstek” (przykręcona do chwytaka). Zakłócenia: światło, cień, szum matrycy, rozmycie, przesunięcie kamery wobec kalibracji.
Robot dostaje tylko `zdjecie()` i skalibrowaną macierz `H_kal` (z błędem kalibracji), nigdy stanu klocka. Nachylenie stołu to nachylenie całego stanowiska razem z kamerą, więc na obrazie go nie widać."""
import dataclasses

import cv2
import mujoco
import numpy as np

from . import pchanie as P

ROZM = (240, 320)  # wysokość, szerokość [piksele]
STOL_RGB, KLOCEK_RGB = (0.72, 0.68, 0.60), (0.16, 0.42, 0.78)


@dataclasses.dataclass
class Warunki:
    """Wygląd sceny i wady kamery. Domyślnie: warunki z dzieciństwa."""
    jasnosc: float = 1.0
    kierunek: tuple = (0.3, 0.4)  # przesunięcie lampy nad stołem [m]
    barwa: tuple = (1.0, 1.0, 1.0)
    szum: float = 3.0  # odchylenie szumu matrycy [poziomy 0–255]
    rozmycie: float = 0.6  # [piksele]
    przes_mm: tuple = (0.0, 0.0, 0.0)  # kamera stoi gdzie indziej, niż myśli kalibracja
    obrot_deg: tuple = (0.0, 0.0, 0.0)
    klocek_rgb: tuple = KLOCEK_RGB
    stol_rgb: tuple = STOL_RGB
    faktura: bool = False  # wzór na stole
    polysk: float = 0.0  # 0 mat, 1 błyszczący
    ksztalt: str = "box"  # box | elipsa | walec


def _xml(k: P.Klocek, w: Warunki):
    h = k.half
    zasob, graniastoslup = P.bryla(k)
    geom = {"box": graniastoslup, "elipsa": f'type="ellipsoid" size="{h[0]} {h[1]} {h[2]}"', "walec": f'type="cylinder" size="{(h[0] + h[1]) / 2} {h[2]}"'}[w.ksztalt]
    t = P.XML.read_text().replace('meshdir="assets/"', f'meshdir="{P.XML.parent / "assets"}/"')
    rgb = lambda c: " ".join(f"{v:.3f}" for v in c)
    ciemny = tuple(0.75 * v for v in w.stol_rgb)
    t = t.replace("<asset>", f"""<asset>{zasob}
    <texture name="stol" type="2d" builtin="{'checker' if w.faktura else 'flat'}" rgb1="{rgb(w.stol_rgb)}" rgb2="{rgb(ciemny if w.faktura else w.stol_rgb)}" width="256" height="256"/>
    <material name="stol" texture="stol" texrepeat="14 14" reflectance="0" specular="0.1"/>
    <material name="klocek" rgba="{rgb(w.klocek_rgb)} 1" specular="{w.polysk}" shininess="{0.2 + 0.6 * w.polysk}"/>""", 1)
    i = t.index('<body name="Fixed_Jaw"'); j = t.index(">", i) + 1
    t = t[:j] + '\n<camera name="nadgarstek" pos="0 0.005 0.062" xyaxes="1 0 0 0 0.342 -0.940" fovy="100"/>' + t[j:]
    L = w.jasnosc
    return t.replace("</worldbody>", f"""
    <light name="lampa" pos="{w.kierunek[0]} {-0.19 + w.kierunek[1]} 0.9" dir="{-w.kierunek[0]} {-w.kierunek[1]} -0.9" directional="false" cutoff="75" exponent="1" castshadow="true" diffuse="{0.75 * L * w.barwa[0]} {0.75 * L * w.barwa[1]} {0.75 * L * w.barwa[2]}" ambient="0 0 0" specular="0.1 0.1 0.1"/>
    <geom name="stol" type="plane" size="0.6 0.6 0.05" material="stol" contype="0" conaffinity="0"/>
    <camera name="gora" pos="0 -0.46 0.50" xyaxes="1 0 0 0 0.872 0.489" fovy="34"/>
    <body name="klocek" pos="0 -0.2 {h[2]}"><freejoint name="klocek"/><geom name="klocek" {geom} material="klocek" contype="0" conaffinity="0"/></body>
  </worldbody>""")


# pozycja ramienia do zdjęcia: wybrana przez programistę przy montażu (najlepsza widoczność na siatce położeń klocka), taka sama dla wszystkich wariantów percepcji
POZA = {"gora": np.array([1.57, *P.HOME[1:]]), "nadgarstek": np.array([0, -1.9, 2.2, 1.6, P.HOME[4], 0.0])}


class Kamera:
    def __init__(s, klocek, ktora="gora", warunki=None, seed=0, rozm=ROZM, poza=None, droga=1.0):
        """poza: 6 kątów ramienia w chwili zdjęcia (None = tam, gdzie ramię naprawdę stoi; robot zna własne kąty). Ruch do tej pozycji odbywa się wysoko nad klockiem i nie jest symulowany, tylko liczony do czasu."""
        s.k, s.ktora, s.w, s.rozm, s.rng, s.poza = klocek, ktora, warunki or Warunki(), rozm, np.random.default_rng([seed, 2300]), poza
        s.zero = np.zeros(5)  # E23: przesunięte zera serw [rad]; robot o tym nie wie
        s.droga = droga  # osłabiony napęd: ramię staje w HOME + droga·(zadane − HOME); robot o tym nie wie
        s.m = mujoco.MjModel.from_xml_string(_xml(klocek, s.w)); s.d = mujoco.MjData(s.m)
        s.m.vis.headlight.ambient[:], s.m.vis.headlight.diffuse[:], s.m.vis.headlight.specular[:] = 0.28 * s.w.jasnosc, 0.12 * s.w.jasnosc, 0
        s.r = mujoco.Renderer(s.m, *rozm)
        s.id = mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_CAMERA, ktora)
        s.bq = s.m.jnt_qposadr[mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_JOINT, "klocek")]
        s.H_kal = s._homografia(0.0)  # to, co robot wie o kamerze: zmierzone przy montażu
        s.kal = (s.d.cam_xpos[s.id].copy(), s.d.cam_xmat[s.id].reshape(3, 3).copy(), 0.5 * rozm[0] / np.tan(np.radians(s.m.cam_fovy[s.id]) / 2))
        e = np.radians(s.w.obrot_deg)  # potem kamera się przestawiła albo pomiar był niedokładny
        q = np.zeros(4); mujoco.mju_euler2Quat(q, e, "xyz")
        s.m.cam_pos[s.id] += 1e-3 * np.array(s.w.przes_mm)
        n = np.zeros(4); mujoco.mju_mulQuat(n, s.m.cam_quat[s.id], q); s.m.cam_quat[s.id] = n

    def _stan(s, q_ramie, klocek7):
        s.d.qpos[:6], s.d.qpos[s.bq : s.bq + 7] = q_ramie, klocek7
        mujoco.mj_forward(s.m, s.d)

    def rzut_kal(s, xyz):
        """Punkty świata → piksele według kalibracji robota (nie według prawdziwego ustawienia kamery)."""
        c, R, f = s.kal
        p = (xyz - c) @ R
        return np.stack([s.rozm[1] / 2 - 0.5 - f * p[..., 0] / p[..., 2], s.rozm[0] / 2 - 0.5 + f * p[..., 1] / p[..., 2]], -1)

    def maska_ramienia(s, poza=None):
        """Gdzie na obrazie robot spodziewa się własnego ramienia: z własnych kątów i własnego modelu, bez wiedzy o klocku."""
        s._stan(poza if poza is not None else s.poza if s.poza is not None else np.r_[P.HOME[:5], s.m.jnt_range[5, 0]], [0, -5.0, s.k.half[2], 1, 0, 0, 0])
        s.r.enable_segmentation_rendering(); s.r.update_scene(s.d, camera=s.id); g = s.r.render()[..., 0].copy(); s.r.disable_segmentation_rendering()
        stol = mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_GEOM, "stol")
        return (g >= 0) & (g != stol)

    def widocznosc(s, swiat):
        """TYLKO DO OCENY (nie dla robota): jaka część sylwetki klocka jest widoczna w kadrze, 0–1."""
        s._stan(swiat.d.qpos[:6] if s.poza is None else s.poza, swiat.d.qpos[swiat.bq : swiat.bq + 7])
        g, n = mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_GEOM, "klocek"), []
        s.r.enable_segmentation_rendering()
        for ukryj in (False, True):
            o = mujoco.MjvOption()
            if ukryj:  # samo ramię znika
                o.geomgroup[:] = 0; o.geomgroup[0] = 1
            s.r.update_scene(s.d, camera=s.id, scene_option=o)
            n.append(int((s.r.render()[..., 0] == g).sum()))
        s.r.disable_segmentation_rendering()
        b, t = swiat.d.qpos[swiat.bq : swiat.bq + 3], swiat.stan()[2]
        c, q = np.cos(t), np.sin(t)
        r = s.rzut([[b[0] + i * s.k.half[0] * c - j * s.k.half[1] * q, b[1] + i * s.k.half[0] * q + j * s.k.half[1] * c, z] for i in (-1, 1) for j in (-1, 1) for z in (0, 2 * s.k.half[2])])
        w = ((r >= 0) & (r < (s.rozm[1], s.rozm[0]))).all(1).mean()  # rogi w kadrze
        return min(n[0] / max(n[1], 1), w), n[1]

    def rzut(s, xyz):
        """Punkty świata → piksele, przy obecnym ustawieniu kamery."""
        p = (np.atleast_2d(xyz) - s.d.cam_xpos[s.id]) @ s.d.cam_xmat[s.id].reshape(3, 3)
        f = 0.5 * s.rozm[0] / np.tan(np.radians(s.m.cam_fovy[s.id]) / 2)
        return np.column_stack([s.rozm[1] / 2 - 0.5 - f * p[:, 0] / p[:, 2], s.rozm[0] / 2 - 0.5 + f * p[:, 1] / p[:, 2]])

    def _homografia(s, z):
        """Piksele → płaszczyzna z = const stołu [m], dla ramienia w pozycji spoczynkowej."""
        s._stan(np.r_[P.HOME[:5], s.m.jnt_range[5, 0]] if s.poza is None else s.poza, [0, -0.2, s.k.half[2], 1, 0, 0, 0])
        q = np.array([[x, y, z] for x in (-0.1, 0.1) for y in (-0.24, -0.15)])
        return cv2.findHomography(s.rzut(q), q[:, :2])[0]

    def zepsuj(s, zero=None, zgiecie=None):
        """Uszkodzenia, których robot nie ma w swoim modelu: zera serw [5, rad] albo chwytak zgięty o kwaternion."""
        if zero is not None:
            s.zero = np.asarray(zero, float)
        if zgiecie is not None:
            j = mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_BODY, "Fixed_Jaw"); n = np.zeros(4)
            mujoco.mju_mulQuat(n, s.m.body_quat[j], np.asarray(zgiecie, float)); s.m.body_quat[j] = n

    def _naprawde(s, q):
        q = np.array(q, float); q[:5] = P.HOME[:5] + s.droga * (q[:5] - P.HOME[:5]) + s.zero; return q

    def zdjecie(s, swiat, poza=None):
        """RGB uint8 [wys, szer, 3] tego, co kamera widzi teraz w świecie fizycznym. poza: inna zadana pozycja ramienia (samokalibracja)."""
        z = s.poza if poza is None else poza
        s._stan(swiat.d.qpos[:6] if z is None else s._naprawde(z), swiat.d.qpos[swiat.bq : swiat.bq + 7])
        s.r.update_scene(s.d, camera=s.id)
        x = s.r.render().astype(np.float32)
        if s.w.rozmycie:
            x = cv2.GaussianBlur(x, (0, 0), s.w.rozmycie)
        return np.clip(x + s.w.szum * s.rng.standard_normal(x.shape), 0, 255).astype(np.uint8)
