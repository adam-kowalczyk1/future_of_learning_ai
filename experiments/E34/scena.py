"""E34: scena ramię SO-101 + Apple Pencil 1. gen. w dłoni. `model(ziarno, wyglad)` buduje jeden losowy świat.

Liczby z prawdziwego ramienia (experiments/R1/PROCEDURA.md): serwa przy P = 16 uginają się pod ciężarem o 1–4°,
kamera na ramieniu spóźnia się o 73 ms, nieruchoma o ok. 150 ms. Tu serwo jest więc miękką sprężyną, a nie sztywnym napędem z Menagerie."""
import re
from pathlib import Path

import mujoco
import numpy as np

from siatki import uprosc

KAT = Path(__file__).resolve().parents[2] / "data/so101_tabletop/robotstudio_so101"
STAWY = ("shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper")
DL, PROM = 0.1757, 0.00445  # Apple Pencil 1. gen.: długość i promień (m), 20,7 g; oś z rysika biegnie od nasadki (−) do końcówki (+)
CHWYT = (-0.0035, 0.0, -0.088)  # środek chwytu w układzie członu „gripper”
KAM_NADG = np.array([-.072, -.052, 0.0])  # poprawka kierunku kamery na nadgarstku: szczęka ma być tam, gdzie na nagraniu z 23.12.2026
KROK, PODKROKI = 0.1, 20       # decyzja 10 razy na sekundę
CZUJ = [("chwyt_p", 3), ("chwyt_R", 9), ("rys_p", 3), ("rys_R", 9), ("dlon_p", 3), ("st", 3), ("ru", 3), ("dl", 3), ("sl", 3)]  # ostatnie cztery: kontakt [czy, siła 3D bez „czy”]

