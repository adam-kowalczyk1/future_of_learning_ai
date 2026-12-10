"""Pracownia, etap 2: stół w MuJoCo z ramieniem SO-ARM100 (tylko symulacja). Wspólny dla obu gier: Pracowni i Lampy przyczyn.

Na stole: plansza 3×3 (wiersz 1 = przykład, tylko do oglądania), podkładka pytań z trzema gniazdami (w Lampie przyczyn: płyta czujnika), waga,
dwa przyciski, lampa (kulka, której zmienia się kolor) i zapas 24 klocków, po jednym każdego typu. Ramię zna tylko gotowe ruchy:
pick, place, probe (= place na podkładce), weigh, press. Tryby:
  idealny — klocek jest przyczepiany do szczęki wiązaniem weld, po odłożeniu trafia dokładnie w gniazdo; klocki nie zderzają się (100% wykonania);
  realny  — chwyt tarciem i kontaktem, bez wiązań; klocek może się wyśliznąć, przewrócić albo stanąć obok gniazda.
`wykonaj_*` zwraca to, co NAPRAWDĘ leży na stole (osiągnięte), obok tego, co planista kazał (zamierzone).
ponytail: położenia klocków bierzemy z symulatora (idealna kamera); po każdym ruchu klocki wracają do zapasu bez ramienia (liczone jako reset).
"""
from pathlib import Path

import mujoco
import numpy as np

from src.sim.pchanie import HOME, XML
from src.sim.pracownia import N, TYPY

RGBA = ((0.85, 0.15, 0.12, 1), (0.15, 0.65, 0.2, 1), (0.15, 0.3, 0.85, 1), (0.95, 0.8, 0.1, 1))  # czerwony, zielony, niebieski, żółty
BOK = (0.008, 0.011)  # połowa boku / promień: mały, duży [m]
PLYTKA = 0.005  # połowa wysokości płytki
PLANSZA = np.array([[(x, y) for x in (-0.042, 0.0, 0.042)] for y in (-0.29, -0.248, -0.206)])  # [wiersz, kolumna] → (x, y); wiersz 1 najdalej (ramię go nie dotyka)
PODKLADKA = np.array([(-0.042, -0.160), (0.0, -0.160), (0.042, -0.160)])
WAGA = np.array([-0.142, -0.192])
PRZYCISKI = {"gotowe": np.array([0.1, -0.228]), "pytanie": np.array([-0.1, -0.228])}  # w Lampie przyczyn: TAK i NIE
ZAPAS = np.array([(sx * x, y) for sx in (-1, 1) for y, xs in ((-0.084, 4), (-0.12, 4), (-0.156, 3), (-0.192, 1)) for x in (0.106, 0.14, 0.174, 0.205)[:xs]])
Z_GORA, TOL = 0.075, 0.012  # wysokość przenoszenia; klocek „leży w gnieździe”, gdy jego środek jest bliżej niż TOL [m]
WNEKA, TIP_Y = 0.0079, -0.1014  # wewnętrzna ściana stałej szczęki i środek jej końcówki w układzie szczęki [m]
LUZ, SZEROKO, ZAMKNIJ = 0.005, 0.2, -0.17  # odstęp stałej szczęki od klocka przy zejściu [m]; kąt ruchomej szczęki: otwarta, zaciśnięta [rad]
RUCHY = ("pick", "place", "probe", "weigh", "press")


def wymiary(typ):
    """(rodzaj geomu, rozmiar geomu, połowa wysokości) klocka danego typu."""
    _, ksztalt, rozmiar = TYPY[typ]
    b = BOK[rozmiar]
    return ("box", (b, b, b), b) if ksztalt == 0 else ("cylinder", (b, b, 0), b) if ksztalt == 1 else ("box", (b, b, PLYTKA), PLYTKA)


