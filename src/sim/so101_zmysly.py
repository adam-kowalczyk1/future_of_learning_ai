"""E28: izolowany interfejs sensoryczny ucznia na scenie SO-101 (LeRobot EnvHub so101-tabletop-mujoco). TYLKO symulacja.

Symulator działa w OSOBNYM procesie. Proces ucznia nie importuje mujoco i nie ma dostępu do pamięci świata.
Uczeń ma tylko `Zmysly.krok(komenda, okresy)` i `Zmysly.obserwuj()`, a każda odpowiedź to słownik:
    rgb       krotka obrazów (H, W, 3) uint8, po jednym na kamerę ucznia
    enkodery  (6,) float32, jednostki znormalizowane, szum i nieznane przesunięcie
    komenda   (6,) float32, ostatnia własna komenda w [-1, 1]
    czas      float, czas symulacji [s]
Nie ma tu nagrody, info, terminated, XYZ, głębi, segmentacji, nazw stawów ani modelu.
Kanały sterowania są ujednolicone: każdy przyjmuje [-1, 1] liniowo na cały zakres swojego napędu, a kolejność
i znak są losowe dla każdego robota. Szum i przesunięcie enkodera są w tych samych jednostkach dla każdego
kanału, więc ani zakres, ani szum nie zdradzają chwytaka.
Eksperymentator (`Swiat`) ma osobne łącze: zmienia kamerę, światło, przedmiot i pozę, a do OCENY dostaje prawdę
(kąty, XYZ, maskę segmentacji). Łącze ucznia odrzuca każdą inną wiadomość niż krok/obserwuj.
Scena i ramię: pliki z data/so101_tabletop (commit e68145d8 repozytorium lerobot/so101-tabletop-mujoco);
ich env.py nie jest uruchamiane.
"""
import multiprocessing as mp
from multiprocessing.connection import wait
from pathlib import Path

import numpy as np

KATALOG = Path(__file__).resolve().parents[2] / "data/so101_tabletop"
STAWY = ("shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper")
DOM = (0.0, -60.0, 60.0, 35.0, 0.0, 30.0)  # poza startowa z env.py [stopnie; chwytak 0–100]
UCZEN_KLUCZE = ("rgb", "enkodery", "komenda", "czas")
# W XML wszystkie klocki stoją w tym samym punkcie (rozsuwa je losowanie w env.py) — tu stałe, rozłączne miejsca [m]
KLOCKI = {"red_cube": (0.34, -0.12), "green_cube": (0.14, -0.16), "blue_cube": (0.36, 0.03), "yellow_cube": (0.10, 0.18)}


def _model(katalog):
    import warnings
    import mujoco
    warnings.filterwarnings("ignore", message="Attaching a spec with an empty prefix")
    spec = mujoco.MjSpec.from_file(str(katalog / "so101_tabletop.xml"))
    ramie = mujoco.MjSpec.from_file(str(katalog / "robotstudio_so101/so101.xml"))
    for mat in ramie.materials:  # kolor jak w env.py
        if not mat.name.startswith("sts3215"):
            mat.rgba = [0.30, 0.62, 0.68, 1.0]
    for nazwa in dir(ramie.option):  # scena nie ma <option>: zostają opcje ramienia, jak w env.py
        if not nazwa.startswith("_"):
            setattr(spec.option, nazwa, getattr(ramie.option, nazwa))
    spec.attach(ramie, site="so101_mount", prefix="")
    return spec.compile()