DODATKI = """
<asset>
  <texture name="tlo" type="skybox" builtin="gradient" rgb1="0.8 0.78 0.74" rgb2="0.5 0.48 0.45" width="64" height="384"/>
  <material name="stol" rgba="0.08 0.07 0.07 1" specular="0.3" shininess="0.3"/>
  <material name="sciana" rgba="0.85 0.82 0.76 1"/>
  <material name="bialy" rgba="0.94 0.94 0.95 1" specular="0.6" shininess="0.7"/>
  <material name="srebro" rgba="0.6 0.6 0.62 1" specular="0.9" shininess="0.9"/>
  <material name="skora" rgba="0.80 0.58 0.47 1"/>
  <material name="rekaw" rgba="0.1 0.1 0.1 1"/>
</asset>
<worldbody>
  <light name="l1" pos="0 0 1.6" dir="0.2 0 -1" diffuse="0.7 0.7 0.7"/>
  <light name="l2" pos="0.8 -0.6 1.0" dir="-0.6 0.5 -0.6" diffuse="0.25 0.25 0.25"/>
  <geom name="stol" type="box" size="0.45 0.6 0.015" pos="0.25 0 -0.0172" material="stol"/>
  <geom name="sciana" class="ozdoba" type="box" size="0.01 1.6 1.2" pos="-0.35 0 0.3" material="sciana"/>
  <geom name="drzwi1" class="ozdoba" type="box" size="0.012 0.02 1.2" pos="-0.345 -0.3 0.3" rgba="0.5 0.48 0.45 1"/>
  <geom name="drzwi2" class="ozdoba" type="box" size="0.012 0.03 1.2" pos="-0.345 0.4 0.3" rgba="0.5 0.48 0.45 1"/>
  %GRATY%
  <camera name="stala" pos="0.85 0.1 0.35" xyaxes="0 1 0 -0.3 0 1" fovy="42.5"/>
  <body name="rysik" pos="0.3 0 0.2">
    <freejoint name="rysik"/>
    <inertial pos="0 0 -0.005" mass="0.0207" diaginertia="5.3e-5 5.3e-5 2.0e-7"/>
    <geom name="rysik" type="capsule" size="%R% %HC%" group="3" condim="4" friction="0.5 0.005 0.0005" solref="0.01 1"/>
    <geom class="ozdoba" type="cylinder" size="%R% 0.0765" pos="0 0 -0.0015" material="bialy"/>
    <geom class="ozdoba" type="capsule" size="%R% 0.0045" pos="0 0 -0.0788" material="bialy"/>
    <geom class="ozdoba" type="cylinder" size="0.00452 0.0022" pos="0 0 -0.0708" material="srebro"/>
    <geom name="konc" class="ozdoba" type="ellipsoid" size="%R% %R% 0.0130" pos="0 0 0.0748" material="bialy"/>
  </body>
  <body name="dlon" mocap="true" pos="0.3 0 0.15">
    <geom name="pal1" class="dlon" type="capsule" size="0.008 0.018" pos="0.012 0.018 0" euler="1.35 0 0.3"/>
    <geom name="pal2" class="dlon" type="capsule" size="0.008 0.022" pos="-0.012 0.022 0" euler="1.5 0 -0.2"/>
    <geom name="pal3" class="dlon" type="capsule" size="0.008 0.022" pos="0.002 0.045 -0.022" euler="0 1.5 0"/>
    <geom name="pal4" class="dlon" type="capsule" size="0.0075 0.02" pos="0.002 0.045 -0.038" euler="0 1.5 0"/>
    <geom name="wnetrze" class="dlon" type="ellipsoid" size="0.035 0.028 0.042" pos="0.002 0.062 -0.018"/>
    <geom name="nadg" class="dlon" type="capsule" size="0.024 0.03" pos="0.002 0.11 -0.045" euler="1.0 0 0"/>
    <geom name="reka" class="ozdoba" type="capsule" size="0.036 0.12" pos="0.002 0.24 -0.13" euler="1.0 0 0" material="rekaw"/>
  </body>
</worldbody>
<equality><weld name="trzyma" body1="dlon" body2="rysik" solref="0.02 1" solimp="0.9 0.95 0.001"/></equality>
<contact><exclude body1="dlon" body2="rysik"/></contact>
<sensor>
  <framepos name="chwyt_p" objtype="site" objname="chwyt"/><framexaxis name="chwyt_x" objtype="site" objname="chwyt"/><frameyaxis name="chwyt_y" objtype="site" objname="chwyt"/><framezaxis name="chwyt_z" objtype="site" objname="chwyt"/>
  <framepos name="rys_p" objtype="xbody" objname="rysik"/><framezaxis name="rys_z" objtype="xbody" objname="rysik"/>
  <framepos name="dlon_p" objtype="xbody" objname="dlon"/>
  <contact name="st" body1="gripper" body2="rysik" num="1" reduce="netforce" data="found force"/>
  <contact name="ru" body1="moving_jaw_so101_v1" body2="rysik" num="1" reduce="netforce" data="found force"/>
  <contact name="dl" subtree1="base" body2="dlon" num="1" reduce="netforce" data="found force"/>
  <contact name="sl" subtree1="base" geom2="stol" num="1" reduce="netforce" data="found force"/>
</sensor>
"""


def _d415(t):
    """Jedyna kamera etapu 2. Położenie i kierunek dopasowane do prawdziwej klatki z D415 na ramieniu (26.12.2026 17:42, dopasuj_d415.py; obrys białej szczęki zgodny w 96%).
    Obudowa 99 × 23 × 20 mm. Masa 72 g NIEPOTWIERDZONA (do zważenia)."""
    p, q = np.array([-0.03174, 0.07274, -0.05611]), np.array([0.922859, -0.384735, 0.000988, 0.017579]); R = np.zeros(9); mujoco.mju_quat2Mat(R, q); R = R.reshape(3, 3); g = p - p[0] * np.array([1, 0, 0]) + .011 * R[:, 2]  # obiektyw koloru jest z boku obudowy, a obudowa na środku uchwytu
    k = np.r_[1, -KAM_NADG / 2]; w = np.zeros(4); mujoco.mju_mulQuat(w, q, k / np.linalg.norm(k)); s = lambda v: " ".join(f"{x:.6f}" for x in v)  # `_wyglad` doda KAM_NADG, więc tu go odejmujemy
    a = 'pos="-0.00296 0.05436 -0.05310"\n                    quat="0.958280 -0.285792 -0.001556 0.004547" fovy="61"'; assert t.count(a) == 1
    return t.replace(a, f'pos="{s(p)}" quat="{s(w)}" fovy="42.5"').replace('<body name="camera_mount">', f'<body name="camera_mount"><geom name="d415" class="collision_gripper" type="box" size="0.0495 0.0115 0.010" pos="{s(g)}" quat="{s(q)}" mass="0.072" friction="0.4"/>', 1)


