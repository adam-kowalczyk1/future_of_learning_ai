"""R4b: świat pchania (src/sim/pchanie.py) z UKRYTĄ przyczyną zmiany, ruchami-pytaniami i parametrami napraw. TYLKO symulacja.

Przyczyny i odmiany: scripts/R4b_przyczyny.json (jeden wspólny opis dla wszystkich uczniów; skrot() idzie do wyników).
Sędzia używa prawdziwego stanu (stan()); robot widzi tylko obs() i wyniki ruchów-pytań.
"""
import dataclasses
import hashlib
import json

import mujoco
import numpy as np

from . import pchanie as P

PLIK = P.ROOT / "scripts/R4b_przyczyny.json"
SRODEK = np.array([0.0, -0.195])  # środek stołu: punkt, wokół którego obraca się obraz kamery
ZNACZNIKI = np.array([[-0.10, -0.23], [0.10, -0.23], [0.0, -0.15]])  # znane położenia znaczników na stole [m]
R_STYKU = 0.004  # końcówka dotyka znacznika, gdy jest bliżej niż 4 mm
D_LEKKIE, D_DLUGIE = 0.02, 0.04
NAD_KLOCKIEM = 0.010  # sprawdzenie po sukcesie: końcówka 10 mm nad klockiem (niżej ugięcie serw potrąca klocek)
WCIECIE = 0.003  # sprawdzenie po sukcesie: punkty dotyku 3 mm od krawędzi klocka
SIGMA_T = 0.004  # szum pomiaru czasu dojścia [s]
LISTA = ("tarcie", "kamera", "naped", "opoznienie")


def opis():
    return json.loads(PLIK.read_text())


def skrot():
    return hashlib.sha256(PLIK.read_bytes()).hexdigest()[:16]


def losuj_epizody(seed, przyczyny=LISTA):
    """Kolejność przyczyn i ich odmiany dla ziarna: losowane przed startem, identyczne dla wszystkich uczniów."""
    rng, o, out = np.random.default_rng([int(seed), 4242]), opis()["przyczyny"], []
    for p in rng.permutation(list(przyczyny)):
        odm = o[p]["odmiany"]
        z = dict(przyczyna=str(p), **odm[int(rng.integers(len(odm)))])
        if "przes_mm" in z:
            z["kierunek_rad"] = float(rng.uniform(-np.pi, np.pi))
        if "obrot_deg" in z:
            z["obrot_deg"] = float(z["obrot_deg"] * rng.choice([-1, 1]))
        out.append(z)
    return out


def obraz(xy, przes, obrot):
    """Punkt stołu widziany przez kamerę przesuniętą o `przes` [m] i obróconą o `obrot` [rad] wokół środka stołu."""
    c, s = np.cos(obrot), np.sin(obrot)
    return np.array([[c, -s], [s, c]]) @ (np.asarray(xy) - SRODEK) + SRODEK + przes


def obraz_odwr(xy, przes, obrot):
    c, s = np.cos(obrot), np.sin(obrot)
    return np.array([[c, s], [-s, c]]) @ (np.asarray(xy) - SRODEK - przes) + SRODEK


def punkty_dotyku(klocek):
    """Cztery punkty sprawdzenia po sukcesie w układzie klocka: WCIECIE od krawędzi, po dwa na każdej osi."""
    hx, hy = klocek.half[0] - WCIECIE, klocek.half[1] - WCIECIE
    return np.array([[hx, 0.0], [-hx, 0.0], [0.0, hy], [0.0, -hy]])


