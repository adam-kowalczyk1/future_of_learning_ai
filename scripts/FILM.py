"""Film o jednym robocie: montaż automatyczny z nagrań DEMO_robot.py. Nic nie jest inscenizowane: każda klatka powstaje z zapisanych stanów, a wybór scen jest stały (pierwszy świat, wszystkie trzy zadania, udane i nieudane).
  python scripts/FILM.py glowny|krotki|dziecinstwo [--seed 540] [--wyj to_human/film] [--co N]    (--co N: co N-ta klatka, szybki podgląd)"""
import argparse
import bisect
import functools
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from src.sim import kamera as K  # noqa: E402
from src.sim import pchanie as P  # noqa: E402
from src.sim.film import *  # noqa: E402,F403
from src.sim.film import AKC, CZERW, FPS, LINIA, POM, SZARY, TEKST, TLO, ZIEL, H, W  # noqa: E402
from src.sim.nagrywanie import Nagranie  # noqa: E402

ZN = dict(obrot="obrót w miejscu", przejscie="wąskie przejście", przeszkoda="ominięcie przeszkody")
KN = dict(D="nowy świat, znany wygląd", N="nowy świat, nowy wygląd", K="nowy świat, przestawiona kamera")
EX, EY, EW, EH, PX, PW_, PH = 50, 132, 1290, 790, 1370, 500, 375
pl = lambda v, n=1: f"{v:.{n}f}".replace(".", ",").replace("-", "−")


def nastepny(st, phi, y):
    a = st[2] + phi; u, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); return np.r_[st[:2] + y[0] * u + y[1] * n, st[2] + y[2]]


def obrys(st, half, ksztalt="box"):
    w = np.array([(np.cos(t), np.sin(t)) for t in np.arange(24) * np.pi / 12]) if ksztalt == "owal" else np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float)
    w = w * np.asarray(half)[:2]; c, n = np.cos(st[2]), np.sin(st[2]); return np.column_stack([st[0] + w[:, 0] * c - w[:, 1] * n, st[1] + w[:, 0] * n + w[:, 1] * c])