def _xml(wyglad, d415=False):
    t = (KAT / "so101.xml").read_text()
    if d415: t = _d415(t)
    t = t.replace('meshdir="assets"', f'meshdir="{KAT}/assets"')
    t = t.replace('<site group="3" name="gripperframe"', f'<site group="4" name="chwyt" pos="{CHWYT[0]} {CHWYT[1]} {CHWYT[2]}"/><site group="3" name="gripperframe"')
    t = t.replace('<default class="so101">', '<default class="ozdoba"><geom contype="0" conaffinity="0" group="2"/></default><default class="dlon"><geom group="1" material="skora" condim="1" friction="0.4"/></default><default class="so101">', 1)
    g = ""
    if wyglad:  # graty przy ścianie i na stole (położenie i kolor losuje `_wyglad`): sieć ma nie mylić ich z rysikiem
        for i in range(10): g += f'<geom name="grat{i}" class="ozdoba" type="{("box", "cylinder", "capsule")[i % 3]}" size="0.01 0.01 0.01" pos="0 0 -1"/>\n'
    d = DODATKI.replace("%GRATY%", g).replace("%R%", str(PROM)).replace("%HC%", str(DL / 2 - PROM))
    return t.replace("</mujoco>", d + "</mujoco>")


_SIATKI = {}


def model(ziarno=0, wyglad=False, losuj=True, d415=False):
    """wyglad=False: sama fizyka (bez ozdób, szybka). wyglad=True: do rysowania. To samo ziarno → ta sama fizyka."""
    rf, rw = np.random.default_rng([34, ziarno]), np.random.default_rng([35, ziarno])
    sp = mujoco.MjSpec.from_string(_xml(wyglad, d415))
    for m in sp.meshes:
        if "gripper_part" in m.file: continue
        if m.file not in _SIATKI: _SIATKI[m.file] = uprosc(KAT / "assets" / m.file)
        w, f = _SIATKI[m.file]; m.name = Path(m.file).stem; m.file = ""; m.uservert, m.userface = w.ravel(), f.ravel(); m.inertia = mujoco.mjtMeshInertia.mjMESH_INERTIA_CONVEX
    if d415 and wyglad: _wzory(sp)
    if not wyglad:
        for g in list(sp.geoms):
            if g.contype == 0 and g.conaffinity == 0 and g.name not in ("rysik",) and not (g.mass > 0): sp.delete(g)
    m = sp.compile()
    m.opt.timestep = KROK / PODKROKI
    m.stat.extent = .6; m.vis.map.znear = .008; m.vis.map.zfar = 12  # bez tego kamera na nadgarstku ucinała rysik z bliska
    u = (lambda a, b, n=None: rf.uniform(a, b, n)) if losuj else (lambda a, b, n=None: np.full(n, (a + b) / 2) if n else (a + b) / 2)
    kp = u(15, 40, 6); kv = u(0.6, 1.6, 6); F = u(1.6, 2.9, 6); F[5] = u(0.35, 0.9)
    kp[5] = u(8, 20); kv[5] = u(.3, .8)
    m.actuator_gainprm[:, 0] = kp; m.actuator_biasprm[:, 1] = -kp; m.actuator_biasprm[:, 2] = -kv
    m.actuator_forcerange[:, 0], m.actuator_forcerange[:, 1] = -F, F
    v = [m.joint(n).dofadr[0] for n in STAWY]; m.dof_frictionloss[v] = u(0.03, 0.15, 6)
    for b in ("gripper", "moving_jaw_so101_v1"):
        i = m.body_geomadr[m.body(b).id]; m.geom_friction[i:i + m.body_geomnum[m.body(b).id], 0] = u(0.5, 1.1)
    r = m.body("rysik").id; k = u(0.85, 1.2); m.body_mass[r] *= k; m.body_inertia[r] *= k
    v = m.jnt_dofadr[m.joint("rysik").id]; m.dof_armature[v + 3:v + 6] = 5e-6  # bez tego lekki rysik w szczękach wybuchał (171 razy na 128 światów; z tym 0)
    if wyglad: _wyglad(m, rw)
    return m


