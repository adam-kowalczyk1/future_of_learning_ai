"""R4b (tylko symulacja): wspólna biblioteka „co przewiduje hipoteza” i „jak duża naprawa” — ta sama dla BAYES, IDENT i wariantów H.

Hipoteza o świecie i zestaw napraw robota mają te same parametry (Teta). Biblioteka korzysta tylko z tego, co robot ma:
własna kinematyka (nominalna), zamrożony model skutku pchnięcia sprzed zmiany, wspólny plik przyczyn, kalibracja z ziaren 90–91
(uchyb nominalny serw przy znacznikach, czas dojścia, szumy). Nie czyta ukrytych pól świata.
"""
import importlib.util
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.sim import pchanie as P  # noqa: E402
from src.sim import pchanie_ukryte as U  # noqa: E402

_spec = importlib.util.spec_from_file_location("E9", Path(__file__).with_name("E9.py"))
E9 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E9)

NZ = len(U.ZNACZNIKI)


@dataclass(frozen=True)
class Teta:
    a: tuple = (1.0, 1.0, 1.0)  # skala skutku pchnięcia: wzdłuż, w poprzek, obrót (tarcie)
    przes: tuple = (0.0, 0.0)  # przesunięcie obrazu kamery [m]
    obrot: float = 0.0  # obrót obrazu wokół środka stołu [rad]
    droga: float = 1.0  # część zadanej drogi stawów, którą wykonuje napęd
    opozn: float = 0.0  # opóźnienie poleceń [kroki symulacji]


NOMINALNA = Teta()


def _wiel(xy):
    x, y = xy[:, 0], xy[:, 1] - U.SRODEK[1]
    return np.c_[np.ones(len(xy)), x, y, x * x, x * y, y * y]


@dataclass
class Kalibracja:
    """Z ruchów-pytań w świecie nominalnym (ziarna 90–91): uchyb serw i czas dojścia przy znacznikach, szumy pomiarów."""
    e0: np.ndarray = None  # (NZ, 2) końcówka widziana − zadana [m]
    t0: np.ndarray = None  # (NZ,) czas dojścia [s]
    s_zn: float = 0.002  # szum różnicy przy znaczniku [m]
    s_t: float = U.SIGMA_T  # szum czasu dojścia [s]
    s_p: tuple = (0.006, 0.006, 0.12)  # błąd modelu skutku pchnięcia: wzdłuż, w poprzek [m], obrót [rad]
    mapa: np.ndarray = None  # (6, 2) uchyb serw na wysokości sprawdzenia po sukcesie: wielomian 2. stopnia w (x, y)

    def __post_init__(s):
        s.e0 = np.zeros((NZ, 2)) if s.e0 is None else np.asarray(s.e0, float)
        s.t0 = np.zeros(NZ) if s.t0 is None else np.asarray(s.t0, float)
        s.mapa = np.zeros((6, 2)) if s.mapa is None else np.asarray(s.mapa, float)

    def uchyb(s, xy):
        """Uchyb serw (końcówka minus polecenie) w punkcie stołu na wysokości sprawdzenia po sukcesie."""
        return _wiel(np.atleast_2d(xy)) @ s.mapa