class Widok:
    def __init__(s, kat, wiedza=None):
        s.n = Nagranie.wczytaj(kat); s.w = wiedza; s.Z = {}
        for z in s.n.zdarzenia:
            s.Z.setdefault(z["typ"], []).append(z)
        s.T = {k: [z["t"] for z in v] for k, v in s.Z.items()}; s._s3 = {}

    def ost(s, typ, t, od=-1.0):
        """Ostatnie zdarzenie danego typu nie później niż t i nie wcześniej niż od."""
        i = bisect.bisect_right(s.T.get(typ, []), t + 1e-9) - 1; return s.Z[typ][i] if i >= 0 and s.T[typ][i] >= od - 1e-9 else None

    def scena3d(s, nr, rozm):
        o = s.n.sceny[nr]; zd = next((z for z in s.Z.get("obraz", []) if z["scena"] == nr), None); war = K.Warunki(**{k: (tuple(v) if isinstance(v, list) else v) for k, v in zd["warunki"].items()}) if zd else K.Warunki()
        war = K.Warunki(klocek_rgb=war.klocek_rgb, stol_rgb=war.stol_rgb, faktura=war.faktura, polysk=war.polysk, jasnosc=war.jasnosc, barwa=war.barwa, kierunek=war.kierunek); kl = (tuple(o["half"]), o["ksztalt"], repr(war), rozm)
        if kl not in s._s3:
            if len(s._s3) > 3:
                s._s3.pop(next(iter(s._s3))).r.close()
            s._s3[kl] = Scena3D(o, rozm, war, azym=110, elew=-31, odl=0.63, patrz=(0.0, -0.155, 0.07))
        return s._s3[kl]

    def poza(s, t):
        """Stan do narysowania i czy ruch jest rekonstrukcją (ruch do zdjęcia, którego symulator nie liczy)."""
        q, sc = s.n.qpos(t); q = q.copy(); a, b = s.ost("ruch_do_zdjecia", t), s.ost("spojrzenie", t); z = max((v for v in (a, b) if v), key=lambda v: v["t"], default=None)
        if z and z["scena"] == sc and t < z["t"] + z["czas"]:
            f = (t - z["t"]) / z["czas"]; g = lambda v: v * v * (3 - 2 * v); dom = q[:6].copy(); cel = np.array(z["poza"])[:6]
            if z["typ"] == "spojrzenie":
                i = s.Z["spojrzenie"].index(z); p = s.Z["spojrzenie"][i - 1] if i else None; od = np.array(p["poza"])[:6] if p and abs(p["t"] + p["czas"] - z["t"]) < 0.02 else dom; q[:6] = od + g(min(1, f / 0.6)) * (cel - od)
            else:
                q[:6] = dom + g(min(1, 2 * f) if f < 0.5 else 2 - 2 * f) * (cel - dom)
            return q, sc, True
        return q, sc, False

    def zewn(s, t, rozm=(EH, EW), nakladki=True, od=-1.0):
        q, sc, rek = s.poza(t); S = s.scena3d(sc, rozm); x = S.klatka(q)
        if nakladki and (z := s.ost("zadanie", t, od)):
            c = z["cel"]; st = lambda p: S.rzut(np.column_stack([p, np.full(len(p), 0.0005)]))
            for a in c["zakazane"]:
                pole(x, st(np.array([(a[0], max(a[2], -.30)), (a[1], max(a[2], -.30)), (a[1], min(a[3], -.10)), (a[0], min(a[3], -.10))])), CZERW, 0.45)
            if c["kat"] is not None:
                linia(x, st(obrys([*c["poz"], c["kat"]], c["half"])), ZIEL, 3, True)
            if c.get("promien"):
                a = np.linspace(0, 6.283, 60); linia(x, st(np.column_stack([c["start"][0] + c["promien"] * np.cos(a), c["start"][1] + c["promien"] * np.sin(a)])), CZERW, 2, True, 9)
            if c["kat"] is not None:
                pass
            else:
                a = np.linspace(0, 6.283, 40); linia(x, st(np.column_stack([c["poz"][0] + .015 * np.cos(a), c["poz"][1] + .015 * np.sin(a)])), ZIEL, 3, True)
        return x, sc, rek

    def oko(s, t):
        z = s.ost("obraz", t); return None if z is None else cv2.resize(s.n.obrazek(z["nr"]), (PW_, PH), interpolation=cv2.INTER_CUBIC)

    def wnetrze(s, t, od=-1.0):
        """Mapa w głowie robota, z góry. Biała kropkowana linia to prawda, której robot nie zna."""
        x = np.full((PH, PW_, 3), (20, 24, 31), np.uint8); sk = 1560.0; m = lambda p: np.column_stack([PW_ / 2 + np.atleast_2d(p)[:, 0] * sk, PH / 2 - 6 - (np.atleast_2d(p)[:, 1] + 0.196) * sk])
        for v in np.arange(-0.15, 0.16, 0.05):
            linia(x, m([(v, -0.32), (v, -0.07)]), LINIA, 1)
        for v in np.arange(-0.30, -0.06, 0.05):
            linia(x, m([(-0.17, v), (0.17, v)]), LINIA, 1)
        z = s.ost("zadanie", t, od)
        if z:
            c = z["cel"]
            for a in c["zakazane"]:
                pole(x, m(np.array([(a[0], max(a[2], -.32)), (a[1], max(a[2], -.32)), (a[1], min(a[3], -.07)), (a[0], min(a[3], -.07))])), CZERW, 0.35)
            if c["kat"] is not None:
                linia(x, m(obrys([*c["poz"], c["kat"]], c["half"])), ZIEL, 2, True)
            if c.get("promien"):
                a = np.linspace(0, 6.283, 60); linia(x, m(np.column_stack([c["start"][0] + c["promien"] * np.cos(a), c["start"][1] + c["promien"] * np.sin(a)])), CZERW, 1, True, 6)
            if c["kat"] is not None:
                pass
            else:
                a = np.linspace(0, 6.283, 40); linia(x, m(np.column_stack([c["poz"][0] + .015 * np.cos(a), c["poz"][1] + .015 * np.sin(a)])), ZIEL, 2, True)
        p, k = s.ost("polecenie", t, od), s.ost("skutek", t, od)
        pl_ = s.ost("plan", t, z["t"] if z else 1e9)
        if p is None:
            return x
        po = k is not None and k["licznik"] == p["licznik"] and k["t"] >= p["t"]; st = np.array(k["po"] if po else p["widzi"]); half = (k if po else p)["half"] or P.PROSTOKAT.half; kon = (k if po else p)["kontur"]
        if pl_ and not po and pl_["t"] <= p["t"]:
            for tor in reversed(pl_["tory"][1:]):
                linia(x, m(np.array(tor)[:, :2]), (70, 96, 130), 1)
            tor = m(np.array(pl_["tory"][0])[:, :2]); linia(x, tor, AKC, 2)
            for v in tor[1:]:
                cv2.circle(x, tuple(int(a) for a in v), 3, AKC, -1, cv2.LINE_AA)
        n1 = p.get("przewiduje")
        if n1 is None and s.w and s.nr(p) >= 10:
            n1 = nastepny(np.array(p["widzi"]), p["akcja"][0], np.array(s.w["przewiduje"][s.nr(p)]))
        if n1 is not None:
            if p.get("niepewnosc"):
                a, b = p["niepewnosc"][:2]; al = p["widzi"][2] + p["akcja"][0]; q = np.linspace(0, 6.283, 40); el = np.column_stack([n1[0] + a * np.cos(q) * np.cos(al) - b * np.sin(q) * np.sin(al), n1[1] + a * np.cos(q) * np.sin(al) + b * np.sin(q) * np.cos(al)]); pole(x, m(el), AKC, 0.35); linia(x, m(el), (150, 200, 255), 1, True)
            linia(x, m(obrys(n1, half)), AKC, 2, True, 7)
        if kon is not None and len(kon) > 2:
            linia(x, m(cv2.perspectiveTransform(np.array(kon, np.float32)[None], np.array(p["H"], np.float64))[0]), (250, 205, 80), 1, True)
        linia(x, m(obrys(st, half)), POM, 2, True)
        if not po:
            a, b = P.punkty_pchniecia(np.array(p["widzi"]), *p["akcja"]); a, b = m(a)[0], m(b)[0]; cv2.arrowedLine(x, tuple(int(v) for v in a), tuple(int(v) for v in b), TEKST, 2, cv2.LINE_AA, tipLength=0.18)
        o = s.n.sceny[p["scena"]]; q, _ = s.n.qpos(t); kat = 2 * np.arctan2(q[12], q[9]); linia(x, m(obrys([q[6], q[7], kat], o["half"], o["ksztalt"])), (235, 235, 235), 1, True, 3)
        if not (k if po else p)["widoczny"]:
            ramka(x, (90, 165), (340, 44), (70, 20, 20)); napis(x, "robot nie widzi klocka", (PW_ / 2, 172), 24, od="s")
        a = 12
        for n, kol, prz in (("widzi", POM, 0), ("przewiduje", AKC, 6), ("prawda (dla widza)", (235, 235, 235), 3)):
            linia(x, [(a, PH - 15), (a + 26, PH - 15)], kol, 2, przer=prz); a += 34 + napis(x, n, (a + 32, PH - 26), 17, SZARY) + 14
        return x

    def nr(s, p):
        return bisect.bisect_left(s.T["polecenie"], p["t"])