class Ukryty(P.Pchanie):
    # ukryte (ustawia przyczyna) — wartości nominalne jako pola klasy, bo konstruktor bazowy woła już ik() i reset()
    _przes, _obrot, _droga, _opozn = np.zeros(2), 0.0, 1.0, 0
    # naprawy po stronie robota
    skala_polecen, tempo = 1.0, 1.0

    def __init__(s, klocek=P.KWADRAT, seed=0, zmiany=(), sigma_t=SIGMA_T, **kw):
        super().__init__(klocek, seed=seed, **kw)
        s.sigma_t, s.proby, s.zmiany = sigma_t, 0, [dict(z) for z in zmiany]
        for z in s.zmiany:
            s._zastosuj(z)

    def _zastosuj(s, z):
        p = z["przyczyna"]
        if p == "tarcie":
            s.k = dataclasses.replace(s.k, fric=s.k.fric * z["mnoznik"])
            s.m.geom_friction[s.gk, 0] = s.k.fric
        elif p == "kamera":
            if "przes_mm" in z:
                s._przes = 1e-3 * z["przes_mm"] * np.array([np.cos(z.get("kierunek_rad", 0.0)), np.sin(z.get("kierunek_rad", 0.0))])
            else:
                s._obrot = float(np.radians(z["obrot_deg"]))
        elif p == "naped":
            s._droga = float(z["droga"])
        elif p == "opoznienie":
            s._opozn = int(z["kroki"])
        elif p == "stol":  # przyczyna SPOZA listy (wersja trudniejsza): stół pochylony o kąt wokół osi x albo y
            a, g = np.radians(z["deg"]), 9.81
            s.m.opt.gravity[:] = [g * np.sin(a), 0, -g * np.cos(a)] if z.get("os", "x") == "x" else [0, g * np.sin(a), -g * np.cos(a)]
        elif p == "srodek":  # kandydaci SPOZA listy (rozpoznanie 7): środek masy klocka przesunięty w układzie klocka [mm]
            b = s.m.geom_bodyid[s.gk]
            s.m.body_ipos[b, :2] = 1e-3 * np.array(z["mm"])
            s.m.body_simple[b] = s.m.body_sameframe[b] = 0  # bez tego MuJoCo idzie skrótem i pomija body_ipos (pierwsze podejście rozpoznania 7 było przez to puste)
        elif p == "rozmiar":  # klocek większy albo mniejszy w planie (kamera nadal widzi tylko położenie i kąt)
            s.m.geom_size[s.gk, :2] *= z["mnoznik"]
            s.m.geom_rbound[s.gk] = np.linalg.norm(s.m.geom_size[s.gk])
        elif p == "masa":
            b = s.m.geom_bodyid[s.gk]
            s.m.body_mass[b] *= z["mnoznik"]
            s.m.body_inertia[b] *= z["mnoznik"]
        elif p != "brak":
            raise ValueError(p)

    # ---------- kamera ----------
    def obs(s):
        st = s.stan()
        return np.r_[obraz(st[:2], s._przes, s._obrot), st[2] + s._obrot] + s.sigma * s.rng.standard_normal(3)

    def widzi_koncowke(s):
        return obraz(s._tip(s.d)[:2], s._przes, s._obrot) + s.sigma[:2] * s.rng.standard_normal(2)

    # ---------- napęd ----------
    def ik(s, target, q0, iters=200):
        q, ok = super().ik(target, q0, iters)
        g = s._droga * s.skala_polecen
        if g != 1.0:  # stawy wykonują część zadanej drogi od pozycji home (odczyt serw pokazuje wartość zadaną)
            q = q.copy()
            q[:5] = np.clip(P.HOME[:5] + g * (q[:5] - P.HOME[:5]), s.m.jnt_range[:5, 0], s.m.jnt_range[:5, 1])
        return q, ok

    def reset(s, stan=None):
        s._kolejka = []
        super().reset(stan)

    def _jedz(s, q_from, q_to, T, zapis=None):
        n = max(1, int(round(T * s.tempo / s.m.opt.timestep)))
        for i in range(n):
            a = (i + 1) / n
            s._kolejka.append(q_from[:5] + a * a * (3 - 2 * a) * (q_to[:5] - q_from[:5]))
            if len(s._kolejka) > s._opozn:  # polecenie trafia do serw po _opozn krokach symulacji
                s.d.ctrl[:5] = s._kolejka.pop(0)
            mujoco.mj_step(s.m, s.d)
            if zapis is not None:
                zapis.append(s._tip(s.d).copy())
        return q_to

    # ---------- próby ----------
    def pchnij(s, phi, sk, d, przed=None):
        s.proby += 1
        return super().pchnij(phi, sk, d, przed=przed)

    def _dotknij(s, xy, z=P.Z_PUSH):
        """Końcówka nad punkt xy, w dół na wysokość pchania, postój, powrót. Zwraca None, gdy kinematyka się nie udała; inaczej
        prawdziwe położenie końcówki w dole, położenie widziane przez kamerę i czas dojścia (od polecenia zejścia do zatrzymania)."""
        qs, q = [], P.HOME
        for p in (np.r_[xy, max(P.Z_UP, z + 0.01)], np.r_[xy, z]):
            q, ok = s.ik(p, q)
            if not ok:
                return None
            qs.append(q.copy())
        t0 = s.d.time
        cur, tor = s._jedz(P.HOME, qs[0], 0.6), []
        cur = s._jedz(cur, qs[1], 0.3, tor)
        s._jedz(cur, cur, 0.3, tor)  # postój: linia opóźnienia dalej podaje polecenia
        tor = np.array(tor)
        daleko = np.nonzero(np.linalg.norm(tor - tor[-1], axis=1) > 5e-4)[0]
        t_doj = (daleko[-1] + 1 if len(daleko) else 0) * s.m.opt.timestep
        prawda, widziane = s._tip(s.d).copy(), s.widzi_koncowke()
        cur = s._jedz(cur, qs[0], 0.3)
        s._jedz(cur, P.HOME, 0.6)
        s.czas_sym += s.d.time - t0
        return dict(prawda=prawda, widziane=widziane, czas=float(t_doj + s.sigma_t * s.rng.standard_normal()))

    def _wolny_znacznik(s, klocek_obs, ktory=None):
        """Numer znacznika: wskazany, jeśli leży dalej niż 6 cm od klocka widzianego przez kamerę; inaczej najdalszy od klocka (żeby go nie potrącić)."""
        odl = np.linalg.norm(ZNACZNIKI - np.asarray(klocek_obs)[:2], axis=1)
        return int(ktory) if ktory is not None and odl[int(ktory)] > 0.06 else int(np.argmax(odl))

    def pytanie_znacznik(s, klocek_obs=None, ktory=None):
        """Ruch-pytanie: dotknięcie znacznika. Wynik: kontakt (czujnik w znaczniku) i końcówka widziana przez kamerę minus zadana [m]."""
        s.proby += 1
        i = s._wolny_znacznik(s.obs() if klocek_obs is None else klocek_obs, ktory)
        z = ZNACZNIKI[i]
        r = s._dotknij(z)
        if r is None:
            return dict(ruch="znacznik", wykonane=False)
        return dict(ruch="znacznik", wykonane=True, i=i, znacznik=z.tolist(), kontakt=bool(np.linalg.norm(r["prawda"][:2] - z) < R_STYKU and r["prawda"][2] < P.Z_PUSH + 0.004),
                    roznica=(r["widziane"] - z).tolist(), poza=not s.lezy())

    def pytanie_pusty(s, klocek_obs=None, ktory=None):
        """Ruch-pytanie: ruch bez klocka do znanego punktu. Wynik: czas dojścia [s] i końcówka widziana przez kamerę minus zadana [m]."""
        s.proby += 1
        i = s._wolny_znacznik(s.obs() if klocek_obs is None else klocek_obs, ktory)
        z = ZNACZNIKI[i]
        r = s._dotknij(z)
        if r is None:
            return dict(ruch="pusty", wykonane=False)
        return dict(ruch="pusty", wykonane=True, i=i, punkt=z.tolist(), czas=r["czas"], roznica=(r["widziane"] - z).tolist(), poza=not s.lezy())

    def ruch_do_punktu(s, xy, z):
        """Ruch końcówki do dowolnego punktu (do kalibracji uchybu serw w świecie nominalnym): końcówka widziana przez kamerę minus zadana [m]."""
        s.proby += 1
        r = s._dotknij(np.asarray(xy, float), z)
        return dict(ruch="punkt", wykonane=r is not None, roznica=None if r is None else (r["widziane"] - np.asarray(xy)).tolist())

    def pytanie_pchniecie(s, phi, dlugie=False, przed=None):
        """Ruch-pytanie: lekkie (2 cm) albo dwa razy dłuższe (4 cm) pchnięcie przez środek klocka. Wynik jak z pchnij()."""
        r = s.pchnij(phi, 0.0, D_DLUGIE if dlugie else D_LEKKIE, przed=przed)
        return dict(ruch="dlugie" if dlugie else "lekkie", phi=float(phi), **r)

    def dotknij_klocka(s, klocek_obs=None, poprawka=None):
        """Sprawdzenie po sukcesie („czy na pewno?”), jedna próba: końcówka zjeżdża kolejno nad cztery punkty WCIECIE od krawędzi klocka
        (po dwa na każdej osi klocka) w miejscu, w którym kamera widzi klocek. Styk w punkcie = prawdziwy klocek jest pod końcówką
        (czujnik styku, niezależny od kamery). Cztery styki = klocek leży tam, gdzie go widać, z dokładnością ok. WCIECIE.
        poprawka(xy) → przesunięcie polecenia [m] (robot może odjąć znany uchyb serw)."""
        s.proby += 1
        o = np.asarray(s.obs() if klocek_obs is None else klocek_obs, float)
        c, si = np.cos(o[2]), np.sin(o[2])
        pkt = [o[:2] + np.array([[c, -si], [si, c]]) @ p for p in punkty_dotyku(s.k)]
        styki = []
        for p in pkt:  # każdy punkt: nad punkt, pionowo w dół tuż nad klocek, w górę (dojazd z boku potrącałby klocek)
            r = s._dotknij(p if poprawka is None else p + poprawka(p), 2 * s.k.half[2] + NAD_KLOCKIEM)
            if r is None:
                styki.append(None)
                continue
            st = s.stan()
            ct, st_ = np.cos(st[2]), np.sin(st[2])
            lok = np.array([[ct, st_], [-st_, ct]]) @ (r["prawda"][:2] - st[:2])  # końcówka w układzie prawdziwego klocka
            styki.append(bool(abs(lok[0]) <= s.k.half[0] and abs(lok[1]) <= s.k.half[1]))
        return dict(ruch="dotknij_klocka", wykonane=any(x is not None for x in styki), styki=styki, kontakt=all(x for x in styki if x is not None), poza=not s.lezy())
