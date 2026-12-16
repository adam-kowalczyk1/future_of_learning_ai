"""E9: ramię SO-ARM100 (serwa pozycyjne) pcha płaski klocek po stole w MuJoCo. Tylko symulacja.

Pchnięcie jest zadane względem zaobserwowanego klocka: kąt podejścia phi (w układzie klocka), punkt styku s
(przesunięcie w poprzek kierunku pchnięcia) i długość d (ok. tyle, o ile przesunie się klocek pchnięty w środek).
Końcówkę stałej szczęki prowadzi kinematyka odwrotna (szczęka pionowo w dół); ramię zaczyna i kończy w pozycji „home”.
Stan klocka (x, y, kąt) jest zwracany z szumem jak z kamery. W łacie szumu tarcie klocka o stół jest losowane
dla każdego pchnięcia (śliska plama: klocek po pchnięciu sunie nieprzewidywalnie daleko).
"""
from dataclasses import dataclass
from pathlib import Path
import os

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
XML = ROOT / "data/dl_menagerie/repo/trs_so_arm100/so_arm100.xml"
HOME = np.array([0, -1.57, 1.57, 1.57, -1.57, 0.0])
TIP = np.array([0.0089, -0.1014, 0.0])  # końcówka stałej szczęki w układzie ciała Fixed_Jaw
Z_PUSH, Z_UP = 0.015, 0.045  # wysokość końcówki przy pchaniu i przy przenoszeniu [m]
CLEAR, OFF = 0.05, 0.03  # start pchnięcia: CLEAR za środkiem klocka; koniec: (d − OFF) za środkiem
SPEED = 0.08  # prędkość końcówki przy pchaniu [m/s]
STOL = (-0.12, 0.12, -0.25, -0.14)  # dozwolone położenia środka klocka: x_min, x_max, y_min, y_max [m]
LATA = (0.06, 0.12, -0.195, -0.14)  # łata szumu (róg stołu; 1/8 powierzchni), te same współrzędne
LATA_MU = (0.005, 1.0)  # zakres tarcia w łacie (losowane log-jednostajnie dla każdego pchnięcia)
PHI, S, D = (-np.pi, np.pi), (-0.03, 0.03), (0.005, 0.09)  # zakresy parametrów pchnięcia
GRID = (-0.32, -0.36, 0.01, 65, 35)  # mapa zasięgu: x0, y0, krok, nx, ny


@dataclass
class Klocek:
    half: tuple = (0.02, 0.02, 0.015)  # półwymiary [m]
    mass: float = 0.05
    fric: float = 0.6
    sym: int = 4  # rząd symetrii obrotowej (kwadrat 4, prostokąt 2): kąt liczy się modulo 2π / sym
    ksztalt: str = "box"  # box | owal | trojkat | szesciokat (graniastosłupy, E23)


def bryla(k, nazwa="klocek"):
    """→ (zasób, atrybuty geom) w MJCF. Graniastosłup o środku ciężkości podstawy w początku układu i dłuższej osi wzdłuż x."""
    h = k.half
    if k.ksztalt == "box":
        return "", f'type="box" size="{h[0]} {h[1]} {h[2]}"'
    w = {"owal": [(np.cos(t), np.sin(t)) for t in np.arange(24) * np.pi / 12], "trojkat": [(4 / 3, 0), (-2 / 3, 1), (-2 / 3, -1)], "szesciokat": [(1, 0), (0.5, 1), (-0.5, 1), (-1, 0), (-0.5, -1), (0.5, -1)]}[k.ksztalt]
    v = " ".join(f"{x * h[0]:.5f} {y * h[1]:.5f} {z * h[2]:.5f}" for z in (-1, 1) for x, y in w)
    return f'<mesh name="{nazwa}_siatka" vertex="{v}"/>', f'type="mesh" mesh="{nazwa}_siatka"'


KWADRAT = Klocek()
PROSTOKAT = Klocek(half=(0.03, 0.015, 0.015), mass=0.10, fric=0.3, sym=2)


def w_prostokacie(xy, r, margin=0.0):
    xy = np.asarray(xy)
    return (xy[..., 0] >= r[0] + margin) & (xy[..., 0] <= r[1] - margin) & (xy[..., 1] >= r[2] + margin) & (xy[..., 1] <= r[3] - margin)


def roznica_kata(a, b, sym=1):
    """Najmniejsza różnica kątów a − b z uwzględnieniem symetrii klocka, w (−π/sym, π/sym]."""
    p = 2 * np.pi / sym
    return (np.asarray(a) - np.asarray(b) + p / 2) % p - p / 2