N_WZ = 32


def _wzory(sp):
    """Etap 2: wzorzyste tła (jak podkładka na prawdziwym biurku), ściany dookoła i kartki. Kolor i przydział losuje `_wyglad`."""
    r = np.random.default_rng(77); n = 256; y, x = np.mgrid[:n, :n] / n
    def szum(k): F = np.fft.fft2(r.normal(size=(n, n))); f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; z = np.fft.ifft2(F * np.exp(-(f / k) ** 2)).real; return z / z.std()
    for i in range(N_WZ):
        p = np.sort(r.uniform(0, 1, (4, 1)), 0) * 255 * (1 + r.normal(0, .12, (4, 3))); k = r.uniform(4, 30); a = szum(k); w = p[np.digitize(a, [-.6, .1, .8])]
        if i % 4 == 1: q = r.uniform(4, 25); w = p[((np.floor(x * q + .3 * a * r.random()) + (np.floor(y * q) if r.random() < .5 else 0)) % 2 * 3).astype(int)]  # pasy, szachownica
        if i % 4 == 2: w = p[3 * (np.abs(szum(k * .6)) < r.uniform(.1, .3)).astype(int)]                                                                # cienkie, kręte linie
        if i % 4 == 3: w = p[2] + (p[3] - p[2]) * (np.sin(40 * x + 2 * szum(3)) * .3 + szum(60) * .1)[..., None]                                         # słoje, tkanina
        t = sp.add_texture(); t.name = f"wz{i}"; t.type = mujoco.mjtTexture.mjTEXTURE_2D; t.width = t.height = n; t.nchannel = 3; t.data = np.clip(w, 0, 255).astype(np.uint8).tobytes()
        m = sp.add_material(); m.name = f"wz{i}"; m.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = f"wz{i}"; m.texuniform = True; m.texrepeat = [q := r.uniform(1.5, 5), q]; m.specular = .1
    B = mujoco.mjtGeom.mjGEOM_BOX
    for nz, s, p in [("tlo0", [.01, 2, 1.6], [1.6, 0, .6]), ("tlo1", [1.6, .01, 1.6], [.3, 1.5, .6]), ("tlo2", [1.6, .01, 1.6], [.3, -1.5, .6]), ("tlo3", [2, 2, .01], [.3, 0, -.75])] + [(f"kartka{i}", [.1, .07, .0005], [0, 0, -1]) for i in range(4)]:
        g = sp.worldbody.add_geom(); g.name, g.type, g.size, g.pos, g.contype, g.conaffinity, g.group = nz, B, s, p, 0, 0, 2