class Biblioteka:
    def __init__(s, w, przew, sym, kal=None):
        """w: świat (używana tylko nominalna kinematyka robota), przew(st, phi, sk, d) → skutek pchnięcia według modelu sprzed zmiany."""
        s.w, s.przew, s.sym, s.kal = w, przew, sym, kal or Kalibracja()
        s.dt = w.m.opt.timestep

    # ---------- co przewiduje hipoteza ----------
    def koncowka(s, p, g=1.0):
        """Gdzie trafi końcówka, gdy robot zada punkt p (x, y, z), a stawy wykonają część g drogi od pozycji home."""
        q, dd = P.Pchanie.ik(s.w, np.asarray(p, float), P.HOME)[0], s.w._ik
        dd.qpos[:6] = q
        dd.qpos[:5] = np.clip(P.HOME[:5] + g * (q[:5] - P.HOME[:5]), s.w.m.jnt_range[:5, 0], s.w.m.jnt_range[:5, 1])
        mujoco.mj_kinematics(s.w.m, dd)
        return s.w._tip(dd).copy()

    def znacznik(s, th, i, skala=1.0):
        """Dotknięcie znacznika i (albo ruch bez klocka do niego): kontakt, końcówka widziana − zadana [m], czas dojścia [s]."""
        z, g = U.ZNACZNIKI[i], th.droga * skala
        tip = np.r_[z, P.Z_PUSH] if g == 1.0 else s.koncowka(np.r_[z, P.Z_PUSH], g)
        xy = tip[:2] + s.kal.e0[i]
        return (bool(np.linalg.norm(xy - z) < U.R_STYKU), U.obraz(xy, np.asarray(th.przes), th.obrot) - z,
                float(s.kal.t0[i] + th.opozn * s.dt))

    def pchniecie(s, th, obs, phi, sk, d, uzyte=None, skala=1.0):
        """Stan klocka WIDZIANY przez kamerę po pchnięciu (phi, sk, d) zadanym względem stanu `uzyte` (na nim robot oparł polecenie;
        domyślnie surowy obraz `obs`). Według hipotezy: klocek leży tam, skąd kamera by go tak pokazała, a końcówka jedzie tam,
        dokąd doprowadzi ją napęd; skutek = model sprzed zmiany dla tego, jak pchnięcie NAPRAWDĘ trafia w klocek, razy skala tarcia."""
        obs = np.asarray(obs, float)
        A, B = P.punkty_pchniecia(obs if uzyte is None else np.asarray(uzyte, float), phi, sk, d)
        g, pz, ob = th.droga * skala, np.asarray(th.przes), th.obrot
        if g != 1.0:
            A, B = (s.koncowka(np.r_[p, P.Z_PUSH], g)[:2] for p in (A, B))
        st = np.r_[U.obraz_odwr(obs[:2], pz, ob), obs[2] - ob]
        u = (B - A) / np.linalg.norm(B - A)
        n = np.array([-u[1], u[0]])
        phi1, sk1, d1 = np.arctan2(u[1], u[0]) - st[2], float((A - st[:2]) @ n), float((B - st[:2]) @ u + P.OFF)
        # ponytail: „pchnięcie mija klocek” oceniane po samym odsunięciu bocznym; pełna geometria styku, gdy model zacznie się tu mylić
        if d1 <= 0 or abs(sk1) > max(s.w.k.half[:2]) + 0.005:
            out = np.zeros(3)
        else:
            out = np.asarray(th.a) * np.asarray(s.przew(st, np.array([phi1]), np.array([sk1]), np.array([d1])))[0]
        po = E9.nastepny(st, phi1, out)
        return np.r_[U.obraz(po[:2], pz, ob), po[2] + ob]

    def blad_pchniecia(s, th, p):
        """Zmierzony minus przewidziany skutek pchnięcia p (słownik: obs, phi, sk, d, uzyte, skala, po) w układzie pchnięcia."""
        pr = s.pchniecie(th, p["obs"], p["phi"], p["sk"], p["d"], p.get("uzyte"), p.get("skala", 1.0))
        return E9.skutek(np.asarray(p["obs"], float), np.asarray(p["po"], float), p["phi"], s.sym) - E9.skutek(np.asarray(p["obs"], float), pr, p["phi"], s.sym)

    def dotyk(s, th, obs, uzyte=None, skala=1.0):
        """Sprawdzenie po sukcesie: dla czterech punktów dotyku zapas [m], z jakim końcówka trafia w prawdziwy klocek (ujemny = obok).
        Robot celuje w punkty względem stanu `uzyte` (domyślnie surowy obraz) i odejmuje znany uchyb serw."""
        obs = np.asarray(obs, float)
        u = obs if uzyte is None else np.asarray(uzyte, float)
        c, si, g, h = np.cos(u[2]), np.sin(u[2]), th.droga * skala, s.w.k.half
        st = np.r_[U.obraz_odwr(obs[:2], np.asarray(th.przes), th.obrot), obs[2] - th.obrot]
        ct, st_, z = np.cos(st[2]), np.sin(st[2]), 2 * h[2] + U.NAD_KLOCKIEM
        out = []
        for p in U.punkty_dotyku(s.w.k):
            cel = u[:2] + np.array([[c, -si], [si, c]]) @ p
            tip = cel if g == 1.0 else s.koncowka(np.r_[cel, z], g)[:2]
            lok = np.array([[ct, st_], [-st_, ct]]) @ (tip - st[:2])
            out.append(min(h[0] - abs(lok[0]), h[1] - abs(lok[1])))
        return np.array(out)

    # ---------- jak duża naprawa ----------
    def dopasuj_kamere(s, zn):
        """Przesunięcie i obrót obrazu z pomiarów przy znacznikach (słowniki: i, roznica). Jeden znacznik: samo przesunięcie."""
        I = sorted({m["i"] for m in zn})
        dl = np.array([np.mean([m["roznica"] for m in zn if m["i"] == i], 0) - s.kal.e0[i] for i in I])
        if len(I) < 2:
            return tuple(dl[0]), 0.0
        r = U.ZNACZNIKI[I] - U.SRODEK  # widziane − zadane ≈ przes + obrót · J(z − środek)
        Am = np.concatenate([np.c_[np.ones(len(I)), np.zeros(len(I)), -r[:, 1]], np.c_[np.zeros(len(I)), np.ones(len(I)), r[:, 0]]])
        x = np.linalg.lstsq(Am, np.r_[dl[:, 0], dl[:, 1]], rcond=None)[0]
        return (float(x[0]), float(x[1])), float(x[2])

    def dopasuj_naped(s, zn, siatka=np.linspace(0.85, 1.05, 41)):
        """Część drogi wykonywana przez napęd: najlepiej tłumaczy różnice przy znacznikach (słowniki: i, roznica, skala)."""
        blad = [sum(float(((s.znacznik(Teta(droga=g), m["i"], m.get("skala", 1.0))[1] - m["roznica"]) ** 2).sum()) for m in zn) for g in siatka]
        return float(siatka[int(np.argmin(blad))])

    def dopasuj_tarcie(s, pch, th=NOMINALNA):
        """Skale skutku pchnięcia (wzdłuż, w poprzek, obrót): najmniejsze kwadraty z przyciąganiem do 1 siłą szumu modelu."""
        th1, sp = replace(th, a=(1.0, 1.0, 1.0)), np.asarray(s.kal.s_p)
        z = np.array([E9.skutek(np.asarray(p["obs"], float), np.asarray(p["po"], float), p["phi"], s.sym) for p in pch])
        m = np.array([E9.skutek(np.asarray(p["obs"], float), s.pchniecie(th1, p["obs"], p["phi"], p["sk"], p["d"], p.get("uzyte"), p.get("skala", 1.0)), p["phi"], s.sym) for p in pch])
        return tuple(np.clip(((m * z).sum(0) + sp ** 2) / ((m * m).sum(0) + sp ** 2), 0.3, 3.0))

    SKALE = np.array([0.3, 0.3, 0.3, 0.005, 0.005, np.radians(3.0), 0.05])  # najmniejsza odmiana z pliku przyczyn: przesunięcie 5 mm, obrót 3°, droga 0,05; skale skutku 0,3

    @staticmethod
    def z_wektora(v, opozn=0.0):
        return Teta(a=tuple(v[:3]), przes=tuple(v[3:5]), obrot=float(v[5]), droga=float(v[6]), opozn=opozn)

    def dopasuj_wszystko(s, zn, pch, lam=1.0, iteracje=6):
        """Klasyczna identyfikacja: wszystkie parametry naraz (skale skutku, przesunięcie i obrót obrazu, droga stawów) z pomiarów przy
        znacznikach i z pchnięć, z przyciąganiem do wartości nominalnych siłą lam (metoda Gaussa–Newtona z tłumieniem, pochodne liczbowo)."""
        v0 = np.array([1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 1.0])
        sp, lo, hi = np.asarray(s.kal.s_p), np.array([0.3, 0.3, 0.3, -0.02, -0.02, -0.1, 0.85]), np.array([3.0, 3.0, 3.0, 0.02, 0.02, 0.1, 1.05])

        def reszty(v):
            th = s.z_wektora(v)
            r = [(s.znacznik(th, m["i"], m.get("skala", 1.0))[1] - m["roznica"]) / s.kal.s_zn for m in zn]
            r += [np.clip(s.blad_pchniecia(th, p) / sp, -3, 3) for p in pch]
            return np.concatenate(r + [np.sqrt(lam) * (v - v0) / s.SKALE])

        v = v0.copy()
        for _ in range(iteracje):
            r0 = reszty(v)
            J = np.stack([(reszty(v + e) - r0) / e[j] for j, e in enumerate(np.diag(1e-3 * s.SKALE))], 1)
            v = np.clip(v - np.linalg.solve(J.T @ J + 1e-6 * np.eye(7), J.T @ r0), lo, hi)
        s.reszta = float(np.sqrt((reszty(v)[:-7] ** 2).mean())) if len(zn) + len(pch) else 0.0  # średni kwadratowy błąd dopasowania w odchyleniach szumu
        return s.z_wektora(v, max(0.0, s.dopasuj_opoznienie([m for m in zn if "czas" in m]))), (v - v0) / s.SKALE

    def dopasuj_opoznienie(s, zn):
        """Opóźnienie w krokach symulacji ze średniego czasu dojścia (słowniki: i, czas)."""
        return float(np.mean([(m["czas"] - s.kal.t0[m["i"]]) / s.dt for m in zn])) if zn else 0.0

    # ---------- klasyczna diagnoza: rozkład po hipotezach ze wspólnego pliku ----------
    def hipotezy(s, skale=(0.5, 0.67, 0.8, 1.0, 1.25, 1.5, 2.0), kierunki=8, pary=False, mozliwe=None):
        """Lista (przyczyna, opis odmiany, Teta, waga a priori): każda przyczyna z pliku ma 1/4, podzieloną równo między odmiany.
        Tarcie: plik nie mówi, jak mnożnik tarcia zmienia skutek pchnięcia, więc odmiany to siatka skal skutku w poprzek i w obrocie
        (przesunięcie wzdłuż pchnięcia wyznacza końcówka, nie tarcie); skala 1 = zmiana tarcia niewidoczna w pojedynczym pchnięciu."""
        o, H, lista = U.opis()["przyczyny"], [], tuple(mozliwe or U.LISTA)  # mozliwe: dodatek z krótszą listą przyczyn (uczeń o niej wie)
        for p in lista:
            if p == "tarcie":
                odm = [(f"skala {a}", Teta(a=(1.0, a, a))) for a in skale]
            elif p == "kamera":
                odm = [(f"przes {v['przes_mm']} mm kier {k}", Teta(przes=tuple(1e-3 * v["przes_mm"] * np.array([np.cos(f), np.sin(f)])))) for v in o[p]["odmiany"] if "przes_mm" in v
                       for k, f in enumerate(np.arange(kierunki) * 2 * np.pi / kierunki)]
                odm += [(f"obrot {z * v['obrot_deg']:+} st", Teta(obrot=float(np.radians(z * v["obrot_deg"])))) for v in o[p]["odmiany"] if "obrot_deg" in v for z in (-1, 1)]
            elif p == "naped":
                odm = [(f"droga {v['droga']}", Teta(droga=v["droga"])) for v in o[p]["odmiany"]]
            else:
                odm = [(f"kroki {v['kroki']}", Teta(opozn=v["kroki"])) for v in o[p]["odmiany"]]
            # tarcie: połowa masy na „zmiana niewidoczna w pojedynczym pchnięciu” (skala 1), reszta równo; inne przyczyny: równo między odmiany
            wagi = [0.5 if t.a == (1.0, 1.0, 1.0) else 0.5 / (len(odm) - 1) for _, t in odm] if p == "tarcie" else [1.0 / len(odm)] * len(odm)
            H += [(p, n, t, q / len(lista)) for (n, t), q in zip(odm, wagi)]
        if pary:  # wersja trudniejsza: także dwie przyczyny naraz (tarcie + kamera); każda z 6 możliwości (4 pojedyncze, para, „żadna z listy”) po 1/6
            T, K = ([h for h in H if h[0] == p] for p in ("tarcie", "kamera"))
            H = [(p, n, t, q * 4 / 6) for p, n, t, q in H] + [("tarcie+kamera", f"{a[1]} + {b[1]}", replace(b[2], a=a[2].a), a[3] * 4 * b[3] * 4 / 6) for a in T for b in K]
        return H

    def przewidz(s, th, ruch, obs=None, skala=1.0):
        """Przewidywany wynik ruchu-pytania jako wektor z szumami (średnia, odchylenie). ruch: ("znacznik"|"pusty", i) albo
        ("lekkie"|"dlugie", phi). Kontakt wchodzi jako liczba 0/1 z szumem 0,15 (czujnik prawie pewny)."""
        if ruch[0] in ("znacznik", "pusty"):
            k, r, t = s.znacznik(th, ruch[1], skala)
            return (np.r_[r, float(k)], np.r_[s.kal.s_zn, s.kal.s_zn, 0.15]) if ruch[0] == "znacznik" else (np.r_[r, t], np.r_[s.kal.s_zn, s.kal.s_zn, s.kal.s_t])
        d = U.D_DLUGIE if ruch[0] == "dlugie" else U.D_LEKKIE
        return E9.skutek(np.asarray(obs, float), s.pchniecie(th, obs, ruch[1], 0.0, d, None, skala), ruch[1], s.sym), np.asarray(s.kal.s_p)

    def zysk_informacji(s, H, post, ruch, obs=None, skala=1.0):
        """Oczekiwany zysk informacji o hipotezie z ruchu (dolne oszacowanie dla mieszaniny rozkładów normalnych o wspólnym szumie)."""
        M = np.array([s.przewidz(t, ruch, obs, skala)[0] for _, _, t, _ in H])
        sg = s.przewidz(NOMINALNA, ruch, obs, skala)[1]
        D2 = (((M[:, None] - M[None]) / sg) ** 2).sum(-1)
        return float(-(post * np.log((post[None] * np.exp(-D2 / 8)).sum(1))).sum())


