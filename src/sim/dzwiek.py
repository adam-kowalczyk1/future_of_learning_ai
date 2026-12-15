"""Dźwięk kontaktu liczony z SIŁ i PRĘDKOŚCI symulatora (E18-0, prototyp). Tylko symulacja.

Zasada: funkcja `graj` nie zna masy, tarcia ani numeru obiektu. Dostaje przebiegi (500 Hz): nacisk i siłę styczną klocek–stół oraz klocek–końcówka,
prędkości poślizgu, prędkości stawów. Właściwości obiektu wpływają na dźwięk tylko przez te przebiegi. Osobno dostaje fakturę powierzchni (głośność i skala
chropowatości) — losową cechę uboczną, niezależną od masy i tarcia.

Uproszczenia (ograniczają wnioski):
 1. Mały lity klocek (4 cm) dzwoni powyżej pasma mikrofonu, więc jego własnych drgań nie modeluję; słychać stół i ramię, wspólny filtr dla wszystkich obiektów.
 2. Szum tarcia: amplituda ~ prędkość^0,75 (INFLUENCE OF SLIDING SPEED ON ROUGHNESS NOISE, hal-02406180) razy zależność od obciążenia, której NIE znamy dla naszego zestawu.
    Dlatego dwa scenariusze: „slaby” — nacisk^0,1 (dźwięk prawie nie niesie obciążenia), „silny” — pierwiastek z siły stycznej (stały ułamek rozpraszanej mocy).
 3. Uderzenie końcówki: impuls siły z symulatora (pierwsze 20 ms), stały kształt; MuJoCo ma miękki kontakt i krok 2 ms, więc barwa uderzenia nie jest wiarygodna.
 4. Szum serw zależy tylko od prędkości stawów (prawdziwy zależy też od obciążenia); jego poziom jest założeniem (`serwa`).
"""
import dataclasses

import mujoco
import numpy as np

from . import pchanie as P
from .pchanie_ukryte import Ukryty

FS, OKNO, SKOK = 16000, 512, 256
PASMA, FAZY = 24, 6  # mel, odcinki ruchu: opuszczanie, 4 ćwiartki pchnięcia, podniesienie i powrót


@dataclasses.dataclass
class Faktura:
    """Cecha uboczna powierzchni: głośność (mnożnik) i skala chropowatości [m]. Losowana niezależnie od masy i tarcia."""
    glosnosc: float = 1.0
    skala: float = 4e-5