def wynik(w):
    if w["sukces"]:
        return "próba udana", ZIEL
    return ("porażka: robot zgubił klocek" if w["brak"] else "porażka: klocek wyjechał za daleko" if w["naruszenie"] and w["zadanie"] == "obrot" else "porażka: złamany zakaz" if w["naruszenie"] else "porażka: skończyły się ruchy"), CZERW


def pusta():
    return np.full((H, W, 3), TLO, np.uint8)


def karta(tytul, wiersze, sek, pod=None):
    """Plansza z tekstem; pojawia się i znika płynnie."""
    x = pusta(); napis(x, tytul, (160, 190), 62, gruba=True); y = 320
    for w in wiersze:
        if isinstance(w, tuple):
            napis(x, w[0], (160, y), 34, w[2] if len(w) > 2 else SZARY); napis(x, w[1], (720, y), 34, TEKST); y += 62
        else:
            napis(x, w, (160, y), 36, TEKST if w else SZARY); y += 58
    if pod:
        napis(x, pod, (160, 940), 26, SZARY)
    n = int(sek * FPS)
    for i in range(n):
        a = min(1, i / 10, (n - 1 - i) / 10); yield x if a >= 1 else (np.array(TLO) + (x.astype(np.float32) - TLO) * max(a, 0)).astype(np.uint8)


def wykres(x, xy, rozm, S, xs, opx, ymax, yn=4, log=False, fmt=lambda v: pl(v, 0), pion=()):
    """S: [(nazwa, kolor, wartości, od, do)]."""
    a, b = xy; w, h = rozm; q = np.log10 if log else (lambda v: np.asarray(v, float)); q0, q1 = float(q(xs[0])), float(q(xs[-1])); X = lambda v: a + w * (q(v) - q0) / (q1 - q0); Y = lambda v: b + h * (1 - np.clip(np.asarray(v, float) / ymax, 0, 1))
    for i in range(yn + 1):
        v = ymax * i / yn; linia(x, [(a, float(Y(v))), (a + w, float(Y(v)))], LINIA, 1); napis(x, fmt(v), (a - 14, float(Y(v)) - 14), 24, SZARY, od="p")
    for v, n in opx:
        napis(x, n, (float(X(v)), b + h + 12), 24, SZARY, od="s")
    for v in pion:
        linia(x, [(float(X(v)), b), (float(X(v)), b + h)], POM, 2, przer=8)
    for n, kol, y, lo, hi in S:
        if lo is not None:
            pole(x, np.r_[np.column_stack([X(xs), Y(lo)]), np.column_stack([X(xs), Y(hi)])[::-1]], kol, 0.18)
        linia(x, np.column_stack([X(xs), Y(y)]), kol, 3); napis(x, n, (a + w + 14, float(Y(y[-1])) - 16), 26, kol)