def wiarygodnosc(blad, sigma, obciecie=3.0):
    """Logarytm wiarygodności pomiaru o błędzie `blad` (szum normalny, błąd obcięty przy 3 odchyleniach — odporność na łatę szumu)."""
    return float(-0.5 * (np.clip(np.abs(np.asarray(blad) / sigma), 0, obciecie) ** 2).sum())


class Bayes:
    """Rozkład po hipotezach, aktualizowany po każdym pchnięciu i ruchu-pytaniu. Start epizodu: rozkład a priori z pliku (zero pamięci)."""

    def __init__(s, bib, zadna=None, mozliwe=None, pary=None):
        """zadna = c (wersja trudniejsza): dodatkowa możliwość „żadna z listy” o stałej wiarygodności jak przy błędzie c odchyleń w każdym
        wymiarze pomiaru — wygrywa, gdy żadna hipoteza z listy nie tłumaczy pomiarów lepiej niż ten próg."""
        s.b, s.zadna = bib, zadna
        s.pary = (zadna is not None) if pary is None else bool(pary)  # wersja (b): „żadna z listy” bez par przyczyn
        s.H = bib.hipotezy(pary=s.pary, mozliwe=mozliwe)
        s.reset()

    def reset(s):
        s.lp, s.lz = np.log([h[3] for h in s.H]), np.log(1 / 6 if s.pary else 1 / 4)  # bez par: 5 możliwości po 1/5 (hipotezy z listy sumują się do 1)

    def _z(s, wymiary):
        if s.zadna is not None:
            s.lz -= 0.5 * s.zadna ** 2 * wymiary

    @property
    def post(s):
        p = np.exp(s.lp - s.lp.max())
        return p / p.sum()

    def przyczyny(s):
        if s.zadna is None:
            return {p: float(sum(q for q, h in zip(s.post, s.H) if h[0] == p)) for p in U.LISTA}
        m = max(s.lp.max(), s.lz)
        w, z = np.exp(s.lp - m), np.exp(s.lz - m)
        return dict({p: float(sum(q for q, h in zip(w, s.H) if h[0] == p) / (w.sum() + z)) for p in U.LISTA + ("tarcie+kamera",)}, zadna=float(z / (w.sum() + z)))

    def po_ruchu(s, ruch, wynik, obs=None, skala=1.0):
        """wynik: wektor pomiaru w tym samym układzie co Biblioteka.przewidz."""
        for j, h in enumerate(s.H):
            m, sg = s.b.przewidz(h[2], ruch, obs, skala)
            s.lp[j] += wiarygodnosc(np.asarray(wynik) - m, sg)
        s._z(3)

    def po_pchnieciu(s, p):
        for j, h in enumerate(s.H):
            s.lp[j] += wiarygodnosc(s.b.blad_pchniecia(h[2], p), np.asarray(s.b.kal.s_p))
        s._z(3)

    def po_dotyku(s, obs, styki, uzyte=None, skala=1.0, sigma=0.002):
        """Sprawdzenie po sukcesie: styk w punkcie z prawdopodobieństwem zależnym od zapasu (szum kamery i reszta uchybu serw ok. 2 mm)."""
        from math import erf
        if s.zadna is not None:
            s.lz += np.log(0.5) * sum(k is not None for k in styki)
        for j, h in enumerate(s.H):
            for m, k in zip(s.b.dotyk(h[2], obs, uzyte, skala), styki):
                if k is not None:
                    p = min(0.98, max(0.02, 0.5 * (1 + erf(m / sigma / np.sqrt(2)))))
                    s.lp[j] += np.log(p if k else 1 - p)

    def najlepszy_ruch(s, obs, skala=1.0, phi=(0.0, np.pi / 2, np.pi, -np.pi / 2)):
        """Ruch-pytanie o największym oczekiwanym zysku informacji (pchnięcia tylko te, które mieszczą się w zasięgu)."""
        ruchy = [(r, i) for r in ("znacznik", "pusty") for i in range(NZ) if np.linalg.norm(U.ZNACZNIKI[i] - np.asarray(obs)[:2]) > 0.06]
        ruchy += [(r, f) for r, d in (("lekkie", U.D_LEKKIE), ("dlugie", U.D_DLUGIE)) for f in phi if s.b.w.mozna(obs, np.array([f]), np.array([0.0]), np.array([d]))[0]]
        z = [s.b.zysk_informacji(s.H, s.post, r, obs, skala) for r in ruchy]
        return ruchy[int(np.argmax(z))], float(max(z))