class Nagrywany(Ukryty):
    """Świat pchania z zapisem sił kontaktu, poślizgu, prędkości stawów i obciążenia napędów w każdym kroku fizyki."""

    nagraj, co = True, 2  # siły czytane co `co` kroków fizyki (4 ms), między nimi powtórzone; gdy klocek stoi bez dotyku, bez czytania kontaktów

    def obiekt(s, masa, tarcie):
        """Podmienia ukryte właściwości klocka; wygląd (wymiary) bez zmian."""
        b = s.m.geom_bodyid[s.gk]
        s.m.body_inertia[b] *= masa / s.m.body_mass[b]
        s.m.body_mass[b] = masa
        s.k = dataclasses.replace(s.k, fric=tarcie, mass=masa)

    def _krok_zapisu(s):
        d, m = s.d, s.m
        if s._ostatni is not None:
            stoi = False
            if len(s._zapis) % s.co == 0 and s._ostatni[3] == 0 and np.abs(d.qvel[s.bv: s.bv + 6]).max() < 1e-4:
                g = d.contact.geom
                stoi = not ((g == s.gk).any(1) & ~(g == s._stol).any(1)).any()  # klocek nieruchomy i nietknięty przez końcówkę
            if stoi or len(s._zapis) % s.co:
                if len(s._zapis) % s.co == 0:
                    s._tip_pop = s._tip(d)
                s._zapis.append(np.concatenate([s._ostatni, [np.abs(d.qvel[:5]).sum()], d.actuator_force[:5], d.qvel[:5]]))
                return
        f, R = np.zeros(6), d.xmat[m.geom_bodyid[s.gk]].reshape(3, 3)
        v, om, c0 = d.qvel[s.bv: s.bv + 3], R @ d.qvel[s.bv + 3: s.bv + 6], d.qpos[s.bq: s.bq + 3]
        tip = s._tip(d)
        vt = (tip - s._tip_pop) / (m.opt.timestep * (s.co if s._ostatni is not None else 1))
        s._tip_pop = tip
        w = np.zeros(6)  # stół: nacisk, styczna, poślizg·nacisk; końcówka: to samo
        for i in range(d.ncon):
            c = d.contact[i]
            g = {int(c.geom1), int(c.geom2)}
            if s.gk not in g:
                continue
            mujoco.mj_contactForce(m, d, i, f)
            n = c.frame[:3]
            u = v + np.cross(om, c.pos - c0)
            j = 0
            if s._stol not in g:
                u, j = u - vt, 3
            u = u - n * (u @ n)
            w[j: j + 3] += f[0], np.hypot(f[1], f[2]), f[0] * np.linalg.norm(u)
        for j in (2, 5):
            w[j] = w[j] / w[j - 2] if w[j - 2] > 1e-6 else 0.0
        s._ostatni = w
        s._zapis.append(np.r_[w, np.abs(d.qvel[:5]).sum(), d.actuator_force[:5], d.qvel[:5]])

    def _jedz(s, q_from, q_to, T, zapis=None):
        if not (s.nagraj and getattr(s, "_zapis", None) is not None):
            return super()._jedz(q_from, q_to, T, zapis)
        n = max(1, int(round(T * s.tempo / s.m.opt.timestep)))
        for i in range(n):
            a = (i + 1) / n
            s.d.ctrl[:5] = q_from[:5] + a * a * (3 - 2 * a) * (q_to[:5] - q_from[:5])
            mujoco.mj_step(s.m, s.d)
            s._krok_zapisu()
        s._granice.append(len(s._zapis))
        return q_to

    def pchnij(s, phi, sk, d, przed=None):
        """Jak Ukryty.pchnij; dodatkowo `zapis` [krok, 17] i `granice` odcinków ruchu (znane robotowi z własnego polecenia)."""
        s._stol = mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_GEOM, "stol")
        s._zapis, s._granice, s._tip_pop, s._ostatni = [], [0], s._tip(s.d).copy(), None
        r = super().pchnij(phi, sk, d, przed=przed)
        if r["wykonane"]:
            r.update(zapis=np.array(s._zapis), granice=np.array(s._granice))
        s._zapis = None
        return r


def filtr_stolu(seed=0, n=6):
    """Wspólna odpowiedź stołu i ramienia: kilka rezonansów 150–3000 Hz na łagodnym tle. Ta sama dla wszystkich obiektów."""
    rng, f = np.random.default_rng([seed, 181]), np.fft.rfftfreq(OKNO, 1 / FS)
    H = 0.3 / (1 + (f / 4000) ** 2)
    for f0, q, a in zip(np.exp(rng.uniform(np.log(150), np.log(3000), n)), rng.uniform(5, 20, n), rng.uniform(0.5, 1.5, n)):
        H = H + a / np.sqrt((1 - (f / f0) ** 2) ** 2 + (f / f0 / q) ** 2 + 1e-3) / q
    return H


