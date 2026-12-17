"""E25: nowe przedmioty i mechanizmy dla zamrożonego robota z E23 (tylko symulacja). Kod robota (oczy, model, planista, pchnięcie) bez zmian; zmienia się wyłącznie świat.
Każdy przedmiot to ciało „klocek” o innej bryle. Pokrętło: klocek na pionowej osi. Szuflada: klocek z uchwytem w nieruchomej szafce."""
import contextlib
import dataclasses

import mujoco
import numpy as np

import E23 as V
from src.sim import pchanie as PP

G, P, A, PR = V.G, V.P, V.A, V.PR
TOCZENIE = 4e-4  # opór toczenia [m]; kula o promieniu 2 cm puszczona z 8 cm/s staje po ok. 2 cm (założenie, nie pomiar)


def _graniastoslup(profil, n=24):
    """Bryła obrotowa z profilu [(promień, wysokość)]; MuJoCo bierze jej otoczkę wypukłą."""
    return " ".join(f"{r * np.cos(t):.5f} {r * np.sin(t):.5f} {z:.5f}" for r, z in profil for t in np.arange(n) * 2 * np.pi / n)


UCHWYT = 'contype="0" conaffinity="5" friction="0.3 0.005 0.0001"'
BRYLY = {  # nazwa: (półwymiary widoczne z góry i wysokość, zasób, geom)
    "walec": ((0.02, 0.02, 0.015), "", 'type="cylinder" size="0.02 0.015"'),
    "walec lezacy": ((0.03, 0.015, 0.015), "", 'type="cylinder" size="0.015 0.03" quat="0.70710678 0 0.70710678 0"'),
    "pilka": ((0.02, 0.02, 0.02), "", 'type="sphere" size="0.02"'),
    "butelka": ((0.018, 0.018, 0.06), f'<mesh name="butelka" vertex="{_graniastoslup([(0.018, -0.06), (0.018, 0.02), (0.008, 0.045), (0.008, 0.06)])}"/>', 'type="mesh" mesh="butelka"'),
    "wysoki": ((0.0125, 0.025, 0.05), "", 'type="box" size="0.0125 0.025 0.05"'),
    "pokretlo": ((0.03, 0.015, 0.015), "", 'type="box" size="0.03 0.015 0.015"'),
    # początek układu = środek poprzecznej rączki; szczelina 2,4 cm między rączką a frontem, za frontem skrzynka w szafce
    "szuflada": ((0.004, 0.025, 0.015), "", f'type="box" size="0.004 0.025 0.015" mass="0.02" {UCHWYT}/><geom name="s1" type="box" size="0.012 0.003 0.006" pos="0.016 0.022 0" mass="0.005" {UCHWYT}/>'
                 f'<geom name="s2" type="box" size="0.012 0.003 0.006" pos="0.016 -0.022 0" mass="0.005" {UCHWYT}/><geom name="s3" type="box" size="0.004 0.04 0.015" pos="0.032 0 0" mass="0.03" {UCHWYT}/><geom name="s4" type="box" size="0.035 0.03 0.01" pos="0.071 0 -0.004"'),
}
KOSTKA = 'type="box" size="0.015 0.015 0.015"'
BRYLY["dwa klocki"] = ((0.015, 0.015, 0.015), "", f'{KOSTKA} mass="0.05" contype="0" conaffinity="5" friction="0.4 0.005 0.0001"/></body><body name="klocek2" pos="0 -0.2 0.015"><freejoint name="klocek2"/><geom name="klocek2" {KOSTKA}')
SZAFKA = (0.0, -0.19)  # położenie rączki zamkniętej szuflady; szuflada wysuwa się w stronę −x
STALE = ('<geom name="scianka1" type="box" size="0.04 0.004 0.017" pos="{x:.4f} {y1:.4f} 0.017" contype="1" conaffinity="4" friction="0.1 0.005 0.0001"/>'
         '<geom name="scianka2" type="box" size="0.04 0.004 0.017" pos="{x:.4f} {y2:.4f} 0.017" contype="1" conaffinity="4" friction="0.1 0.005 0.0001"/>'
         '<geom name="tyl" type="box" size="0.004 0.04 0.02" pos="{t:.4f} {y:.4f} 0.02" contype="1" conaffinity="4"/>'
         '<geom name="dach" type="box" size="0.036 0.039 0.002" pos="{d:.4f} {y:.4f} 0.036" contype="1" conaffinity="4"/>')