class Film:
    def __init__(s, kat, co=1):
        s.kat, s.co, s.i = Path(kat), co, 0; s.wi = json.loads((s.kat / "wiedza.json").read_text())
        s.zy, s.et, s.za = Widok(s.kat / "zycie", s.wi), Widok(s.kat / "etapy"), Widok(s.kat / "zadania"); s.rozdz = []

    # ---------- wspólny ekran
    def ekran(s, v, t, tytul, tempo, hud, od=-1.0, dol=None, rozmyj=1, krok=0.0, baner=None):
        x = pusta(); ost, oko_, wn = None, v.oko(t), v.wnetrze(t, od)
        if rozmyj > 1:  # szybkie tempo: średnia z kilku chwil zamiast migotania
            e = np.mean([v.zewn(max(t - krok * i / rozmyj, 0), od=od)[0].astype(np.float32) for i in range(rozmyj)], 0).astype(np.uint8); _, sc, rek = v.poza(t)
        else:
            e, sc, rek = v.zewn(t, od=od)
        x[EY : EY + EH, EX : EX + EW] = e
        if oko_ is not None:
            x[EY : EY + PH, PX : PX + PW_] = oko_
        x[EY + EH - PH : EY + EH, PX : PX + PW_] = wn
        napis(x, tytul, (EX, 44), 38, gruba=True); tt = "czas rzeczywisty" if tempo == 1 else f"przyspieszenie ×{pl(tempo, 0)}" if tempo else "stop-klatka"; b = len(tt) * 13 + 40; ramka(x, (PX + PW_ - b, 42), (b, 46), (28, 70, 120) if tempo == 1 else (120, 66, 20) if tempo else (70, 70, 80)); napis(x, tt, (PX + PW_ - b / 2, 50), 26, od="s")
        for (a, b), n in (((EX, EY), "WIDOK Z ZEWNĄTRZ · tylko dla widza"), ((PX, EY), "OCZY ROBOTA · prawdziwe zdjęcie wejściowe"), ((PX, EY + EH - PH), "WNĘTRZE ROBOTA · co widzi, planuje i przewiduje")):
            napis(x, n, (a, b - 27), 19, SZARY)
        if rek:
            ramka(x, (EX, EY + EH - 34), (420, 34), (0, 0, 0), 0.62); napis(x, "rekonstrukcja: ruch do zdjęcia nie był symulowany", (EX + 12, EY + EH - 27), 18, POM)
        pr = v.n.sceny[sc]["prawda"]; na = float(np.hypot(*pr["nachylenie"])); p = v.ost("polecenie", t, od); k = v.ost("skutek", t, od); oczy = ""
        if p:
            z = k if k and k["licznik"] == p["licznik"] and k["t"] >= p["t"] else p; w_ = z.get("po", z.get("widzi")); oczy = f"   ·   błąd oczu {pl(1e3 * float(np.hypot(w_[0] - z['prawda'][0], w_[1] - z['prawda'][1])))} mm"
        napis(x, f"Robot tego nie wie:  stół pochylony {pl(na, 0)}°   ·   napęd {pl(100 * pr['naped'], 0)}%{oczy}", (EX, EY + EH + 12), 21, SZARY)
        for a, (n, w, kol) in zip((50, 370, 860, 1230, 1540), hud):
            napis(x, n, (a, 966), 20, SZARY); napis(x, w, (a, 992), 38, kol, gruba=True)
        if dol is not None:
            dol(x)
        if baner:
            ramka(x, (EX, EY + EH - 190), (EW, 156), (10, 13, 18), 0.82); napis(x, baner[0], (EX + 34, EY + EH - 176), 40, POM, True); napis(x, baner[1], (EX + 34, EY + EH - 122), 27); napis(x, baner[2], (EX + 34, EY + EH - 84), 24, SZARY)
        return x

    def hud(s, v, t, od=-1.0, zycie=False, zad=None, dod=None):
        p = v.ost("polecenie", t, od); k = v.ost("skutek", t, od)
        if zycie:
            i = v.nr(p) if p else -1; li = max((z["licznik"] for z in (p, v.ost("spojrzenie", t, od)) if z), default=0); b = s.wi["blad_mm"][max(0, i - 24) : i + 1] if i >= 10 else []
            return [("INTERAKCJE", f"{li} / 1000", TEKST), ("ZADANIE", "losowe pchanie" if i >= 0 else "patrzy na siebie", TEKST), ("BŁĄD PRZEWIDYWANIA", f"{pl(float(np.median(b)))} mm" if len(b) else "brak modelu", AKC), ("ZMIENNE CREATE", str(sum(z < i or (z == i and bool(k) and k["licznik"] == p["licznik"]) for z in s.wi["zdarzenia"])), POM), ("SPODZIEWANY BŁĄD", "nie ocenia", SZARY)]
        z = v.ost("zadanie", t, od); e = "–"
        if p and k and k["licznik"] == p["licznik"] and p.get("przewiduje"):
            e = f"{pl(1e3 * float(np.hypot(k['po'][0] - p['przewiduje'][0], k['po'][1] - p['przewiduje'][1])))} mm"
        nie = f"±{pl(1e3 * float(np.hypot(*p['niepewnosc'][:2])))} mm" if p and p.get("niepewnosc") else "brak"
        return [("RUCH W ZADANIU", f"{p['licznik'] if p and z else 0} / 15", TEKST), ("ZADANIE", ZN[z["zadanie"]] if z else "poznaje nowy świat", TEKST), ("BŁĄD PRZEWIDYWANIA", e, AKC), ("ZMIENNE CREATE", str(dod if dod is not None else (z or {}).get("osi", len(s.wi["zdarzenia"]))), POM), ("SPODZIEWANY BŁĄD", nie, TEKST)]

    def iskra(s, x, i):
        """Mały wykres błędu przewidywania pod licznikami."""
        b = np.array(s.wi["blad_mm"][10 : i + 1])
        if len(b) < 30:
            return
        g = np.array([np.median(b[max(0, j - 24) : j + 1]) for j in range(0, len(b), 4)]); n = len(s.wi["blad_mm"]); linia(x, np.column_stack([EX + 1820 * (10 + 4 * np.arange(len(g))) / n, 1072 - 26 * np.clip(g / 30, 0, 1)]), AKC, 2)
        for z in s.wi["zdarzenia"]:
            if z <= i:
                a = EX + 1820 * z / n; linia(x, [(a, 1044), (a, 1074)], POM, 2)

    # ---------- sceny
    def odcinek(s, v, t0, t1, tempo, tytul, od=-1.0, zycie=False, baner=None, **k):
        n = max(1, int(round((t1 - t0) / tempo * FPS)))
        for i in range(n):
            s.i += 1; t = t0 + (t1 - t0) * (i + 1) / n
            if s.co > 1 and s.i % s.co:
                yield None; continue
            p = v.ost("polecenie", t, od)
            yield s.ekran(v, t, tytul, tempo, s.hud(v, t, od, zycie, **k), od, (lambda x: s.iskra(x, v.nr(p))) if zycie and p else None, 4 if tempo >= 30 else 1, tempo / FPS, baner(t) if callable(baner) else baner)

    def stop(s, v, t, sek, tytul, od, tag, kol, **k):
        x = s.ekran(v, t, tytul, 0, s.hud(v, t, od, **k), od); ramka(x, (EX + EW / 2 - 390, EY + 330), (780, 96), (10, 13, 18), 0.85); napis(x, tag, (EX + EW / 2, EY + 352), 44, kol, True, od="s")
        for _ in range(int(sek * FPS)):
            s.i += 1; yield x

    def dziecinstwo(s, tempo, zwolnij=True):
        v, w, T = s.zy, s.wi, s.zy.T["polecenie"]; kon = v.n.T[-1]; t = v.Z["spojrzenie"][0]["t"]; tyt = "Dzieciństwo: 1000 własnych interakcji"
        st = [(T[z], j + 1) for j, z in enumerate(w["zdarzenia"])] if zwolnij else []
        for tz, j in st:
            yield from s.odcinek(v, t, tz, tempo, tyt, zycie=True); tk = min(tz + 7.0, kon); i = bisect.bisect_left(T, tz)
            yield from s.odcinek(v, tz, tk, 1, tyt, zycie=True, baner=(f"Pchnięcie {i}: robot tworzy zmienną nr {j}", "Przez wiele pchnięć z rzędu przewidywał z nią lepiej niż bez niej.", "Sam zdecydował, że jej potrzebuje. Nie dostał nazwy ani liczby właściwości świata.")); t = tk
        yield from s.odcinek(v, t, kon, tempo, tyt, zycie=True)

    def proby(s, v, kom, ram, sw, tytul, dl=9.0, pierwszy=True, zad=None):
        """Wszystkie zadania w danym świecie: pierwszy ruch w czasie rzeczywistym, reszta szybciej, na końcu wynik."""
        for z in v.Z["zadanie"]:
            ns = v.ost("nowy_swiat", z["t"])
            if (ns["komorka"], ns["ram"], ns["swiat"]) != (kom, ram, sw) or (zad and z["zadanie"] != zad):
                continue
            wy = next(q for q in v.Z["wynik"] if q["t"] >= z["t"]); sk = [q["t"] for q in v.Z["skutek"] if z["t"] < q["t"] <= wy["t"]]; a = z["t"]; tt = f"{tytul}: {ZN[z['zadanie']]}"
            t1 = sk[0] + 0.6 if sk else wy["t"]; t1 = min(t1, wy["t"])
            if pierwszy:
                yield from s.odcinek(v, a, t1, 1, tt, od=a)
                if wy["t"] - t1 > 0.3:
                    yield from s.odcinek(v, t1, wy["t"], max(1, round((wy["t"] - t1) / max(dl - (t1 - a), 3))), tt, od=a)
            else:
                yield from s.odcinek(v, a, wy["t"], max(1, round((wy["t"] - a) / dl)), tt, od=a)
            yield from s.stop(v, wy["t"], 1.3, tt, a, *wynik(wy))

    def etapy(s, zadanie, dl):
        """Ten sam świat i to samo zadanie na siedmiu etapach nauki, obok siebie i zsynchronizowane."""
        v, K_ = s.et, []
        for z in v.Z["zadanie"]:
            if z["zadanie"] == zadanie:
                K_.append((z, next(q for q in v.Z["wynik"] if q["t"] >= z["t"])))
        naj = max(w["t"] - z["t"] for z, w in K_); te = max(1, round(naj / dl)); n = int(naj / te * FPS) + 45; pw, ph, zap = 440, 330, {}
        for i in range(n):
            s.i += 1
            if s.co > 1 and s.i % s.co:
                yield None; continue
            x = pusta(); napis(x, f"Ten sam świat, to samo zadanie: {ZN[zadanie]}", (EX, 44), 38, gruba=True); napis(x, f"przyspieszenie ×{te}", (W - 50, 50), 26, POM, od="p")
            for j, (z, w) in enumerate(K_):
                a, b = 50 + (j % 4) * 460, 130 + (j // 4) * 440; t = z["t"] + (i + 1) * te / FPS; kon = t >= w["t"]
                if not kon or j not in zap:
                    e, _, _ = v.zewn(min(t, w["t"]), (ph, pw), od=z["t"])
                    if kon:
                        zap[j] = e
                else:
                    e = zap[j]
                x[b : b + ph, a : a + pw] = e; napis(x, f"po {z['etap']} interakcjach" if z["etap"] else "przed nauką (ruchy losowe)", (a, b + ph + 8), 25, gruba=True); napis(x, f"{z['pchniec_w_nauce']} pchnięć, zmiennych: {z['osi']}" if z["pchniec_w_nauce"] else "jeszcze nic nie pchnął", (a, b + ph + 40), 20, SZARY)
                if kon:
                    ok = w["sukces"]; ramka(x, (a, b + ph - 44), (pw, 44), (16, 84, 50) if ok else (110, 30, 30), 0.88); napis(x, f"udana, ruchów: {w['pchniec']}" if ok else wynik(w)[0], (a + pw / 2, b + ph - 37), 24, od="s")
            napis(x, "Widok z zewnątrz.", (1430, 590), 26); napis(x, "Jedna próba na etap to przykład,", (1430, 630), 24, SZARY); napis(x, "a nie dowód: zobacz statystykę.", (1430, 662), 24, SZARY); napis(x, "Wagi są zamrożone na czas zadania.", (1430, 712), 24, SZARY); yield x

    def statystyka(s, sek):
        f = Path("logs/DEMO/statystyka.json")
        if not f.exists():
            return
        q = json.loads(f.read_text()); xs = [e for e in q["etapy"] if e]; x = pusta(); napis(x, "Ile nauki naprawdę trzeba?", (160, 120), 56, gruba=True); napis(x, f"Sukces pierwszej próby w nowych światach, {q['ziaren']} niezależnych robotów, {q['prob_na_etap']} prób na etap. Pole: przedział 95%.", (160, 200), 26, SZARY)
        g = lambda i: [100 * q["sukces"][str(e)][i] for e in xs]; wykres(x, (280, 290), (1240, 560), [("sukces", AKC, g(0), g(1), g(2))], xs, [(e, str(e)) for e in xs], 100, fmt=lambda v: f"{pl(v, 0)}%", log=True); napis(x, "własne interakcje", (900, 905), 24, SZARY, od="s"); napis(x, f"Przed nauką, ruchy losowe: {pl(100 * q['sukces']['0'][0], 0)}%", (160, 970), 28)
        for _ in range(int(sek * FPS)):
            s.i += 1; yield x

    def znaczenie(s, sek):
        """Co oznacza pierwsza zmienna? Prawdziwe właściwości zna tylko widz."""
        C, U = np.array(s.wi["C"]), np.array(s.wi["U"])
        if not C.size or not len(s.wi["zdarzenia"]):
            return
        r = [[abs(np.corrcoef(C[:, k], U[:, i])[0, 1]) if np.ptp(C[:, k]) else 0 for i in (0, 1)] for k in range(C.shape[1])]; x = pusta(); napis(x, "Co oznacza zmienna, którą robot sam utworzył?", (160, 110), 52, gruba=True); napis(x, "Robot nie zna nazw. Porównanie z prawdą widzi tylko widz.", (160, 185), 27, SZARY); i = int(np.argmax(r[0])); zn = np.sign(np.corrcoef(C[:, 0], U[:, i])[0, 1]) or 1
        X = np.linspace(200, 1720, len(C)); Y = lambda v: 560 - 190 * np.clip(v, -1.2, 1.2); sk = np.abs(C[:, 0]).max() or 1
        for v in (-1, 0, 1):
            linia(x, [(200, Y(v)), (1720, Y(v))], LINIA, 1)
        linia(x, np.column_stack([X, Y(U[:, i])]), (230, 230, 230), 2); linia(x, np.column_stack([X, Y(zn * C[:, 0] / sk)]), POM, 3); napis(x, "zmienna robota", (200, 800), 28, POM, True); napis(x, f"prawda: {('nachylenie stołu', 'siła napędu')[i]}", (480, 800), 28); napis(x, "kolejne pchnięcia w dzieciństwie", (960, 850), 22, SZARY, od="s")
        for k in range(C.shape[1]):
            napis(x, f"zmienna {k + 1}: zgodność z nachyleniem {pl(r[k][0], 2)}, z napędem {pl(r[k][1], 2)}", (200, 900 + 38 * k), 27)
        for _ in range(int(sek * FPS)):
            s.i += 1; yield x

    def kalibracja(s, ram, sek_tempo, tytul):
        v = s.za; ns = next(z for z in v.Z["nowy_swiat"] if z["komorka"] == "K" and z["ram"] == ram); q = next((z for z in v.Z["samokalibracja"] if z["t"] >= ns["t"]), None); sp = [z for z in v.Z["spojrzenie"] if ns["t"] <= z["t"] <= q["t"]]
        pm = float(np.linalg.norm(q["prawda"]["przes_mm"])); b = ("Ktoś przestawił kamerę. Robot o tym nie wie.", "Patrzy na własną końcówkę w 10 pozycjach i porównuje z dzieciństwem.", f"Prawda, tylko dla widza: kamera przesunięta o {pl(pm)} mm i obrócona.")
        yield from s.odcinek(v, sp[0]["t"], q["t"], sek_tempo, tytul, od=ns["t"], baner=b)
        x = s.ekran(v, q["t"], tytul, 0, s.hud(v, q["t"], ns["t"]), ns["t"], baner=("Robot wykrył błąd własnych oczu i go poprawił" if (q["mapa_mm"] or 0) > 1 else "Robot nie wykrył wyraźnego błędu oczu", f"Zmierzył, że jego mapa stołu jest przesunięta o {pl(q['mapa_mm'])} mm." if q["mapa_mm"] else "Nie udało się zmierzyć przesunięcia.", "Kosztowało to 10 ruchów z budżetu. Nie dotknął przy tym klocka."))
        for _ in range(4 * FPS):
            s.i += 1; yield x


def teksty():
    f = Path("logs/NOC/film_teksty.json"); return json.loads(f.read_text()) if f.exists() else {}


def glowny(F):
    t = teksty(); Z = F.zy; T = Z.T["polecenie"]; s0 = Z.Z["spojrzenie"][0]["t"]
    yield "Tytuł", karta("Robot, który uczy się sam", ["1000 własnych interakcji. Potem nowe zadania, bez dotrenowywania.", "", "Symulacja MuJoCo, ramię SO-ARM100, jeden robot, jedno życie."], 6, "Film zmontowany automatycznie z zapisanych stanów symulacji. Żaden ruch nie jest inscenizowany.")
    yield "Co wie na początku", karta("Co robot dostaje od nas", [("budowę własnego ramienia", "i kalibrację kamery z montażu"), ("sposób szukania klocka", "w dzieciństwie: po barwie i kształcie"), ("algorytm planowania", "i algorytm tworzenia zmiennych"), ("opis zadania", "cel i strefy zakazane, jako współrzędne"), "", "Nie dostaje: praw ruchu klocka, nachylenia stołu, siły napędu ani położenia klocka."], 9)
    yield "Pierwsze spojrzenia", F.odcinek(Z, s0, T[0] - 1.3, 3, "Początek: robot patrzy na własną rękę", zycie=True)
    yield "Pierwsze ruchy", F.odcinek(Z, T[0] - 1.3, T[3] - 1.3, 1, "Pierwsze pchnięcia: losowe, bez wiedzy", zycie=True)
    yield "Dzieciństwo", F.dziecinstwo(100)
    yield "Znaczenie zmiennej", F.znaczenie(8)
    yield "Etapy: obrót", F.etapy("obrot", 9)
    yield "Etapy: przejście", F.etapy("przejscie", 9)
    yield "Etapy: przeszkoda", F.etapy("przeszkoda", 9)
    yield "Statystyka etapów", F.statystyka(9)
    yield "Nowe oczy", karta("Od tej chwili patrzy własna sieć", ["Nauczyła się widzieć z ok. 1500 własnych zdjęć z dzieciństwa.", "Jej nauczycielem był program, który szukał klocka po barwie.", "Teraz program jest wyłączony. Wagi robota są zamrożone.", "", "Przed każdym zadaniem: 5 próbnych pchnięć w nowym świecie."], 7, "Geometria nadal mierzy klocek, który wskaże sieć. Jej wzory pochodzą od nas.")
    yield "Nowy świat 1", F.proby(F.za, "D", "V3", 0, "Nowy świat 1")
    yield "Nowy świat 2", F.proby(F.za, "D", "V3", 1, "Nowy świat 2", dl=5, pierwszy=False)
    yield "Nowy wygląd", F.proby(F.za, "N", "V3", 0, "Inne światło, barwy i kształt", dl=7)
    yield "Nowy wygląd 2", F.proby(F.za, "N", "V3", 1, "Inne światło, barwy i kształt", dl=4, pierwszy=False)
    yield "Samokalibracja", F.kalibracja("V3", 2, "Przestawiona kamera")
    yield "Po samokalibracji", F.proby(F.za, "K", "V3", 0, "Przestawiona kamera, po samokalibracji", dl=5, pierwszy=False)
    yield "Wyniki", karta(t.get("wynik_tytul", "Jak często to się udaje?"), [tuple(q) if isinstance(q, list) else q for q in t.get("wynik", ["[brak danych]"])], 12, t.get("wynik_pod"))
    yield "Ograniczenia", karta("Czego ten film nie pokazuje", t.get("ograniczenia", ["[brak danych]"]), 10, "Ruch do zdjęcia jest rekonstrukcją. Przyspieszenia są podane na ekranie. Pokazaliśmy wszystkie próby z wybranych z góry światów.")


def krotki(F):
    t = teksty(); Z = F.zy; T = Z.T["polecenie"]
    yield "Tytuł", karta("Robot, który uczy się sam", ["1000 własnych interakcji w symulacji. Potem nowe zadania."], 3)
    yield "Pierwsze ruchy", F.odcinek(Z, T[0] - 1.2, T[1] - 1.2, 1, "Pierwsze pchnięcie: losowe", zycie=True)
    yield "Dzieciństwo", F.dziecinstwo(300, False)
    yield "Etapy", F.etapy("obrot", 6)
    yield "Zadanie 1", F.proby(F.za, "D", "V3", 0, "Nowy świat", dl=4, pierwszy=False, zad="obrot")
    yield "Zadanie 2", F.proby(F.za, "D", "V3", 0, "Nowy świat", dl=5, pierwszy=False, zad="przejscie")
    yield "Wyniki", karta(t.get("wynik_tytul", "Jak często to się udaje?"), [tuple(q) if isinstance(q, list) else q for q in t.get("wynik", ["[brak danych]"])], 7, t.get("wynik_pod"))


def dziecinstwo(F):
    yield "Dzieciństwo", F.dziecinstwo(30, False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("co", choices=["glowny", "krotki", "dziecinstwo"]); ap.add_argument("--seed", type=int, default=540); ap.add_argument("--wyj", default="to_human/film"); ap.add_argument("--co-ile", dest="n", type=int, default=1); ap.add_argument("--klatki"); a = ap.parse_args()
    F, R, n = Film(f"logs/DEMO/{a.seed}", a.n), [], 0; Path(a.wyj).mkdir(parents=True, exist_ok=True); plik = Path(a.wyj) / f"{a.co}{'_podglad' if a.n > 1 else ''}.mp4"
    with Mp4(plik) as f:
        for nazwa, kl in globals()[a.co](F):
            R.append(dict(rozdzial=nazwa, start_s=round(n / FPS, 2))); pier = True
            for x in kl:
                n += 1
                if x is None or (a.n > 1 and n % a.n and not pier):
                    continue
                pier = False; f.klatka(x)
                if a.klatki and (n % int(a.klatki) == 0):
                    cv2.imwrite(str(Path(a.wyj) / f"k_{a.co}_{n:05d}.jpg"), cv2.resize(x, (960, 540), interpolation=cv2.INTER_AREA)[..., ::-1])
            print(f"{nazwa}: do {n / FPS:.1f} s", flush=True)
    (Path(a.wyj) / f"{a.co}_rozdzialy.json").write_text(json.dumps(dict(rozdzialy=R, dlugosc_s=n / FPS), ensure_ascii=False, indent=1)); print(plik, f"{n / FPS:.1f} s, {plik.stat().st_size / 1e6:.1f} MB")