def _wyglad_d415(m, r):
    """Mebel, podłoga, stół: raz gładkie, raz we wzór; na stole jasne kartki i ciemne rzeczy."""
    def los(n, p):
        g = m.geom(n).id; wz = r.random() < p; m.geom_matid[g] = m.material(f"wz{r.integers(N_WZ)}").id if wz else -1; m.geom_rgba[g] = [*((np.ones(3) * r.uniform(.4, 1.1) * (1 + r.normal(0, .06, 3))).clip(0, 1) if wz else (r.uniform(0, 1, 3) if r.random() < .4 else np.clip(r.uniform(.02, 1) + r.normal(0, .04, 3), 0, 1))), 1]
    for n, p in (("stol", .7), ("sciana", .3), ("tlo0", .5), ("tlo1", .5), ("tlo2", .5), ("tlo3", .6)): los(n, p)
    for i in range(4):
        if r.random() < .5: continue
        g = m.geom(f"kartka{i}").id; h = r.uniform(.0005, .012); m.geom_size[g] = [r.uniform(.03, .16), r.uniform(.01, .11), h]; m.geom_pos[g] = [r.uniform(-.05, .6), r.uniform(-.5, .5), -.0022 + h + .0004 * i]; a = r.uniform(0, 3.1); m.geom_quat[g] = [np.cos(a / 2), 0, 0, np.sin(a / 2)]
        m.geom_rgba[g] = [*np.clip((r.uniform(.8, 1) if r.random() < .6 else r.uniform(.02, .3)) + r.normal(0, .02, 3), 0, 1), 1]


def _patrz(poz, cel, obrot=0.0):
    z = np.asarray(poz, float) - cel; z /= np.linalg.norm(z); x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); R = np.stack([x, np.cross(z, x), z], 1)
    c, s = np.cos(obrot), np.sin(obrot); q = np.zeros(4); mujoco.mju_mat2Quat(q, (R @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])).ravel()); return q


POLA = ("mat_rgba", "geom_rgba", "geom_size", "geom_pos", "geom_quat", "light_diffuse", "light_pos", "light_dir", "cam_pos", "cam_quat", "cam_fovy", "geom_matid")


def wyglady(m, ziarna):
    """Wiele wyglądów na jednym modelu do rysowania: lista słowników {pole: tablica}; `ustaw` podmienia je w miejscu."""
    baza = {p: getattr(m, p).copy() for p in POLA}; out = []
    for z in ziarna:
        for p in POLA: getattr(m, p)[:] = baza[p]
        _wyglad(m, np.random.default_rng([35, int(z)])); out.append({p: getattr(m, p).copy() for p in POLA} | dict(a=m.vis.headlight.ambient.copy(), d=m.vis.headlight.diffuse.copy()))
    return out


def ustaw(m, w):
    for p in POLA: getattr(m, p)[:] = w[p]
    m.vis.headlight.ambient[:], m.vis.headlight.diffuse[:] = w["a"], w["d"]


