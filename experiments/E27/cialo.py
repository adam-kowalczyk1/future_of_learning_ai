"""E27: ciało robota dla ucznia. SO-ARM100 z mujoco_menagerie (SO-101 ma prawie tę samą kinematykę; tu używamy SO-ARM100, jedynego modelu w repozytorium).
Uczeń wysyła 6 liczb w [-1, 1] i po 0,6 s dostaje: odczyt enkoderów (rad, szum) i obserwację skutku (S0: czubek szczęki stałej, szum 1 mm; S1: 5 znaczników ciała).
Ukryte przed uczniem: długości członów (losowo ±10% na ziarno), kolejność i znaki kanałów, przesunięcia enkoderów, zakresy, które kanały co ruszają, kinematyka.
Warstwa bezpieczeństwa (wiedza projektanta, poza uczniem): odrzuca polecenie, gdy czubek zszedłby poniżej 3 cm nad podłogą. Każde wywołanie wykonaj() to jedna interakcja z budżetu."""
from pathlib import Path

import mujoco
import numpy as np

XML = Path(__file__).resolve().parents[2] / "data/dl_menagerie/repo/trs_so_arm100/so_arm100.xml"
CZAS, KROK = 0.6, 0.002
CZUBEK = np.array([0.0115, -0.100, 0.0])  # punkt na szczęce stałej (układ Fixed_Jaw), okolice końca okładziny
ZNACZNIKI = [("Upper_Arm", (0, 0, 0)), ("Lower_Arm", (0, 0, 0)), ("Wrist_Pitch_Roll", (0, 0, 0)), ("Fixed_Jaw", tuple(CZUBEK)), ("Moving_Jaw", (-0.01, -0.07, 0.0))]
ZMIANY = ("brak", "dlugosc+", "dlugosc-", "wzmocnienie", "zakres", "masa", "opoznienie", "kamera", "enkoder")


