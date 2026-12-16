"""Nagrywanie przebiegów MuJoCo: stany, polecenia, zdjęcia robota i zdarzenia. Obraz powstaje później (offline), więc trening nie zwalnia.

    n = Nagranie(opis={...})
    with n.sledz():                      # od tej chwili każdy mujoco.mj_step zarejestrowanego świata trafia do nagrania
        n.scena(model, data, opis={...}) # nowy świat = nowa scena
        n.zdarzenie("plan", ...)         # dowolne dane z chwili „teraz”
        n.obraz("oko", rgb)              # zdjęcie, które naprawdę dostał robot
    n.zapisz("logs/X/nagranie")          # stany.npz, zdarzenia.jsonl, obrazy.bin
    n = Nagranie.wczytaj("logs/X/nagranie"); t, qpos = n.stany(scena=0)

Nie zmienia przebiegu symulacji: mj_step(m, d, n) dzieli na te same kroki (test: tests/test_nagrywanie.py).
Zdarzenie może mieć dane `prawda` (wiedza symulatora, tylko dla widza); wszystko inne to wiedza robota."""
import contextlib
import json
import time
from pathlib import Path

import cv2
import mujoco
import numpy as np


def _json(v):
    return v.tolist() if isinstance(v, (np.ndarray, np.generic)) else list(v) if isinstance(v, (tuple, set)) else str(v)


class Nagranie:
    def __init__(s, opis=None, fps=60, jakosc=88):
        """fps: ile stanów na sekundę czasu symulacji."""
        s.opis, s.dt, s.jakosc = dict(opis or {}, utworzono=time.strftime("%Y-%m-%d %H:%M:%S")), 1 / fps, jakosc
        s.sceny, s.zdarzenia, s.obrazy, s._t, s._q, s._u, s._s = [], [], [], [], [], [], []
        s.t, s._d, s._nast = 0.0, None, 0.0  # wspólny zegar całego nagrania [s czasu symulacji]

    # ---------- zapis
    @contextlib.contextmanager
    def sledz(s):
        stary = mujoco.mj_step

        def krok(m, d, nstep=1):
            if d is not s._d:
                return stary(m, d, nstep)
            co = max(1, int(round(s.dt / m.opt.timestep)))
            while nstep > 0:
                k = min(co, nstep); stary(m, d, k); nstep -= k; s.t += k * m.opt.timestep
                if s.t >= s._nast:
                    s._stan()
        mujoco.mj_step = krok
        try:
            yield s
        finally:
            mujoco.mj_step = stary
            if s._d is not None:
                s._stan()  # ostatni stan zawsze w nagraniu

    def _stan(s):
        if s._t and s._t[-1] == s.t and s._s[-1] == len(s.sceny) - 1:  # ta sama chwila: zostaje najnowszy stan
            for L in (s._t, s._q, s._u, s._s):
                L.pop()
        s._t.append(s.t); s._q.append(s._d.qpos.astype(np.float32)); s._u.append(s._d.ctrl.astype(np.float32)); s._s.append(len(s.sceny) - 1); s._nast = s.t + s.dt * 0.999

    def scena(s, model, data, opis=None):
        if s._d is not None:
            s._stan()
        s._d = data; s.sceny.append(dict(nr=len(s.sceny), t=s.t, nq=model.nq, nu=model.nu, **(opis or {}))); s._stan()
        return len(s.sceny) - 1

    def skok(s):
        """Stan zmieniony poza mj_step (np. reset świata): zapisz go od razu."""
        s._stan()

    def czekaj(s, dt):
        """Czas, który mija, choć symulator go nie liczy (np. ruch do zdjęcia)."""
        s.t += dt

    def zdarzenie(s, typ, **dane):
        s.zdarzenia.append(dict(t=s.t, scena=len(s.sceny) - 1, typ=typ, **dane)); return s.zdarzenia[-1]

    def obraz(s, nazwa, rgb, **dane):
        s.obrazy.append(cv2.imencode(".jpg", cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, s.jakosc])[1].tobytes())
        return s.zdarzenie("obraz", nazwa=nazwa, nr=len(s.obrazy) - 1, **dane)

    def zapisz(s, kat):
        kat = Path(kat); kat.mkdir(parents=True, exist_ok=True); n = max(len(q) for q in s._q); m = max(len(u) for u in s._u)
        np.savez_compressed(kat / "stany.npz", t=np.array(s._t), scena=np.array(s._s, np.int32), qpos=np.array([np.pad(q, (0, n - len(q))) for q in s._q]), ctrl=np.array([np.pad(u, (0, m - len(u))) for u in s._u]), dlugosci=np.array([len(b) for b in s.obrazy], np.int64))
        (kat / "obrazy.bin").write_bytes(b"".join(s.obrazy))
        with open(kat / "zdarzenia.jsonl", "w") as f:
            for z in [dict(typ="opis", opis=s.opis, sceny=s.sceny), *s.zdarzenia]:
                f.write(json.dumps(z, ensure_ascii=False, default=_json) + "\n")
        return sum(p.stat().st_size for p in kat.iterdir()) / 1e6

    # ---------- odczyt
    @classmethod
    def wczytaj(cls, kat):
        kat, s = Path(kat), cls(); d = np.load(kat / "stany.npz"); L = [json.loads(x) for x in open(kat / "zdarzenia.jsonl")]
        s.opis, s.sceny, s.zdarzenia = L[0]["opis"], L[0]["sceny"], L[1:]; s.T, s.Q, s.U, s.S = d["t"], d["qpos"], d["ctrl"], d["scena"]
        b, k = (kat / "obrazy.bin").read_bytes(), np.r_[0, np.cumsum(d["dlugosci"])]; s.obrazy = [b[k[i] : k[i + 1]] for i in range(len(k) - 1)]; s.t = float(s.T[-1])
        return s

    def obrazek(s, nr):
        return cv2.cvtColor(cv2.imdecode(np.frombuffer(s.obrazy[nr], np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)

    def qpos(s, t):
        """Stan w chwili t (najbliższy zapisany nie później niż t) i numer sceny."""
        i = max(0, int(np.searchsorted(s.T, t + 1e-9)) - 1); return s.Q[i], int(s.S[i])

    def typ(s, *nazwy):
        return [z for z in s.zdarzenia if z["typ"] in nazwy]