def _xml(idealny):
    txt = XML.read_text().replace('meshdir="assets/"', f'meshdir="{XML.parent / "assets"}/"')
    g = ['<geom name="stol" type="plane" size="0 0 0.05" rgba="0.88 0.86 0.82 1" contype="1" conaffinity="0" friction="0.6 0.005 0.0001"/>',
         '<light pos="0 -0.2 0.9" dir="0 0 -1" diffuse="0.7 0.7 0.7"/>']
    pole = lambda nazwa, x, y, kolor, r=0.015: g.append(f'<geom name="{nazwa}" type="box" pos="{x} {y} 0.0003" size="{r} {r} 0.0003" rgba="{kolor}" contype="0" conaffinity="0"/>')
    for w in range(3):
        for k in range(3):
            pole(f"pole_{w}{k}", *PLANSZA[w, k], "0.72 0.72 0.75 1" if w else "0.6 0.65 0.8 1")
    for k in range(3):
        pole(f"podkladka_{k}", *PODKLADKA[k], "0.8 0.7 0.55 1")
        g.append(f'<geom name="przyklad_{k}" type="box" pos="{PLANSZA[0, k][0]} {PLANSZA[0, k][1]} -0.05" size="0.008 0.008 0.008" rgba="0 0 0 0" contype="0" conaffinity="0"/>')
    pole("waga", *WAGA, "0.4 0.4 0.4 1")
    for n, p in PRZYCISKI.items():
        g.append(f'<geom name="przycisk_{n}" type="cylinder" pos="{p[0]} {p[1]} 0.006" size="0.014 0.006" rgba="{"0.1 0.5 0.1 1" if n == "gotowe" else "0.5 0.3 0.1 1"}" contype="0" conaffinity="0"/>')
    g.append('<geom name="lampa" type="sphere" pos="0 -0.31 0.05" size="0.02" rgba="0.3 0.3 0.3 1" contype="0" conaffinity="0"/>')
    for t in range(N):
        rodzaj, r, h = wymiary(t)
        x, y = ZAPAS[t]
        g.append(f'<body name="k{t}" pos="{x} {y} {h}" gravcomp="{int(idealny)}"><freejoint name="k{t}"/><geom name="k{t}" type="{rodzaj}" size="{" ".join(map(str, r))}" mass="0.012" rgba="{" ".join(map(str, RGBA[TYPY[t][0]]))}" '
                 'contype="2" conaffinity="7" condim="4" friction="1.2 0.01 0.0001" solimp="0.95 0.99 0.001" solref="0.004 1"/></body>')
    txt = txt.replace("</worldbody>", "\n".join(g) + "\n</worldbody>")
    weld = "".join(f'<weld name="w{t}" body1="Fixed_Jaw" body2="k{t}" active="false" solref="0.004 1"/>' for t in range(N))
    return txt.replace("<contact>", f"<equality>{weld}</equality>\n<contact>").replace('<option cone="elliptic" impratio="10"/>', '<option cone="elliptic" impratio="10" timestep="0.002"/><visual><global offwidth="1280" offheight="960"/></visual>')