class Cialo:
    def __init__(s, seed, zmiana="brak"):
        r = np.random.default_rng([seed, 27]); txt = XML.read_text().replace('meshdir="assets/"', f'meshdir="{XML.parent / "assets"}/"')
        s.m = m = mujoco.MjModel.from_xml_string(txt); m.geom_contype[:] = 0; m.geom_conaffinity[:] = 0; s.d = mujoco.MjData(m); s.seed, s.zmiana = seed, zmiana
        s.bid = {mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, i): i for i in range(m.nbody)}
        s.skala = r.uniform(0.9, 1.1, 3)  # bark→łokieć, łokieć→nadgarstek, nadgarstek→szczęka
        for b, k in zip(("Lower_Arm", "Wrist_Pitch_Roll", "Fixed_Jaw"), s.skala):
            m.body_pos[s.bid[b]] *= k
        s.perm = r.permutation(6); s.znak = r.choice([-1.0, 1.0], 6); s.off = r.uniform(-0.2, 0.2, 6); s.zperm = r.permutation(5)  # kanał i steruje stawem perm[i]
        lo, hi = m.actuator_ctrlrange[:, 0].copy(), m.actuator_ctrlrange[:, 1].copy(); s.mid, s.half = (lo + hi) / 2, 0.95 * (hi - lo) / 2; s.wzm = np.ones(6); s.opoz = 0; s.kam = np.zeros(3); s.enk = np.zeros(6)
        s.kanal_lokcia = int(np.flatnonzero(s.perm == 2)[0])  # kanał, którego dotyczą zmiany pojedynczego napędu
        s.zmien(zmiana); s.r = np.random.default_rng([seed, 28]); s.c = np.zeros(6); s.reset()

    def zmien(s, z):
        """Zmiana ciała bez informowania ucznia. Wywołanie z 'brak' przywraca stare ciało."""
        m, b = s.m, s.bid; base = Cialo.__new__(Cialo)
        if not hasattr(s, "_pos0"):
            s._pos0, s._mass0, s._rng0 = m.body_pos.copy(), m.body_mass.copy(), m.actuator_ctrlrange.copy(); s._ipos0, s._inert0 = m.body_ipos.copy(), m.body_inertia.copy()
        m.body_pos[:], m.body_mass[:], m.actuator_ctrlrange[:] = s._pos0, s._mass0, s._rng0; s.wzm[:] = 1; s.opoz = 0; s.kam[:] = 0; s.enk[:] = 0; j = s.kanal_lokcia
        if z == "dlugosc+":
            m.body_pos[b["Wrist_Pitch_Roll"]] *= 1.10  # przedramię +10%
        elif z == "dlugosc-":
            m.body_pos[b["Lower_Arm"]] *= 0.90  # ramię −10%
        elif z == "wzmocnienie":
            s.wzm[j] = 0.8
        elif z == "zakres":
            q = s.perm[j]; c = s.mid[q]; m.actuator_ctrlrange[q] = [c - 0.4 * s.half[q], c + 0.4 * s.half[q]]
        elif z == "masa":
            m.body_mass[b["Fixed_Jaw"]] += 0.3
        elif z == "opoznienie":
            s.opoz = int(0.4 / KROK)
        elif z == "kamera":
            s.kam[:] = [0.02, -0.015, 0.01]
        elif z == "enkoder":
            s.enk[j] = 0.15
        s.zmiana = z; mujoco.mj_setConst(m, s.d)

    def reset(s):
        mujoco.mj_resetData(s.m, s.d); s.c = np.zeros(6); s.d.qpos[:] = s.cel(s.c); s.d.ctrl[:] = s.d.qpos; mujoco.mj_forward(s.m, s.d); mujoco.mj_step(s.m, s.d, int(CZAS / KROK))

    def cel(s, c):
        q = np.zeros(6); q[s.perm] = s.mid[s.perm] + s.znak * s.half[s.perm] * s.wzm * np.clip(c, -1, 1); return q

    def _znaczniki(s, d):
        return np.array([d.xpos[s.bid[b]] + d.xmat[s.bid[b]].reshape(3, 3) @ np.array(p) for b, p in ZNACZNIKI])

    def bezpieczne(s, c):
        """Warstwa bezpieczeństwa: czubek przy docelowych kątach co najmniej 3 cm nad podłogą (prawdziwa kinematyka, niedostępna uczniowi)."""
        d = mujoco.MjData(s.m); d.qpos[:] = np.clip(s.cel(c), s.m.actuator_ctrlrange[:, 0], s.m.actuator_ctrlrange[:, 1]); mujoco.mj_kinematics(s.m, d); return s._znaczniki(d)[3, 2] > 0.03

    def wykonaj(s, c, zapis=False):
        """Jedna interakcja. → enkodery [6], S0 [3], S1 [5,3], odmowa (bool), [tor stawów i znaczników co 0,03 s]"""
        c = np.clip(np.asarray(c, float), -1, 1); odm = not s.bezpieczne(c); tor = []
        if not odm:
            stary, nowy, n = s.cel(s.c), s.cel(c), int(CZAS / KROK)
            for k in range(n):
                s.d.ctrl[:] = stary if k < s.opoz else nowy; mujoco.mj_step(s.m, s.d)
                if zapis and k % 15 == 14:
                    tor.append((s.d.qpos.copy(), s._znaczniki(s.d)))
            s.c = c
        e = s.znak * s.d.qpos[s.perm] + s.off + s.enk + s.r.normal(0, 0.003, 6); z = s._znaczniki(s.d) + s.kam + s.r.normal(0, 0.001, (5, 3))
        return (e, z[3], z[s.zperm], odm, tor) if zapis else (e, z[3], z[s.zperm], odm)

    def prawda(s, q):
        """Uprzywilejowane: znaczniki dla zadanych prawdziwych kątów (B0)."""
        d = mujoco.MjData(s.m); d.qpos[:] = q; mujoco.mj_kinematics(s.m, d); return s._znaczniki(d) + s.kam

    def katy(s, e):
        """Uprzywilejowane: prawdziwe kąty z odczytu enkoderów (bez szumu, znając permutację, znaki i przesunięcia)."""
        q = s.d.qpos.copy(); q[s.perm] = (e - s.off - s.enk) * s.znak; return q


if __name__ == "__main__":
    import time
    c = Cialo(0); t = time.time(); r = np.random.default_rng(0); odm = 0
    for _ in range(500):
        e, y, z, o = c.wykonaj(r.uniform(-1, 1, 6)); odm += o
    print(f"{(time.time() - t) / 500 * 1e3:.2f} ms na interakcję, odmów {odm}/500")
    for z in ZMIANY:
        c = Cialo(0, z); c.wykonaj(np.array([0.3, -0.3, 0.3, 0.2, 0.1, 0.0])); e, y, _, _ = c.wykonaj(np.array([0.5, -0.5, 0.5, 0.3, 0.2, 0.1])); print(z, np.round(e, 3), np.round(1e3 * y, 1))
    c = Cialo(0); q0 = c.d.qpos.copy(); e, y, _, _ = c.wykonaj(np.zeros(6)); print("B0 na prawdziwych kątach, mm:", 1e3 * np.linalg.norm(c.prawda(c.katy(e))[3] - y))