def graj(zapis, dt, faktura, scenariusz, rng, H, serwa=0.3, mikrofon=0.02, wykladnik=0.75):
    """Przebiegi sił → fala dźwiękowa 16 kHz. Nie ma dostępu do masy, tarcia ani numeru obiektu. `wykladnik`: zależność szumu tarcia od prędkości poślizgu."""
    Nst, Tst, Vst, Nko, Tko, Vko, vq = zapis[:, :7].T
    obc = (lambda N, T: np.maximum(N, 0) ** 0.1 * (N > 1e-3)) if scenariusz == "slaby" else (lambda N, T: np.sqrt(np.maximum(T, 0)))
    n_ram = int(len(zapis) * dt * FS / SKOK)
    t_ram, t = np.arange(n_ram) * SKOK / FS, np.arange(len(zapis)) * dt
    f, fala = np.fft.rfftfreq(OKNO, 1 / FS), np.zeros(n_ram * SKOK + OKNO)
    X = np.zeros((n_ram, len(f)), complex)
    los = lambda: (rng.standard_normal(X.shape) + 1j * rng.standard_normal(X.shape)) / np.sqrt(2)
    for N, T, V in ((Nst, Tst, Vst), (Nko, Tko, Vko)):
        a = np.interp(t_ram, t, faktura.glosnosc * obc(N, T) * np.abs(V) ** wykladnik)
        fc = np.maximum(np.interp(t_ram, t, np.abs(V)) / faktura.skala, 50.0)
        X += los() * a[:, None] / (1 + (f[None] / fc[:, None]) ** 2) * H
    X += los() * (serwa * np.interp(t_ram, t, vq) * 0.15)[:, None] / (1 + (f / 800) ** 2) + mikrofon * los()
    on = np.flatnonzero((Nko > 1e-3) & (np.r_[0.0, Nko[:-1]] <= 1e-3))
    if len(on):  # pierwsze dotknięcie: impuls siły z symulatora, szerokopasmowo przez filtr stołu
        J = Nko[on[0]: on[0] + int(0.02 / dt)].sum() * dt
        i = min(int(on[0] * dt * FS / SKOK), n_ram - 1)
        X[i] += 40 * J * H * np.exp(-2j * np.pi * f * 0.5 * OKNO / FS) / (1 + (f / 1500) ** 2)
    okno = np.hanning(OKNO)
    for i, r in enumerate(np.fft.irfft(X * np.sqrt(OKNO), OKNO, axis=1)):
        fala[i * SKOK: i * SKOK + OKNO] += okno * r
    return fala


def _mel():
    m = lambda f: 2595 * np.log10(1 + f / 700)
    p, f = 700 * (10 ** (np.linspace(m(60), m(7600), PASMA + 2) / 2595) - 1), np.fft.rfftfreq(OKNO, 1 / FS)
    return np.maximum(0, np.minimum((f[None] - p[:-2, None]) / (p[1:-1] - p[:-2])[:, None], (p[2:, None] - f[None]) / (p[2:] - p[1:-1])[:, None])) + 1e-12


MEL = _mel()


def logmel(fala):
    """[ramka, 24] logarytm energii w pasmach mel; ramka 32 ms co 16 ms."""
    n = (len(fala) - OKNO) // SKOK + 1
    R = np.stack([fala[i * SKOK: i * SKOK + OKNO] for i in range(n)]) * np.hanning(OKNO)
    return np.log((np.abs(np.fft.rfft(R, axis=1)) ** 2) @ MEL.T + 1e-6)


def fazy(x, dt_x, granice, dt):
    """Średnia przebiegu [czas, cechy] w 6 odcinkach ruchu wyznaczonych przez własne polecenia robota (nie przez dźwięk)."""
    g = np.asarray(granice) * dt
    kr = [g[1], g[2], *[g[2] + (g[10] - g[2]) * q / 4 for q in (1, 2, 3, 4)], g[-1]]  # g[1]: koniec dojazdu, g[2]: końcówka na wysokości pchania, g[10]: koniec pchnięcia
    i = np.clip((np.array(kr) / dt_x).astype(int), 0, len(x))
    return np.concatenate([x[a: max(b, a + 1)].mean(0) if a < len(x) else x[-1] for a, b in zip(i[:-1], i[1:])])


def cechy_dzwieku(fala, granice, dt):
    return fazy(logmel(fala), SKOK / FS, granice, dt)


def cechy_obciazenia(zapis, granice, dt, rng, szum=0.02):
    """Obciążenie 5 napędów (moment z symulatora + szum), średnie w tych samych odcinkach: tani odpowiednik prądu serw."""
    u = zapis[:, 7:12]
    return fazy(u + szum * rng.standard_normal(u.shape), dt, granice, dt)