def pomiar(r):
    """Wynik ruchu-pytania ze świata (słownik) → wektor pomiaru jak w Biblioteka.przewidz."""
    return np.r_[r["roznica"], float(r["kontakt"])] if r["ruch"] == "znacznik" else np.r_[r["roznica"], r["czas"]]


def kalibruj(w, powt=1):
    """Kalibracja w świecie NOMINALNYM: uchyb serw i czas dojścia przy każdym znaczniku (powt dotknięć i ruchów bez klocka na znacznik)
    oraz mapa uchybu serw na wysokości sprawdzenia po sukcesie (siatka 5 × 4 punktów × powt). Zwraca Kalibracja i liczbę zużytych prób (koszt z góry)."""
    e, t, n = [[] for _ in range(NZ)], [[] for _ in range(NZ)], w.proby
    for i in range(NZ):
        for _ in range(powt):
            w.reset(np.r_[2 * U.SRODEK - U.ZNACZNIKI[i], 0.0])  # klocek po przeciwnej stronie środka stołu
            a, b = w.pytanie_znacznik(ktory=i), w.pytanie_pusty(ktory=i)
            assert a["i"] == i and b["i"] == i and a["wykonane"] and b["wykonane"]
            e[i] += [a["roznica"], b["roznica"]]
            t[i].append(b["czas"])
    pkt, roz, z = [], [], 2 * w.k.half[2] + U.NAD_KLOCKIEM
    for x in np.linspace(-0.10, 0.10, 5):
        for y in np.linspace(-0.24, -0.15, 4):
            for _ in range(powt):
                w.reset(np.array([-0.10 if x > 0 else 0.10, -0.15 if y < -0.195 else -0.24, 0.0]))  # klocek w przeciwnym rogu
                r = w.ruch_do_punktu((x, y), z)
                if r["wykonane"]:
                    pkt.append([x, y]); roz.append(r["roznica"])
    mapa = np.linalg.lstsq(_wiel(np.array(pkt)), np.array(roz), rcond=None)[0]
    E, T = np.array(e), np.array(t)
    return Kalibracja(e0=E.mean(1), t0=T.mean(1), s_zn=max(0.002, float(E.std(1).mean())), s_t=max(U.SIGMA_T, float(T.std(1).mean())), mapa=mapa), w.proby - n