class Stol:
    def __init__(s, tryb="idealny", seed=0):
        assert tryb in ("idealny", "realny")
        s.luz = LUZ if tryb == "realny" else 0.0005
        s.tryb, s.rng = tryb, np.random.default_rng(seed)
        s.m = m = mujoco.MjModel.from_xml_string(_xml(tryb == "idealny"))
        id_ = lambda typ, n: mujoco.mj_name2id(m, typ, n)
        s.gid = lambda n: id_(mujoco.mjtObj.mjOBJ_GEOM, n)
        s.jaw = id_(mujoco.mjtObj.mjOBJ_BODY, "Fixed_Jaw")
        s.bid = [id_(mujoco.mjtObj.mjOBJ_BODY, f"k{t}") for t in range(N)]
        s.qa = [m.jnt_qposadr[id_(mujoco.mjtObj.mjOBJ_JOINT, f"k{t}")] for t in range(N)]
        s.va = [m.jnt_dofadr[id_(mujoco.mjtObj.mjOBJ_JOINT, f"k{t}")] for t in range(N)]
        s.wys = np.array([wymiary(t)[2] for t in range(N)])
        s.pol = np.array([BOK[TYPY[t][2]] for t in range(N)])
        klocki = {s.gid(f"k{t}") for t in range(N)} | {s.gid("stol")}
        for g in range(m.ngeom):  # z klockami stykają się tylko stół i szczęki
            if g in klocki or (m.geom_contype[g] == 0 and m.geom_conaffinity[g] == 0):
                continue
            body = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g])
            m.geom_contype[g], m.geom_conaffinity[g] = (4 if body in ("Fixed_Jaw", "Moving_Jaw") else 0), 0
        if tryb == "idealny":  # klocki bez zderzeń i bez ciężaru: wiszą tam, gdzie je postawiono
            for t in range(N):
                g = s.gid(f"k{t}")
                m.geom_contype[g] = m.geom_conaffinity[g] = 0
        s.d, s._dik = mujoco.MjData(m), mujoco.MjData(m)
        s.taca = set(range(N))  # klocki w grze
        s.klatka = None  # wywoływane po każdym kroku symulacji (np. do nagrania)
        s._qc = {}  # pamięć kinematyki odwrotnej: (x, y, szerokość, z) → kąty nad i przy klocku
        s.licz = dict.fromkeys(RUCHY + ("reset", "nieudane_pick", "nieudane_place"), 0)
        s.reset()

    # ---------- stan stołu ----------
    def reset(s):
        """Klocki do zapasu, ramię do pozycji „home”, lampa zgaszona."""
        mujoco.mj_resetData(s.m, s.d)
        s.d.qpos[:6] = s.d.ctrl[:6] = HOME
        s.q = HOME.copy()
        s.do_zapasu()
        s.licz["reset"] -= 1
        s.lampa(None)
        mujoco.mj_forward(s.m, s.d)

    def _postaw(s, t, xy, kat=0.0):
        s.d.qpos[s.qa[t]: s.qa[t] + 7] = [xy[0], xy[1], s.wys[t], np.cos(kat / 2), 0, 0, np.sin(kat / 2)]
        s.d.qvel[s.va[t]: s.va[t] + 6] = 0

    def do_zapasu(s):
        """Wszystkie klocki wracają na swoje miejsca (bez ramienia)."""
        s.licz["reset"] += 1
        s.d.eq_active[:] = 0
        for t in range(N):
            if t not in s.taca:  # Lampa przyczyn: klocki spoza tacy czekają poza stołem
                s._postaw(t, (2.0 + 0.1 * t, 2.0))
            elif s.tryb == "realny":  # nikt nie odkłada klocków co do milimetra
                s._postaw(t, ZAPAS[t] + s.rng.uniform(-0.002, 0.002, 2), s.rng.uniform(-0.09, 0.09))
            else:
                s._postaw(t, ZAPAS[t])
        mujoco.mj_forward(s.m, s.d)

    def poz(s, t):
        return s.d.qpos[s.qa[t]: s.qa[t] + 3]

    def lampa(s, stan):
        s.m.geom_rgba[s.gid("lampa")] = (0.3, 0.3, 0.3, 1) if stan is None else (0.1, 0.95, 0.2, 1) if stan else (0.95, 0.1, 0.1, 1)

    def pokaz_przyklad(s, e):
        for k in range(3):
            g = s.gid(f"przyklad_{k}")
            if e is None:
                s.m.geom_rgba[g, 3] = 0
                continue
            rodzaj, r, h = wymiary(int(e[k]))
            s.m.geom_type[g] = mujoco.mjtGeom.mjGEOM_BOX if rodzaj == "box" else mujoco.mjtGeom.mjGEOM_CYLINDER
            s.m.geom_size[g], s.m.geom_rgba[g], s.m.geom_pos[g, 2] = r, RGBA[TYPY[int(e[k])][0]], h

    def odczyt(s, gniazda):
        """Typ klocka stojącego w każdym gnieździe (−1 = pusto): środek bliżej niż TOL, na właściwej wysokości."""
        out = []
        for xy in np.reshape(gniazda, (-1, 2)):
            o = [np.linalg.norm(s.poz(t)[:2] - xy) if abs(s.poz(t)[2] - s.wys[t]) < 0.004 else 1.0 for t in range(N)]
            t = int(np.argmin(o))
            out.append(t if o[t] < TOL else -1)
        return np.array(out)

    # ---------- ramię ----------
    def _ik(s, xyz, pol, kat, q0):
        """Kąty 5 stawów: środek chwytu (dla klocka o połowie szerokości pol) w xyz, szczęki pionowo w dół, oś rozwarcia pod kątem `kat` do osi x; None = nie da się."""
        m, dd, q = s.m, s._dik, np.array(q0, float)
        G, os_ = np.array([WNEKA - pol - s.luz, TIP_Y, 0.0]), np.array([np.cos(kat), np.sin(kat), 0.0])
        jp, jr = np.zeros((3, m.nv)), np.zeros((3, m.nv))
        for _ in range(150):
            dd.qpos[:6] = q
            mujoco.mj_kinematics(m, dd); mujoco.mj_comPos(m, dd)
            R = dd.xmat[s.jaw].reshape(3, 3)
            p = dd.xpos[s.jaw] + R @ G
            e, ea = np.asarray(xyz) - p, np.cross(-R[:, 1], [0, 0, -1.0]) + np.cross(R[:, 0], os_)
            if np.abs(e).max() < 3e-4 and np.abs(ea).max() < 1e-2 and R[:, 0] @ os_ > 0.9:
                return q
            mujoco.mj_jac(m, dd, jp, jr, p, s.jaw)
            J, err = np.vstack([jp[:, :5], 0.1 * jr[:, :5]]), np.r_[e, 0.1 * ea]
            q[:5] = np.clip(q[:5] + np.clip(J.T @ np.linalg.solve(J @ J.T + 1e-6 * np.eye(6), err), -0.2, 0.2), m.jnt_range[:5, 0], m.jnt_range[:5, 1])
        return None

    def pozy(s, xy, pol, z):
        """(kąty nad miejscem, kąty na wysokości z) przy tym samym obrocie szczęk; klocki są symetryczne co 90°, więc obrót wybieramy dowolny z czterech."""
        klucz = tuple(np.round([*xy, pol, z], 4))
        if klucz not in s._qc:
            a = float(np.clip(-np.arctan2(xy[0], -(xy[1] + 0.0452)), -1.9, 1.9))
            for kat in (0.0, np.pi / 2, np.pi, -np.pi / 2):
                for q0 in (np.r_[a, HOME[1:]], np.r_[-a, HOME[1:]], HOME):
                    g = s._ik((*xy, Z_GORA), pol, kat, q0)
                    d = None if g is None else s._ik((*xy, z), pol, kat, g)
                    if d is not None:
                        s._qc[klucz] = g[:5].copy(), d[:5].copy()
                        return s._qc[klucz]
            raise ValueError(f"poza zasięgiem: {xy}")
        return s._qc[klucz]

    def _krok(s, n):
        for _ in range(n):
            mujoco.mj_step(s.m, s.d)
            if s.klatka is not None:
                s.klatka()

    def _jedz(s, q5, T, szczeka=None):
        """Płynny ruch stawów do q5 (i szczęki do kąta `szczeka`), potem poprawka o zmierzony uchyb serw (ramię ugina się pod ciężarem)."""
        cel = np.r_[q5, s.q[5] if szczeka is None else szczeka]
        a0, n = s.d.ctrl[:6].copy(), max(1, int(T / s.m.opt.timestep))
        for i in range(n):
            a = (i + 1) / n
            s.d.ctrl[:6] = a0 + a * a * (3 - 2 * a) * (cel - a0)
            s._krok(1)
        if s.tryb == "realny":
            for _ in range(2):
                s._krok(40)
                s.d.ctrl[:5] += np.clip(cel[:5] - s.d.qpos[:5], -0.03, 0.03)
            s._krok(40)
        else:
            s._krok(90)  # serwa dojeżdżają z opóźnieniem
        s.q = cel

    def _z_chwytu(s, t):  # wysokość środka chwytu: połowa klocka, ale końcówka nie niżej niż 2 mm nad stołem
        return max(s.wys[t], 0.0075)

    def pick(s, t):
        """Podnosi klocek t z miejsca, w którym leży. Zwraca, czy się udało."""
        s.licz["pick"] += 1
        xy, pol, idealny = s.poz(t)[:2].copy(), s.pol[t], s.tryb == "idealny"
        try:
            nad, dol = s.pozy(xy, pol, s._z_chwytu(t))
        except ValueError:
            s.licz["nieudane_pick"] += 1
            return False
        s._jedz(nad, 0.35 if idealny else 0.7, SZEROKO)
        s._jedz(dol, 0.2 if idealny else 0.5)
        if idealny:
            e = mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_EQUALITY, f"w{t}")
            R, p = s.d.xmat[s.jaw].reshape(3, 3), s.d.xpos[s.jaw]
            kw, kj = np.zeros(4), np.zeros(4)
            mujoco.mju_mat2Quat(kj, s.d.xmat[s.jaw])
            mujoco.mju_negQuat(kj, kj)
            mujoco.mju_mulQuat(kw, kj, s.d.xquat[s.bid[t]])
            s.m.eq_data[e, :3], s.m.eq_data[e, 3:6], s.m.eq_data[e, 6:10] = 0, R.T @ (s.d.xpos[s.bid[t]] - p), kw
            s.d.eq_active[e] = 1
        # tryb idealny: bez zderzeń szczęka weszłaby w klocek, więc zatrzymuje się na jego ściance
        s._jedz(dol, 0.2 if idealny else 0.4, float(np.arcsin((2 * pol + s.luz - 2 * WNEKA) / 0.077)) if idealny else ZAMKNIJ)
        s._jedz(nad, 0.35 if idealny else 0.5)
        ok = s.poz(t)[2] > s.wys[t] + 0.03
        s.licz["nieudane_pick"] += not ok
        return bool(ok)

    def place(s, t, xy, ruch="place"):
        """Stawia trzymany klocek t w gnieździe xy. Zwraca, czy naprawdę tam stoi."""
        s.licz[ruch] += 1
        pol, idealny = s.pol[t], s.tryb == "idealny"
        nad, dol = s.pozy(xy, pol, s._z_chwytu(t) + (0 if idealny else 0.001))
        s._jedz(nad, 0.35 if idealny else 0.8)
        s._jedz(dol, 0.2 if idealny else 0.6)
        if idealny:
            s.d.eq_active[mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_EQUALITY, f"w{t}")] = 0
            s._postaw(t, xy)
        s._jedz(dol, 0.1 if idealny else 0.4, SZEROKO)
        s._jedz(nad, 0.2 if idealny else 0.5)
        ok = s.odczyt([xy])[0] == t
        s.licz["nieudane_place"] += not ok
        return bool(ok)

    def press(s, nazwa):
        s.licz["press"] += 1
        (nad, dol), T = s.pozy(PRZYCISKI[nazwa], 0.008, 0.02), 1.0 if s.tryb == "idealny" else 2.0
        s._jedz(nad, 0.35 * T)
        s._jedz(dol, 0.2 * T)
        s._jedz(nad, 0.2 * T)

    # ---------- ruchy złożone (jeden ruch gry) ----------
    def uloz(s, typy, gniazda, ruch="place"):
        """Przenosi klocki do gniazd jeden po drugim; zwraca, co naprawdę w nich leży."""
        for t, xy in zip(np.ravel(typy), np.reshape(gniazda, (-1, 2))):
            if s.pick(int(t)):
                s.place(int(t), xy, ruch)
        return s.odczyt(gniazda)

    def wykonaj_probe(s, e, co):
        """Pracownia, „Gotowe”: wiersze 2 i 3 planszy. Zwraca osiągnięte [2, 3] (−1 = puste pole)."""
        s.lampa(None)
        s.pokaz_przyklad(e)
        os_ = s.uloz(co, PLANSZA[1:])
        s.press("gotowe")
        return os_.reshape(2, 3)

    def wykonaj_pytanie(s, co):
        """Trójka (albo w Lampie przyczyn 1–3 klocki) na podkładce, po kolei. Zwraca osiągnięte."""
        s.lampa(None)
        os_ = s.uloz(co, PODKLADKA[: len(np.ravel(co))], "probe")
        s.press("pytanie")
        return os_

    def zwaz(s, t):
        """Klocek na wagę. Zwraca, czy naprawdę na niej stoi (wskazanie daje gra — ukryta masa nie jest częścią modelu fizycznego)."""
        s.licz["weigh"] += 1
        return bool(s.pick(t) and s.place(t, WAGA))