def punkty_pchniecia(stan, phi, s, d):
    """Początek i koniec drogi końcówki (świat) dla pchnięć (phi, s, d) względem klocka w stanie (x, y, kąt)."""
    stan, phi, s, d = (np.asarray(v, dtype=float) for v in (stan, phi, s, d))
    a = stan[..., 2] + phi
    u = np.stack([np.cos(a), np.sin(a)], -1)
    n = np.stack([-u[..., 1], u[..., 0]], -1)
    base = stan[..., :2] + s[..., None] * n
    return base - CLEAR * u, base + (d[..., None] - OFF) * u


class Pchanie:
    def __init__(s, klocek: Klocek = KWADRAT, seed=0, lata=True, sigma_xy=0.0015, sigma_th=np.radians(1.0)):
        s.k, s.lata, s.sigma = klocek, lata, np.array([sigma_xy, sigma_xy, sigma_th])
        s.rng = np.random.default_rng(seed)
        h = klocek.half
        txt = XML.read_text().replace('meshdir="assets/"', f'meshdir="{XML.parent / "assets"}/"')
        zasob, geom = bryla(klocek)
        if zasob:
            txt = txt.replace("<asset>", "<asset>" + zasob, 1)
        txt = txt.replace("</worldbody>", f"""
    <geom name="stol" type="plane" size="0 0 0.05" contype="1" conaffinity="0" friction="0.001 0.005 0.0001"/>
    <body name="klocek" pos="0 -0.2 {h[2]}">
      <freejoint name="klocek"/>
      <geom name="klocek" {geom} mass="{klocek.mass}" contype="0" conaffinity="5" friction="{klocek.fric} 0.005 0.0001"/>
    </body>
  </worldbody>""")
        s.m = m = mujoco.MjModel.from_xml_string(txt)
        for g in range(m.ngeom):  # ze stołem styka się tylko klocek; z klockiem tylko szczęki chwytaka
            if mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) in ("stol", "klocek"):
                continue
            body = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g])
            m.geom_contype[g], m.geom_conaffinity[g] = (4 if body in ("Fixed_Jaw", "Moving_Jaw") and m.geom_group[g] == 3 else 0), 0
        s.d, s._ik = mujoco.MjData(m), mujoco.MjData(m)
        s.jaw = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "Fixed_Jaw")
        s.gk = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "klocek")
        s.bq = m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, "klocek")]
        s.bv = m.jnt_dofadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, "klocek")]
        s.zamkniete = m.jnt_range[5, 0]
        s.zasieg = s._mapa_zasiegu()
        s.czas_sym = 0.0  # łączny czas symulacji [s]
        s.reset()

    # ---------- kinematyka ----------
    def _tip(s, d):
        return d.xpos[s.jaw] + d.xmat[s.jaw].reshape(3, 3) @ TIP

    def ik(s, target, q0, iters=200):
        """Kąty 5 stawów, przy których końcówka szczęki jest w target, a szczęka wskazuje pionowo w dół."""
        m, dd, q = s.m, s._ik, np.array(q0, dtype=float)
        jp, jr = np.zeros((3, m.nv)), np.zeros((3, m.nv))
        for _ in range(iters):
            dd.qpos[:6] = q
            mujoco.mj_kinematics(m, dd); mujoco.mj_comPos(m, dd)
            p = s._tip(dd)
            ea = np.cross(dd.xmat[s.jaw].reshape(3, 3) @ np.array([0, -1.0, 0]), np.array([0, 0, -1.0]))
            e = target - p
            if np.abs(e).max() < 2e-4 and np.abs(ea).max() < 5e-3:
                return q, True
            mujoco.mj_jac(m, dd, jp, jr, p, s.jaw)
            J, err = np.vstack([jp[:, :5], jr[:, :5]]), np.concatenate([e, 0.3 * ea])
            dq = J.T @ np.linalg.solve(J @ J.T + 1e-4 * np.eye(6), err)
            q[:5] = np.clip(q[:5] + np.clip(dq, -0.2, 0.2), m.jnt_range[:5, 0], m.jnt_range[:5, 1])
        return q, False

    def _mapa_zasiegu(s):
        """Siatka punktów stołu, do których końcówka sięga na obu wysokościach (liczona raz, zapisywana w data/)."""
        f = ROOT / "data/zasieg_so100_pchanie.npy"
        if f.exists():
            return np.load(f)
        x0, y0, st, nx, ny = GRID
        ok = np.array([[all(s.ik(np.array([x0 + i * st, y0 + j * st, z]), HOME)[1] for z in (Z_PUSH, Z_UP)) for j in range(ny)] for i in range(nx)])
        tmp = f.with_suffix(f".{os.getpid()}.npy")
        np.save(tmp, ok); os.replace(tmp, f)
        return ok

    def osiagalne(s, xy):
        """Czy punkty (..., 2) leżą w zasięgu końcówki — razem z sąsiednimi punktami siatki (zapas na brzegu)."""
        x0, y0, st, nx, ny = GRID
        xy = np.asarray(xy)
        i, j = np.rint((xy[..., 0] - x0) / st).astype(int), np.rint((xy[..., 1] - y0) / st).astype(int)
        ok = (i >= 1) & (i < nx - 1) & (j >= 1) & (j < ny - 1)
        i, j = np.clip(i, 1, nx - 2), np.clip(j, 1, ny - 2)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                ok = ok & s.zasieg[i + di, j + dj]
        return ok

    def mozna(s, stan, phi, sk, d):
        """Czy pchnięcia (wektory phi, sk, d) względem klocka w stanie `stan` mieszczą się w zasięgu ramienia."""
        a, b = punkty_pchniecia(stan, phi, sk, d)
        return np.all([s.osiagalne(a + t * (b - a)) for t in (0, 0.25, 0.5, 0.75, 1)], 0)

    # ---------- klocek ----------
    def stan(s):
        """Prawdziwy stan klocka (x, y, kąt)."""
        w, x, y, z = s.d.qpos[s.bq + 3: s.bq + 7]
        return np.array([s.d.qpos[s.bq], s.d.qpos[s.bq + 1], np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))])

    def obs(s):
        """Stan klocka z szumem jak z kamery."""
        return s.stan() + s.sigma * s.rng.standard_normal(3)

    def lezy(s):
        """Klocek leży płasko na stole i w dozwolonym obszarze."""
        return bool(w_prostokacie(s.stan()[:2], STOL)) and abs(s.d.qpos[s.bq + 2] - s.k.half[2]) < 0.004

    def losowy_stan(s, margin=0.02):
        return np.array([s.rng.uniform(STOL[0] + margin, STOL[1] - margin), s.rng.uniform(STOL[2] + margin, STOL[3] - margin), s.rng.uniform(-np.pi, np.pi)])

    def reset(s, stan=None):
        """Ramię w pozycji home, klocek w zadanym albo losowym stanie na stole."""
        x, y, th = s.losowy_stan() if stan is None else stan
        mujoco.mj_resetData(s.m, s.d)
        s.d.qpos[:6] = s.d.ctrl[:6] = HOME
        s.d.qpos[5] = s.d.ctrl[5] = s.zamkniete
        s.d.qpos[s.bq: s.bq + 7] = [x, y, s.k.half[2], np.cos(th / 2), 0, 0, np.sin(th / 2)]
        mujoco.mj_forward(s.m, s.d)

    # ---------- pchnięcie ----------
    def _jedz(s, q_from, q_to, T):
        n = max(1, int(round(T / s.m.opt.timestep)))
        for i in range(n):
            a = (i + 1) / n
            s.d.ctrl[:5] = q_from[:5] + a * a * (3 - 2 * a) * (q_to[:5] - q_from[:5])
            mujoco.mj_step(s.m, s.d)
        return q_to

    def pchnij(s, phi, sk, d, przed=None):
        """Wykonuje pchnięcie względem zaobserwowanego klocka (`przed`: gotowa obserwacja, jeśli już jest). Zwraca słownik:
        wykonane (kinematyka się udała), przed / po (stan z szumem), poza (klocek opuścił stół — trzeba reset),
        w_lacie (pchnięcie zaczęło się w łacie szumu)."""
        t0, prawda = s.d.time, s.stan()
        przed = s.obs() if przed is None else przed
        a, b = punkty_pchniecia(przed, phi, sk, d)
        pts = [np.r_[a, Z_UP], np.r_[a, Z_PUSH]] + [np.r_[a + (b - a) * k / 8, Z_PUSH] for k in range(1, 9)] + [np.r_[b, Z_UP]]
        qs, q = [], HOME
        for p in pts:
            q, ok = s.ik(p, q)
            if not ok:
                return dict(wykonane=False, przed=przed, po=przed, poza=False, w_lacie=False)
            qs.append(q.copy())
        w_lacie = s.lata and bool(w_prostokacie(prawda[:2], LATA))
        s.m.geom_friction[s.gk, 0] = np.exp(s.rng.uniform(*np.log(LATA_MU))) if w_lacie else s.k.fric
        cur = HOME
        for qn, T in zip(qs, [0.6, 0.3] + [np.linalg.norm(b - a) / SPEED / 8] * 8 + [0.3]):
            cur = s._jedz(cur, qn, T)
        s._jedz(cur, HOME, 0.6)
        for _ in range(30):  # czekaj, aż klocek stanie (najwyżej 3 s)
            if np.abs(s.d.qvel[s.bv: s.bv + 6]).max() < 1e-3:
                break
            mujoco.mj_step(s.m, s.d, 50)
        s.czas_sym += s.d.time - t0
        return dict(wykonane=True, przed=przed, po=s.obs(), poza=not s.lezy(), w_lacie=w_lacie)