def _wyglad(m, r):
    """Wygląd wokół prawdziwego stanowiska z 23.12: białe ramię, czarny stół, jasne drzwi; do tego losowe odchyłki."""
    def mat(n, k): m.mat_rgba[m.material(n).id, :3] = np.clip(k, 0, 1)
    szary = lambda a, b, s=.04: r.uniform(a, b) + r.normal(0, s, 3)
    ramie = szary(.75, .97, .02) if r.random() < .75 else r.uniform(0, 1, 3)
    for i in range(m.nmat):
        n = m.material(i).name
        if n.endswith("_material"): mat(n, szary(.03, .15, .01) if "sts" in n or (n.startswith("moving_jaw") and r.random() < .7) else ramie)
    mat("stol", szary(.02, .2, .02) if r.random() < .7 else r.uniform(0, 1, 3)); mat("sciana", szary(.5, .95) if r.random() < .7 else r.uniform(0, 1, 3))
    mat("skora", np.array([.80, .58, .47]) * r.uniform(.35, 1.2) + r.normal(0, .03, 3)); mat("rekaw", r.uniform(0, 1, 3) if r.random() < .5 else szary(.02, .2, .02))
    mat("bialy", szary(.85, 1., .015)); m.geom_rgba[m.geom("konc").id] = [*np.clip(szary(.35, 1., .02), 0, 1), 1] ; m.geom_matid[m.geom("konc").id] = -1
    for i in range(10):
        if r.random() < .45: continue
        k = m.geom(f"grat{i}").id; s = r.uniform(.004, .07, 3); m.geom_size[k] = s; m.geom_rgba[k] = [*(r.uniform(0, 1, 3) if r.random() < .6 else szary(.7, 1)), 1]
        m.geom_pos[k] = [r.uniform(-.3, .5), r.choice([-1, 1]) * r.uniform(.32, .6), s[2]] if r.random() < .5 else [-.3, r.uniform(-.8, .8), r.uniform(0, .8)]
        a = r.normal(size=4) if r.random() < .3 else np.array([np.cos(z := r.uniform(0, 3)), 0, 0, np.sin(z)]); m.geom_quat[k] = a / np.linalg.norm(a)
    m.light_diffuse[:] = r.uniform(.1, .9, (2, 1)) * (1 + r.normal(0, .05, (2, 3))); m.light_pos[:, :2] += r.uniform(-.8, .8, (2, 2)); m.light_dir[:] = np.array([.2, 0, .05]) - m.light_pos; m.light_dir[:] /= np.linalg.norm(m.light_dir, axis=1, keepdims=True)
    m.vis.headlight.ambient[:] = r.uniform(.1, .45); m.vis.headlight.diffuse[:] = r.uniform(0, .35); 
    k = m.camera("stala").id; a = r.uniform(-.6, .6); o = r.uniform(.6, .85)  # kamera przed ramieniem, trochę z boku, jak boczna z 23.12
    m.cam_pos[k] = [.12 + o * np.cos(a), o * np.sin(a), r.uniform(.2, .5)]; m.cam_quat[k] = _patrz(m.cam_pos[k], np.array([.15, 0, .15]) + r.uniform(-.03, .03, 3), r.normal(0, .03)); m.cam_fovy[k] = r.uniform(40, 45)
    k = m.camera("wrist_cam").id; m.cam_pos[k] += r.uniform(-.006, .006, 3); q = np.r_[1, (KAM_NADG + r.normal(0, .05, 3)) / 2]; mujoco.mju_mulQuat(m.cam_quat[k], m.cam_quat[k].copy(), q / np.linalg.norm(q)); m.cam_fovy[k] = r.uniform(69, 83)
    if mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "d415") >= 0: m.cam_fovy[k] = r.uniform(41, 44); _wyglad_d415(m, r)


if __name__ == "__main__":
    import time, sys, cv2
    m = model(0, False, losuj=False); print("fizyka: geometrii", m.ngeom, "czujniki", m.nsensordata, [(m.sensor(i).name, m.sensor_adr[i], m.sensor_dim[i]) for i in range(m.nsensor)])
    d = mujoco.MjData(m); t = time.time(); mujoco.mj_step(m, d, 5000); print("kroków/s", round(5000 / (time.time() - t)))
    rz = []
    for z in range(int(sys.argv[2]) if len(sys.argv) > 2 else 6):
        m = model(z, True); d = mujoco.MjData(m); q = [m.joint(n).qposadr[0] for n in STAWY]; d.qpos[q] = np.array([0, -.6, .5, .6, 0, .9]) + .3 * np.random.default_rng(z).normal(size=6); mujoco.mj_forward(m, d)
        s = d.site("chwyt"); R = s.xmat.reshape(3, 3); d.qpos[m.joint("rysik").qposadr[0]:][:3] = s.xpos + .07 * -R[:, 2]; d.mocap_pos[0] = d.qpos[m.joint("rysik").qposadr[0]:][:3] - [0, 0, .04]; mujoco.mj_forward(m, d)
        rr = mujoco.Renderer(m, 240, 320); rr.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0; o = []
        for c in ("stala", "wrist_cam"): rr.update_scene(d, camera=c); o.append(rr.render().copy())
        if z == 0:
            r2 = mujoco.Renderer(m, 96, 128); r2.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0; t = time.time()
            for _ in range(300): r2.update_scene(d, camera="stala"); r2.render()
            print("obrazów 128x96/s", round(300 / (time.time() - t)))
        rz.append(np.vstack(o))
    cv2.imwrite(sys.argv[1], np.hstack(rz)[:, :, ::-1])