def _swiat(lacze_ucznia, lacze_eksp, cfg):
    import mujoco
    m = _model(Path(cfg["katalog"]))
    sub = max(1, round(1 / (cfg["fps"] * m.opt.timestep)))
    m.opt.timestep = 1 / (cfg["fps"] * sub)
    d = mujoco.MjData(m)
    H, W = cfg["rozmiar"]
    r = mujoco.Renderer(m, H, W)
    akt = np.array([m.actuator(n).id for n in STAWY])
    qadr = np.array([m.joint(n).qposadr[0] for n in STAWY])
    lo, hi = m.actuator_ctrlrange[akt].T
    sr, pol = (lo + hi) / 2, (hi - lo) / 2
    los = np.random.default_rng(cfg["robot"])
    perm, znak = los.permutation(6), los.choice([-1.0, 1.0], 6)
    przes = los.uniform(-cfg["przes"], cfg["przes"], 6)
    szum = np.random.default_rng(cfg["szum_ziarno"])
    kam = [m.camera(n).id for n in cfg["kamery"]]
    ramie = {b for b in range(m.nbody) if m.body_rootid[b] == m.body("base").id}
    przedmiot = None  # (qpos_adr, środek xy, promień, okres)

    dom = np.deg2rad(np.array(DOM))
    dom[5] = lo[5] + DOM[5] / 100 * (hi[5] - lo[5])
    d.qpos[qadr] = d.ctrl[akt] = dom
    for n, xy in KLOCKI.items():
        a = m.jnt_qposadr[m.body_jntadr[m.body(n).id]]
        d.qpos[a:a + 3] = (*xy, 0.015)
    komenda = np.zeros(6)
    komenda[:] = znak * (dom[perm] - sr[perm]) / pol[perm]  # komenda, która trzyma pozę startową
    mujoco.mj_forward(m, d)

    def obs():
        q = d.qpos[qadr]
        enk = znak * (q[perm] - sr[perm]) / pol[perm] + przes + szum.normal(0, cfg["szum"], 6)
        obrazy = []
        for k in kam:
            r.update_scene(d, camera=k)
            obrazy.append(r.render().copy())
        return {"rgb": tuple(obrazy), "enkodery": enk.astype(np.float32),
                "komenda": komenda.astype(np.float32), "czas": float(d.time)}

    def krok(n):
        for _ in range(n):
            if przedmiot is not None:
                a, v, c, rr, T = przedmiot
                f = 2 * np.pi * d.time / T
                d.qpos[a:a + 3] = (c[0] + rr * np.cos(f), c[1] + rr * np.sin(f), 0.015)
                d.qvel[v:v + 6] = 0
            mujoco.mj_step(m, d, nstep=sub)

    while True:
        for c in wait([lacze_ucznia, lacze_eksp]):
            try:
                msg = c.recv()
            except EOFError:
                return
            if c is lacze_ucznia:
                if msg[0] == "krok" and len(msg) == 3:
                    a = np.clip(np.asarray(msg[1], float).reshape(6), -1, 1)
                    komenda[:] = a
                    ctrl = d.ctrl.copy()
                    ctrl[akt[perm]] = sr[perm] + znak * a * pol[perm]
                    d.ctrl[:] = ctrl
                    krok(max(1, int(msg[2])))
                    c.send(obs())
                elif msg == ("obserwuj",):
                    c.send(obs())
                else:
                    c.send({"blad": "uczeń może tylko krok/obserwuj"})
                continue
            co, arg = msg
            if co == "koniec":
                r.close()
                return
            if co == "kamera":  # {"nazwa", "pos", "quat"} — przesunięcie/obrót w scenie, nie w kalibracji
                i = m.camera(arg["nazwa"]).id
                if "pos" in arg: m.cam_pos[i] = arg["pos"]
                if "quat" in arg: m.cam_quat[i] = arg["quat"]
            elif co == "swiatlo":  # {"i", "diffuse", "dir", "pos", "headlight"}
                if "headlight" in arg: m.vis.headlight.diffuse[:] = arg["headlight"]
                if "i" in arg:
                    for k in ("diffuse", "dir", "pos"):
                        if k in arg: getattr(m, "light_" + k)[arg["i"]] = arg[k]
            elif co == "cienie":  # True/False dla wszystkich lamp
                m.light_castshadow[:] = bool(arg)
            elif co == "przedmiot":  # niezależnie poruszający się czerwony klocek: {"srodek", "promien", "okres"} albo None
                j = m.body_jntadr[m.body("red_cube").id]
                przedmiot = None if arg is None else (m.jnt_qposadr[j], m.jnt_dofadr[j], arg["srodek"], arg["promien"], arg["okres"])
            elif co == "poza":  # teleport ramienia [rad, kolejność STAWY]; komenda trzyma pozę
                d.qpos[qadr] = d.ctrl[akt] = arg
                d.qvel[:] = 0
                komenda[:] = znak * (np.asarray(arg)[perm] - sr[perm]) / pol[perm]
                mujoco.mj_forward(m, d)
            mujoco.mj_forward(m, d)  # położenie kamer i lamp liczy się w forward
            if co == "prawda":  # TYLKO do oceny
                r.update_scene(d, camera=kam[arg or 0])
                r.enable_segmentation_rendering()
                seg = r.render()[..., 0].copy()
                r.disable_segmentation_rendering()
                geom_ramie = np.array([g for g in range(m.ngeom) if m.geom_bodyid[g] in ramie])
                c.send({"q": d.qpos[qadr].copy(), "xyz_chwytak": d.xpos[m.body("gripper").id].copy(),
                        "kostki": np.array([d.xpos[m.body(n).id] for n in ("red_cube", "green_cube", "blue_cube", "yellow_cube")]),
                        "maska_ramienia": np.isin(seg, geom_ramie), "segmentacja": seg,
                        "perm": perm, "znak": znak, "przes": przes, "lo": lo, "hi": hi,
                        "timestep": m.opt.timestep, "podkroki": sub})
            else:
                c.send("ok")


class Zmysly:
    """Uchwyt ucznia: tylko krok i obserwuj. Nie trzyma żadnego obiektu symulatora."""
    __slots__ = ("_l",)

    def __init__(s, lacze):
        s._l = lacze

    def krok(s, komenda, okresy=1):
        s._l.send(("krok", np.asarray(komenda, np.float32), int(okresy)))
        return s._l.recv()

    def obserwuj(s):
        s._l.send(("obserwuj",))
        return s._l.recv()


class Swiat:
    """Strona eksperymentatora. `zmysly` przekazać uczniowi; reszta zostaje u eksperymentatora."""

    def __init__(s, robot=0, szum_ziarno=None, kamery=("front",), rozmiar=(240, 320), fps=30,
                 szum=0.002, przes=0.05, katalog=KATALOG):
        cfg = dict(robot=robot, szum_ziarno=szum_ziarno if szum_ziarno is not None else 10_000 + robot,
                   kamery=list(kamery), rozmiar=rozmiar, fps=fps, szum=szum, przes=przes, katalog=str(katalog))
        ctx = mp.get_context("spawn")
        u1, u2 = ctx.Pipe()
        e1, e2 = ctx.Pipe()
        s._p = ctx.Process(target=_swiat, args=(u2, e2, cfg), daemon=True)
        s._p.start()
        s._e = e1
        s.zmysly = Zmysly(u1)

    def _wyslij(s, co, arg=None):
        s._e.send((co, arg))
        return s._e.recv()

    def kamera(s, **kw): return s._wyslij("kamera", kw)
    def swiatlo(s, **kw): return s._wyslij("swiatlo", kw)
    def przedmiot(s, **kw): return s._wyslij("przedmiot", kw or None)
    def cienie(s, wl): return s._wyslij("cienie", bool(wl))
    def poza(s, q): return s._wyslij("poza", np.asarray(q, float))
    def prawda(s, kamera=0): return s._wyslij("prawda", kamera)

    def zamknij(s):
        s._e.send(("koniec", None))
        s._p.join(5)