class _Xml:
    """Plik ramienia z dopiskami świata; zastępuje pchanie.XML tylko na czas budowy świata."""
    parent = PP.XML.parent

    def __init__(s, t):
        s.t = t

    def read_text(s):
        return s.t


@contextlib.contextmanager
def _bryly(co):
    st_b, st_x = PP.bryla, PP.XML
    PP.bryla = lambda k, nazwa="klocek": BRYLY[k.ksztalt][1:] if k.ksztalt in BRYLY else st_b(k, nazwa)
    t = st_x.read_text()
    if co == "pokretlo":
        t = t.replace("<actuator>", '<equality><connect name="o1" body1="klocek" body2="world" anchor="0 0 -0.015" solref="0.004 1"/><connect name="o2" body1="klocek" body2="world" anchor="0 0 0.03" solref="0.004 1"/></equality>\n  <actuator>', 1)
    if co == "szuflada":
        x, y = SZAFKA
        t = t.replace('<body name="Base"', STALE.format(x=x + 0.08, y=y, y1=y + 0.035, y2=y - 0.035, t=x + 0.112, d=x + 0.076) + '<body name="Base"', 1)
    PP.XML = _Xml(t)
    try:
        yield
    finally:
        PP.bryla, PP.XML = st_b, st_x


class Swiat(V.Wizyjny):
    co = "box"

    def reset(s, stan=None):
        if s.co == "szuflada":  # mechanizm ma jedno miejsce
            stan = np.array([*SZAFKA, 0.0])
        super().reset(stan)
        if s.co == "pokretlo":
            s.m.eq_data[:, 3:5] = s.d.qpos[s.bq : s.bq + 2]
            mujoco.mj_forward(s.m, s.d)

    def przechyl(s):
        """Przechył osi pionowej przedmiotu od ustawienia początkowego [°]."""
        q = s.d.qpos[s.bq + 3 : s.bq + 7]
        return float(np.degrees(np.arccos(np.clip(1 - 2 * (q[1] ** 2 + q[2] ** 2), -1, 1))))


def swiat(co, naped, seed):
    """Świat płaski, średnie tarcie i masa, napęd ramienia `naped` w [−1, 1] jak w E23. → (świat, opis przedmiotu)"""
    u = np.zeros(6); u[G.DR] = naped; tx, ty, mu, lm, dl, dr = A.fizyka(u)
    k = A.klocek(mu, lm, dl)
    if co in BRYLY:
        k = dataclasses.replace(k, ksztalt=co, half=BRYLY[co][0])
    with _bryly(co):
        w = Swiat.__new__(Swiat); w.co = "box"; w.__init__(k, seed=seed, lata=False)
        if co == "pokretlo":  # punkty osi w świecie: ten sam x, y, dwie wysokości
            w.m.eq_data[:, 3:6] = [[0, -0.2, 0], [0, -0.2, 0.045]]
    w.co = co
    for g in range(w.m.ngeom):  # konstruktor wyłącza zderzenia wszystkiego poza „klocek” i „stol”
        n = mujoco.mj_id2name(w.m, mujoco.mjtObj.mjOBJ_GEOM, g) or ""
        if n in ("s1", "s2", "s3", "s4"):
            w.m.geom_contype[g], w.m.geom_conaffinity[g] = 0, 5
        elif n == "klocek2":
            w.m.geom_contype[g], w.m.geom_conaffinity[g] = 1, 5
            w.m.body_contype[w.m.geom_bodyid[g]] = 1  # MuJoCo filtruje pary najpierw na poziomie ciał; bez tego klocki przenikały się (błąd wykryty po pierwszym biegu)
        elif n in ("scianka1", "scianka2", "tyl", "dach"):
            w.m.geom_contype[g], w.m.geom_conaffinity[g] = 1, 4  # szafka zatrzymuje szufladę i szczęki
    if co in ("pilka", "walec lezacy"):
        w.m.geom_condim[w.gk] = 6; w.m.geom_friction[w.gk, 2] = TOCZENIE
    w.reset()
    return A.ustaw(w, tx, ty, dr), k


def kamera(co, k, seed, droga):
    with _bryly(co):
        return V.kamera(k, "gora", {}, seed, droga)
