"""R4b (tylko symulacja): ukryta przyczyna zmiany przy pchaniu klocka — diagnoza klasyczna i dialog z hipotezami wobec uczniów bez diagnozy.

Po zmianie zaszła jedna z czterech przyczyn (scripts/R4b_przyczyny.json); robot nie wie która. Budżet: 60 prawdziwych prób na epizod;
próbą jest pchnięcie do celu roboczego, ruch-pytanie albo sprawdzenie po sukcesie. Cztery epizody na ziarno (każda przyczyna raz,
kolejność i odmiany losowane przed startem), ZERO pamięci między epizodami: uczeń i światy tworzone od nowa, losowania zależą tylko
od ziarna i przyczyny.
  A_KOREKTA  reguła ręczna + korekta o ostatni błąd (bez modelu, bez diagnozy)
  C_PIEC     pięć sieci, ćwiczenia po rozbieżności, douczanie po zmianie (jak w R4; bez diagnozy)
  BAYES      rozkład po przyczynach ze wspólnego pliku; po porażce ruch-pytanie o największym zysku informacji; naprawa przy pewności
  IDENT      po porażce stały zestaw ruchów-pytań, potem dopasowanie wszystkich parametrów naraz; naprawa = dopasowane parametry
Uczniowie z modelem językowym (H i kontrole) — w scripts/R4b_h.py.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.sim import pchanie_ukryte as U  # noqa: E402
from src.sim.pchanie import STOL, w_prostokacie  # noqa: E402


def _modul(nazwa):
    spec = importlib.util.spec_from_file_location(nazwa, Path(__file__).with_name(f"{nazwa}.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R4, L = _modul("R4"), _modul("R4b_lib")
E9 = R4.E9
OUT = Path("logs/R4b")
BUDZET, OCENY, N_CELOW, KRYT = 60, (0, 5, 10, 15, 20, 30, 40, 60), 30, (5.0, 5.0)
PORAZKA_PO, MAX_PYTAN = 5, 8  # porażka = cel roboczy nieosiągnięty w tylu pchnięciach (IDENT, H); najwyżej tyle pytań z rzędu
UCZNIOWIE = ("A_KOREKTA", "C_PIEC", "BAYES", "IDENT")
DODATKOWI = {}  # uczniowie z modelem językowym: nazwa → fabryka(w, stos, rng, bib, kal, kontekst, **ustawienia); wypełnia scripts/R4b_h.py
NR = {p: i for i, p in enumerate(U.LISTA + ("stol", "brak", "tarcie+kamera", "srodek", "rozmiar", "masa"))}


def losuj_epizody_trudne(seed):
    """Wersja trudniejsza: na ziarno 4 epizody w losowej kolejności — dwa z dwiema przyczynami naraz (tarcie ×0,5 i ×2, każde z losową odmianą
    błędu kamery), jeden z przyczyną SPOZA listy (stół pochylony o 10°, losowa oś i znak) i jeden z jedną przyczyną z listy (losową)."""
    rng = np.random.default_rng([seed, 777])
    kam = lambda: [x for x in U.losuj_epizody(int(rng.integers(1 << 30))) if x["przyczyna"] == "kamera"][0]
    ep = [dict(przyczyna="tarcie+kamera", skladowe=[dict(przyczyna="tarcie", mnoznik=m), kam()]) for m in (0.5, 2.0)]
    ep.append(dict(przyczyna="stol", deg=float(10 * rng.choice([-1, 1])), os=str(rng.choice(["x", "y"]))))
    ep.append(U.losuj_epizody(int(rng.integers(1 << 30)))[0])
    return [ep[i] for i in rng.permutation(4)]


def cele(body, seed, n=N_CELOW):
    """Stałe cele testowe (stan startowy, cel) dla ziarna: losowane raz, identyczne dla wszystkich uczniów i epizodów."""
    f = OUT / f"cele_{body}_s{seed}_n{n}.npy"
    if not f.exists():
        rng = np.random.default_rng(52_000 + seed)
        los = lambda m: [rng.uniform(STOL[0] + m, STOL[1] - m), rng.uniform(STOL[2] + m, STOL[3] - m), rng.uniform(-np.pi, np.pi)]
        OUT.mkdir(parents=True, exist_ok=True)
        R4._zapisz(f, lambda p: np.save(p, np.array([los(0.02) + los(0.03) for _ in range(n)])))
    a = np.load(f)
    return [(r[:3], r[3:]) for r in a], hashlib.sha1(a.tobytes()).hexdigest()[:12]


class Korekta(R4.Korekta):
    """Korekta z R4 plus trzecia postać: średnia z 3 ostatnich błędów."""

    def reset(s):
        super().reset()
        s.hist = []

    def po(s, st, phi, sk, d, po):
        super().po(st, phi, sk, d, po)
        if s.forma == "srednia3":
            s.hist = (s.hist + [s.e])[-3:]
            s.e = np.mean(s.hist, 0)


class Stos:
    """Sterowanie z warstwą napraw: poprawka obrazu kamery, skala poleceń stawów, skala przewidywanego skutku pchnięcia."""

    def __init__(s, przew, sym, po=None):
        s.przew0, s.sym, s.po, s.n, s.tempo = przew, sym, po, L.NOMINALNA, 1.0

    def widz(s, obs):
        return np.r_[U.obraz_odwr(obs[:2], np.asarray(s.n.przes), s.n.obrot), obs[2] - s.n.obrot]

    def przew(s, st, phi, sk, d):
        return np.asarray(s.n.a) * np.asarray(s.przew0(st, phi, sk, d))

    @property
    def skala(s):
        return 1.0 / s.n.droga

    def wybierz(s, w, st, cel, rng):
        """Pchnięcie o najmniejszym przewidywanym błędzie względem celu: (phi, sk, d, przewidywany stan po) albo None."""
        c = E9.kandydaci(w, st, rng)
        if c is None:
            return None
        nxt = E9.nastepny(st, c[0], s.przew(st, *c))
        p, a = E9.koszt(nxt, cel, s.sym)
        i = int(np.argmin(p + a))
        return float(c[0][i]), float(c[1][i]), float(c[2][i]), nxt[i]


def ocen(stos, we, zad, rng, przesun=0.0):
    """PRAWDZIWY sukces (sędzia z prawdziwego stanu) na celach testowych; robot steruje przez własną kamerę i bieżące naprawy.
    przesun > 0: cele przesunięte o tyle metrów w losowym kierunku (odporność)."""
    we.skala_polecen, we.tempo, wyn, sym = stos.skala, stos.tempo, [], stos.sym
    for st0, cel in zad:
        if przesun:
            f = rng.uniform(-np.pi, np.pi)
            cel = cel + przesun * np.array([np.cos(f), np.sin(f), 0.0])
        we.reset(st0)
        n = 0
        while True:
            st = stos.widz(we.obs())
            if E9.blisko(*E9.koszt(st, cel, sym), KRYT) or n == E9.MAX_NA_CEL:
                break
            wyb = stos.wybierz(we, st, cel, rng)
            if wyb is None:
                break
            n += 1
            r = we.pchnij(*wyb[:3], przed=st)
            if r["poza"]:
                break
            if stos.po is not None and r["wykonane"]:
                stos.po(st, *wyb[:3], stos.widz(r["po"]))
        p, a = E9.koszt(we.stan(), cel, sym)
        wyn.append((bool(E9.blisko(p, a, KRYT) and we.lezy()), bool(E9.blisko(*E9.koszt(stos.widz(we.obs()), cel, sym), KRYT)), n))
    w = np.array(wyn, float)
    return dict(sukces=float(w[:, 0].mean()), sukces_wg_kamery=float(w[:, 1].mean()), falszywe_sukcesy=float(((w[:, 1] == 1) & (w[:, 0] == 0)).mean()), pchniec_na_cel=float(w[:, 2].mean()))


# ---------------------------------------------------------------- uczniowie
class Uczen:
    """Wspólna część: cele robocze, pchnięcie do celu, reguła pytań po sukcesie, dziennik. Jedna instancja = jeden epizod."""
    diagnozuje, po_sukcesie = False, False

    def __init__(s, w, stos, rng, kal=None):
        s.w, s.stos, s.rng, s.kal, s.sym = w, stos, rng, kal, stos.sym
        s.cel, s.n_cel, s.sukcesy, s.sprawdz, s.t = None, 0, 0, False, 0
        s.deklaracja, s.naprawy, s.pch, s.zn = None, [], [], []
        s.licz = dict(pchniecia=0, pytania=0, sprawdzenia=0, sukcesy=0, porazki=0, falszywe_sukcesy=0, falszywe_zlapane=0)

    def nowy_cel(s):
        m = 0.03
        s.cel, s.n_cel = np.array([s.rng.uniform(STOL[0] + m, STOL[1] - m), s.rng.uniform(STOL[2] + m, STOL[3] - m), s.rng.uniform(-np.pi, np.pi)]), 0

    def krok(s):
        """Jedna prawdziwa próba. Zwraca wpis do dziennika."""
        return s.pchnij_do_celu()

    def pchnij_do_celu(s):
        w, surowe = s.w, s.w.obs()
        st = s.stos.widz(surowe)
        if s.cel is None:
            s.nowy_cel()
        wyb = s.stos.wybierz(w, st, s.cel, s.rng)
        if wyb is None:
            w.reset()
            s.cel = None
            return dict(typ="brak_ruchu")
        phi, sk, d, nxt = wyb
        r = w.pchnij(phi, sk, d, przed=st)
        s.n_cel += 1
        s.licz["pchniecia"] += 1
        wpis = dict(typ="pchniecie", wykonane=bool(r["wykonane"]), poza=bool(r["poza"]), polecenie=[round(phi, 4), round(sk, 4), round(d, 4)])
        if r["wykonane"]:
            po = s.stos.widz(r["po"])
            zm, prz = E9.skutek(st, po, phi, s.sym), E9.skutek(st, nxt, phi, s.sym)
            e = zm - prz
            wpis.update(blad_mm=float(1e3 * np.hypot(e[0], e[1])), blad_deg=float(np.degrees(abs(e[2]))), przewidziany=np.round(prz, 4).tolist(), zmierzony=np.round(zm, 4).tolist())
            s.po_pchnieciu(dict(obs=surowe, phi=phi, sk=sk, d=d, uzyte=st, skala=s.stos.skala, po=np.asarray(r["po"], float)), st, po)
        if r["poza"]:
            w.reset()
            s.cel = None
            return wpis
        if not r["wykonane"]:
            return wpis
        p, a = E9.koszt(po, s.cel, s.sym)
        if E9.blisko(p, a, KRYT):
            prawda = bool(E9.blisko(*E9.koszt(w.stan(), s.cel, s.sym), KRYT))
            s.sukcesy += 1
            s.licz["sukcesy"] += 1
            s.licz["falszywe_sukcesy"] += not prawda
            zask = not E9.blisko(*E9.koszt(nxt, s.cel, s.sym), KRYT)  # model przewidywał porażkę
            ledwo = p > 0.8 * KRYT[0] or a > 0.8 * KRYT[1]
            s.ost_sukces = dict(falszywy=not prawda, cel=s.cel.copy())
            if s.po_sukcesie and (zask or ledwo or s.sukcesy % 5 == 0):
                s.sprawdz = True
            wpis.update(wynik="sukces", prawdziwy=prawda, zaskoczenie=bool(zask), ledwo=bool(ledwo))
            s.cel = None
        elif s.n_cel >= E9.MAX_NA_CEL or (s.diagnozuje and s.n_cel == s.porazka_po):
            wpis["wynik"] = "porazka"
            s.licz["porazki"] += 1
            s.po_porazce()
            if s.n_cel >= E9.MAX_NA_CEL:
                s.cel = None
        return wpis

    def po_pchnieciu(s, p, st, po):
        s.pch.append(p)
        if s.stos.po is not None:
            s.stos.po(st, p["phi"], p["sk"], p["d"], po)

    def po_porazce(s):
        pass

    def stan_dziennika(s):
        return {}

    def koniec(s):
        """Deklaracja końcowa: najlepsze rozpoznanie ucznia po ostatniej próbie (bez zmiany napraw). Uczniowie bez diagnozy: None."""
        return None


class AKorekta(Uczen):
    pass


class CPiec(Uczen):
    """Jak C_PIEC w R4: pchnięcia ćwiczebne wybierane po rozbieżności pięciu sieci (reguła D z E9), douczanie co 5 pchnięć."""

    def __init__(s, w, stos, rng, M, f, kroki_ad, kal=None):
        super().__init__(w, stos, rng, kal)
        s.M, s.f, s.kroki_ad, s.n_ucz = M, f, kroki_ad, 0
        M.od, M.pom_po = len(M.X), False
        s.bledy, s.bramka = [[] for _ in range(E9.K_REG)], np.zeros(E9.K_REG, int)

    def krok(s):
        w, M, sym, t = s.w, s.M, s.sym, s.t
        st = w.obs()
        c = E9.kandydaci(w, st, s.rng)
        wpis = dict(typ="brak_ruchu")
        if c is None:
            w.reset()
        else:
            phi, sk, d = c
            i = 0
            if s.rng.random() >= 0.25:
                mu, Un, V = M(E9.cechy(st, phi, sk, d, sym))
                nxt = E9.nastepny(st, phi, mu)
                ok = w_prostokacie(nxt[:, :2], STOL, 0.03) & (s.bramka[E9.rejon(nxt, sym)] <= t)
                i = int(np.argmax(np.where(ok, Un - V, -np.inf) if ok.any() else Un - V))
            r = w.pchnij(phi[i], sk[i], d[i], przed=st)
            s.licz["pchniecia"] += 1
            wpis = dict(typ="pchniecie", wykonane=bool(r["wykonane"]), poza=bool(r["poza"]))
            if r["wykonane"]:
                x, y = E9.cechy(st, phi[i], sk[i], d[i], sym), E9.skutek(st, r["po"], phi[i], sym)
                mu, Un, V = M(x)
                e, reg0 = mu[0] - y, int(E9.rejon(st, sym))
                s.bledy[reg0].append(float(np.linalg.norm(e / E9.SK)))
                if len(s.bledy[reg0]) >= 10 and np.mean(s.bledy[reg0][-5:]) >= np.mean(s.bledy[reg0][-10:-5]):
                    s.bramka[reg0] = t + 50
                M.dodaj(x, y)
                wpis.update(blad_mm=float(1e3 * np.hypot(e[0], e[1])), blad_deg=float(np.degrees(abs(e[2]))), U=float(Un[0]), V=float(V[0]), polecenie=[round(float(phi[i]), 4), round(float(sk[i]), 4), round(float(d[i]), 4)],
                            przewidziany=np.round(mu[0], 4).tolist(), zmierzony=np.round(y, 4).tolist())
                if r["poza"]:
                    w.reset()
        if (t + 1) % R4.CO_UCZ == 0 and len(M.X) > M.od:
            M.ucz_mix(s.kroki_ad, s.f)
            s.n_ucz += s.kroki_ad
        return wpis


class Diagnosta(Uczen):
    """Wspólne dla BAYES, IDENT i H: ruchy-pytania, sprawdzenie po sukcesie, naprawy liczone wspólną biblioteką."""
    diagnozuje, po_sukcesie, porazka_po = True, True, PORAZKA_PO

    def __init__(s, w, stos, rng, bib, kal=None):
        super().__init__(w, stos, rng, kal)
        s.bib, s.tryb_pytan, s.seria = bib, False, 0

    def po_porazce(s):
        s.tryb_pytan, s.seria = True, 0

    def zadaj(s, ruch):
        """Ruch-pytanie: ("znacznik"|"pusty", i) albo ("lekkie"|"dlugie", phi). Liczy się jako prawdziwa próba."""
        w, obs = s.w, s.w.obs()
        s.licz["pytania"] += 1
        s.seria += 1
        if ruch[0] in ("znacznik", "pusty"):
            r = (w.pytanie_znacznik if ruch[0] == "znacznik" else w.pytanie_pusty)(klocek_obs=obs, ktory=ruch[1])
            if not r["wykonane"]:
                return dict(typ="pytanie", ruch=ruch[0], wykonane=False)
            m = dict(i=r["i"], roznica=np.asarray(r["roznica"]), skala=s.stos.skala, ruch=r["ruch"])
            if "czas" in r:
                m["czas"] = r["czas"]
            if "kontakt" in r:
                m["kontakt"] = r["kontakt"]
            s.zn.append(m)
            s.po_pytaniu((r["ruch"], r["i"]), L.pomiar(r), None)
            return dict(typ="pytanie", ruch=r["ruch"], i=r["i"], roznica_mm=(1e3 * m["roznica"]).round(2).tolist(), kontakt=r.get("kontakt"), czas_ms=None if "czas" not in r else round(1e3 * r["czas"], 1))
        r = w.pytanie_pchniecie(ruch[1], dlugie=ruch[0] == "dlugie", przed=obs)
        wpis = dict(typ="pytanie", ruch=ruch[0], phi=float(ruch[1]), wykonane=bool(r["wykonane"]))
        if r["wykonane"]:
            p = dict(obs=obs, phi=float(ruch[1]), sk=0.0, d=U.D_DLUGIE if ruch[0] == "dlugie" else U.D_LEKKIE, uzyte=obs, skala=s.stos.skala, po=np.asarray(r["po"], float))
            s.pch.append(p)
            s.po_pytaniu(None, None, p)
            wpis["skutek"] = E9.skutek(obs, p["po"], p["phi"], s.sym).round(4).tolist()
        if r["poza"]:
            w.reset()
            s.cel = None
        return wpis

    def dotyk(s):
        """Sprawdzenie po sukcesie „czy na pewno?”: cztery punkty przy krawędziach klocka w miejscu, w którym robot go widzi."""
        obs = s.w.obs()
        st = s.stos.widz(obs)
        r = s.w.dotknij_klocka(klocek_obs=st, poprawka=None if s.kal is None else (lambda p: -s.kal.uchyb(p)[0]))
        s.licz["sprawdzenia"] += 1
        fals = bool(getattr(s, "ost_sukces", {}).get("falszywy"))
        if not r["kontakt"]:
            s.licz["falszywe_zlapane"] += fals
            s.po_zlym_dotyku(obs, st, r["styki"])
        else:
            s.po_dobrym_dotyku(obs, st, r["styki"])
        if getattr(s, "ost_sukces", None) is not None:  # drugie sprawdzenie, „dlaczego się udało?”: powtórka z celem przesuniętym o 5 mm
            f = s.rng.uniform(-np.pi, np.pi)
            s.cel, s.n_cel = s.ost_sukces["cel"] + 0.005 * np.array([np.cos(f), np.sin(f), 0.0]), 0
        return dict(typ="sprawdzenie", styki=r["styki"], kontakt=bool(r["kontakt"]), sukces_byl_falszywy=fals)

    def ustaw_naprawe(s, przyczyna, n):
        """Zapisuje deklarację i naprawę (n: Teta napraw); zbędna = przy przyczynie niewinnej albo innej niż prawdziwa (ocenia analiza)."""
        s.deklaracja = przyczyna
        if n != s.stos.n:
            s.stos.n = n
            s.w.skala_polecen = s.stos.skala
            s.naprawy.append(dict(t=s.t, przyczyna=przyczyna, a=list(map(float, n.a)), przes_mm=[round(1e3 * x, 2) for x in n.przes], obrot_deg=round(float(np.degrees(n.obrot)), 2), droga=round(n.droga, 4)))

    def po_pytaniu(s, ruch, wynik, pch):
        pass

    def po_zlym_dotyku(s, obs, st, styki):
        s.tryb_pytan, s.seria = True, 0

    def po_dobrym_dotyku(s, obs, st, styki):
        pass


class Bayes(Diagnosta):
    def __init__(s, w, stos, rng, bib, kal=None, prog=PORAZKA_PO, pewnosc=0.8, n_tarcie=10, zadna=None, mozliwe=None, pary=None):
        super().__init__(w, stos, rng, bib, kal)
        s.mozliwe = tuple(mozliwe.split("+")) if mozliwe else None  # dodatek z liczbą przyczyn: krótsza lista, np. "tarcie" albo "tarcie+kamera"
        s.B, s.porazka_po, s.pewnosc, s.n_tarcie = L.Bayes(bib, zadna, s.mozliwe, pary), prog, pewnosc, n_tarcie

    def krok(s):
        if s.tryb_pytan:
            pr = s.B.przyczyny()
            naj = max(pr, key=pr.get)
            if pr[naj] >= s.pewnosc or s.seria >= MAX_PYTAN:
                s.tryb_pytan = False
                if pr[naj] >= s.pewnosc:
                    s.napraw(naj)
            else:
                return s.zadaj(s.B.najlepszy_ruch(s.w.obs(), s.stos.skala)[0])
        if s.sprawdz:
            s.sprawdz = False
            return s.dotyk()
        return s.pchnij_do_celu()

    def napraw(s, przyczyna):
        """Naprawa dla rozpoznanej przyczyny; wielkość z pomiarów, a gdy ich brak — z najbardziej prawdopodobnej odmiany."""
        if przyczyna == "zadna":  # wersja trudniejsza: nic z listy nie pasuje — żadnej naprawy
            return s.ustaw_naprawe(przyczyna, L.NOMINALNA)
        th = max(((q, h[2]) for q, h in zip(s.B.post, s.B.H) if h[0] == przyczyna), key=lambda x: x[0])[1]
        n = L.NOMINALNA
        if "kamera" in przyczyna:
            zn = [m for m in s.zn if m["skala"] == 1.0]
            pz, ob = s.bib.dopasuj_kamere(zn) if zn else (th.przes, th.obrot)
            n = replace(n, przes=tuple(pz), obrot=ob)
        elif przyczyna == "naped":
            n = replace(n, droga=s.bib.dopasuj_naped(s.zn) if s.zn else th.droga)
        if "tarcie" in przyczyna:  # przy parze: skala skutku liczona już z poprawką kamery
            n = replace(n, a=s.bib.dopasuj_tarcie(s.pch[-s.n_tarcie:], n) if s.pch else th.a)
        s.ustaw_naprawe(przyczyna, n)

    def po_pchnieciu(s, p, st, po):
        super().po_pchnieciu(p, st, po)
        s.B.po_pchnieciu(p)
        if s.deklaracja in ("tarcie", "tarcie+kamera"):  # skala skutku liczona na bieżąco z ostatnich pchnięć
            s.ustaw_naprawe(s.deklaracja, replace(s.stos.n, a=s.bib.dopasuj_tarcie(s.pch[-s.n_tarcie:], s.stos.n)))

    def po_pytaniu(s, ruch, wynik, pch):
        if pch is None:
            s.B.po_ruchu(ruch, wynik, None, s.stos.skala)
        else:
            s.B.po_pchnieciu(pch)

    def po_zlym_dotyku(s, obs, st, styki):
        s.B.po_dotyku(obs, styki, st, s.stos.skala)
        super().po_zlym_dotyku(obs, st, styki)

    def po_dobrym_dotyku(s, obs, st, styki):
        s.B.po_dotyku(obs, styki, st, s.stos.skala)

    def stan_dziennika(s):
        return dict(rozklad={k: round(v, 4) for k, v in s.B.przyczyny().items()})

    def koniec(s):
        pr = s.B.przyczyny()
        return max(pr, key=pr.get)


class Ident(Diagnosta):
    """Klasyczna identyfikacja bez wyboru: po pierwszej porażce stały zestaw ruchów-pytań, potem dopasowanie wszystkich parametrów naraz
    (po każdej kolejnej porażce i złym sprawdzeniu dopasowanie od nowa, już bez ruchów-pytań)."""

    def __init__(s, w, stos, rng, bib, kal=None, lam=1.0, n_pch=10, zadna=None, pary=True):
        super().__init__(w, stos, rng, bib, kal)
        s.lam, s.n_pch, s.kolejka, s.zestaw_zrobiony, s.odch, s.zadna, s.pary = lam, n_pch, [], False, None, zadna, pary

    def po_porazce(s):
        if not s.zestaw_zrobiony:
            s.kolejka = [("znacznik", 0), ("znacznik", 1), ("znacznik", 2), ("pusty", None), ("pusty", None), ("lekkie", 0.0), ("dlugie", np.pi)]
            s.zestaw_zrobiony = True
        else:
            s.dopasuj()

    po_zlym_dotyku = lambda s, obs, st, styki: s.po_porazce()

    def krok(s):
        if s.kolejka:
            ruch = s.kolejka.pop(0)
            if ruch[0] in ("lekkie", "dlugie") and not s.w.mozna(s.w.obs(), np.array([ruch[1]]), np.array([0.0]), np.array([U.D_DLUGIE if ruch[0] == "dlugie" else U.D_LEKKIE]))[0]:
                ruch = (ruch[0], ruch[1] + np.pi / 2)
            wpis = s.zadaj(ruch)
            if not s.kolejka:
                s.dopasuj()
            return wpis
        if s.sprawdz:
            s.sprawdz = False
            return s.dotyk()
        return s.pchnij_do_celu()

    def koniec(s):
        return s.rozpoznaj()[0]

    def rozpoznaj(s):
        th, s.odch = s.bib.dopasuj_wszystko(s.zn, s.pch[-s.n_pch:], s.lam)
        o = np.abs(s.odch)
        grupy = dict(tarcie=float(o[:3].max()), kamera=float(o[3:6].max()), naped=float(o[6]))
        naj = max(grupy, key=grupy.get)
        # deklaracja: odchylenie o co najmniej połowę najmniejszej odmiany z pliku; inaczej opóźnienie (≥ połowa z 3 kroków); inaczej — przez
        # wykluczenie — tarcie (plik mówi, że zaszła jedna z czterech przyczyn; BAYES ma tę samą wiedzę w rozkładzie a priori)
        if s.zadna is not None:  # wersja trudniejsza: „żadna z listy”, gdy reszta dopasowania zostaje ponad progiem; para, gdy odchylają się obie grupy
            if s.bib.reszta > s.zadna:
                return "zadna", L.NOMINALNA
            if s.pary and grupy["tarcie"] >= 0.5 and grupy["kamera"] >= 0.5:
                return "tarcie+kamera", th
        return (naj if grupy[naj] >= 0.5 else ("opoznienie" if th.opozn >= 1.5 else "tarcie")), th

    def dopasuj(s):
        przyczyna, th = s.rozpoznaj()
        s.ustaw_naprawe(przyczyna, replace(th, opozn=0.0))

    def stan_dziennika(s):
        return {} if s.odch is None else dict(odchylenia=np.round(s.odch, 2).tolist())


# ---------------------------------------------------------------- bieg
def kalibracja(body, powt=5, n_pch=100):
    """Kalibracja w świecie nominalnym na ziarnach strojenia 90 i 91 (wspólna dla wszystkich ziaren biegu): uchyb serw i czas dojścia
    (L.kalibruj) oraz szum modelu skutku pchnięcia = średni kwadratowy błąd modelu sprzed zmiany na n_pch losowych pchnięciach na ziarno.
    Zapis z liczbą zużytych prób (koszt z góry uczniów z diagnozą)."""
    f = OUT / f"kalibracja_{body}.json"
    if not f.exists():
        K, n, E, k = [], 0, [], E9.BODIES[body]
        for seed in (90, 91):
            kal, m = L.kalibruj(U.Ukryty(k, seed=seed, lata=False), powt)
            K.append(kal); n += m
            M, _ = R4.baza("stroj", body, seed, 5)
            w, rng = U.Ukryty(k, seed=[seed, 99]), np.random.default_rng([seed, 98])
            bib, i = L.Biblioteka(w, lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, k.sym))[0], k.sym, kal), 0
            w.reset()
            while i < n_pch:
                st = w.obs()
                c = E9.kandydaci(w, st, rng)
                if c is None:
                    w.reset()
                    continue
                j = rng.integers(len(c[0]))
                r = w.pchnij(c[0][j], c[1][j], c[2][j], przed=st)
                if r["wykonane"]:
                    E.append(bib.blad_pchniecia(L.NOMINALNA, dict(obs=st, phi=float(c[0][j]), sk=float(c[1][j]), d=float(c[2][j]), po=np.asarray(r["po"], float))))
                    i += 1
                if r["poza"]:
                    w.reset()
            n += w.proby
        OUT.mkdir(parents=True, exist_ok=True)
        sr = lambda pole: np.mean([np.asarray(getattr(q, pole), float) for q in K], 0)
        R4._zapisz(f, lambda p: Path(p).write_text(json.dumps(dict(e0=sr("e0").tolist(), t0=sr("t0").tolist(), s_zn=float(sr("s_zn")), s_t=float(sr("s_t")), mapa=sr("mapa").tolist(),
                                                                   s_p=np.sqrt((np.array(E) ** 2).mean(0)).tolist(), proby=n))))
    d = json.loads(f.read_text())
    return L.Kalibracja(e0=d["e0"], t0=d["t0"], s_zn=d["s_zn"], s_t=d["s_t"], s_p=tuple(d["s_p"]), mapa=d["mapa"]), d["proby"]


def epizod(uczen, body, seed, z, zrodlo="main", ust=None, budzet=BUDZET, oceny=OCENY, n_celow=N_CELOW, lata=True, kontekst=None):
    """Jeden epizod z ukrytą przyczyną z. Wszystko tworzone od nowa; losowania zależą tylko od (ziarno, przyczyna) — zero pamięci."""
    ust, k, nr = ust or {}, E9.BODIES[body], NR[z["przyczyna"]]
    torch.manual_seed(1000 * seed + nr)
    zad, _ = cele(body, seed, n_celow)
    zm = z.get("skladowe", [z])
    w, we = U.Ukryty(k, seed=[seed, nr, 1], zmiany=zm, lata=lata), U.Ukryty(k, seed=[seed, nr, 2], zmiany=zm, lata=lata)
    rng, rng_o = np.random.default_rng([seed, nr, 3]), np.random.default_rng([seed, nr, 4])
    kal, n_kal, koszt = None, 0, dict(proby=0, kroki_uczenia=0)
    if uczen == "A_KOREKTA":
        kor = Korekta(E9.heur(json.loads((R4.SRC / "wybor.json").read_text())[body]["k_obr"]), ust.get("K", 0.5), ust.get("forma", "stala"), k.sym)
        stos = Stos(kor, k.sym, po=kor.po)
        U_ = AKorekta(w, stos, rng)
    else:
        M, koszt = R4.baza(zrodlo, body, seed, 5)
        przew = lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, k.sym))[0]
        stos = Stos(przew, k.sym)
        if uczen == "C_PIEC":
            f = json.loads((R4.OUT / "wybor.json").read_text())[body]["f_C"]
            U_ = CPiec(w, stos, rng, M, None if f in (None, "brak") else float(f), int(round(koszt["kroki"] * R4.CO_UCZ / 25)))
        else:
            kal, n_kal = kalibracja(body)
            bib = L.Biblioteka(w, przew, k.sym, kal)
            if uczen in DODATKOWI:
                U_ = DODATKOWI[uczen](w, stos, rng, bib, kal, dict(kontekst or {}, body=body, seed=seed, budzet=budzet), **ust)
            else:
                U_ = Bayes(w, stos, rng, bib, kal, **ust) if uczen == "BAYES" else Ident(w, stos, rng, bib, kal, **ust)
    w.reset()
    log, krzywa = [], {}
    for t in range(budzet + 1):
        if t in oceny:
            if stos.po is not None:
                stos.przew0.reset()
            krzywa[str(t)] = ocen(stos, we, zad, rng_o)
        if t == budzet:
            break
        U_.t = t
        wpis = U_.krok()
        log.append(dict(t=t, deklaracja=U_.deklaracja, **wpis, **U_.stan_dziennika()))
    if stos.po is not None:
        stos.przew0.reset()
    return dict(zmiana=z, oceny=krzywa, przesuniete_5mm=ocen(stos, we, zad, rng_o, przesun=0.005), deklaracja=U_.deklaracja, deklaracja_koncowa=U_.koniec() if budzet else None, naprawy=U_.naprawy, liczniki=U_.licz, proby=w.proby,
                dziennik=log, kroki_uczenia_po_zmianie=getattr(U_, "n_ucz", 0), koszt_z_gory=dict(koszt, proby_kalibracji=n_kal), czas_symulacji_s=w.czas_sym + we.czas_sym, **(U_.dodatkowe() if budzet and hasattr(U_, "dodatkowe") else {}))


def przed_zmiana(uczen, body, seed, zrodlo="main", ust=None, n_celow=N_CELOW, lata=True):
    """Własny PRAWDZIWY sukces sprzed zmiany: świat bez przyczyny, te same cele, zero prób."""
    return epizod(uczen, body, seed, dict(przyczyna="brak"), zrodlo, ust, budzet=0, oceny=(0,), n_celow=n_celow, lata=lata)["oceny"]["0"]


def losuj_epizody_stol(seed):
    """Wersja trudniejsza (b): na ziarno 4 epizody w losowej kolejności — dwa ze stołem pochylonym o 10° (wokół osi x i wokół osi y, znak losowy;
    przyczyna SPOZA listy) i dwa z przyczyną z listy (dwie różne, losowe, z losową odmianą)."""
    rng = np.random.default_rng([seed, 778])
    ep = [dict(przyczyna="stol", deg=float(10 * rng.choice([-1, 1])), os=o) for o in ("x", "y")] + U.losuj_epizody(int(rng.integers(1 << 30)))[:2]
    return [ep[i] for i in rng.permutation(4)]


def plik(tag, body, uczen, ust, seed):
    return OUT / (f"{tag}_{body}_{uczen}" + "".join(f"_{k}{v}" for k, v in (ust or {}).items()) + f"_s{seed}.json")


def bieg(uczen, body, seed, zrodlo="main", ust=None, tag="R4b", epizody=None, numery=None, trudna=False, **kw):
    epizody = epizody or (losuj_epizody_stol(seed) if trudna == "stol" else losuj_epizody_trudne(seed) if trudna else None)
    if (ust or {}).get("mozliwe") and numery is None:  # dodatek: TE SAME epizody co w biegu głównym (ten sam numer, więc to samo losowanie świata), tylko o przyczynach z krótszej listy
        numery = [i for i, z in enumerate(U.losuj_epizody(seed)) if z["przyczyna"] in ust["mozliwe"].split("+")]
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    out = dict(uczen=uczen, cialo=body, seed=seed, zrodlo=zrodlo, ustawienia=ust or {}, plik_przyczyn=U.skrot(), cele=cele(body, seed, kw.get("n_celow", N_CELOW))[1], budzet=kw.get("budzet", BUDZET),
               przed=przed_zmiana(uczen, body, seed, zrodlo, ust, kw.get("n_celow", N_CELOW), kw.get("lata", True)), epizody=[epizod(uczen, body, seed, z, zrodlo, ust, kontekst=dict(tag=tag, nr_epizodu=i), **kw) for i, z in enumerate(epizody or U.losuj_epizody(seed)) if numery is None or i in numery])
    out["czas_s"] = time.time() - t0
    R4._zapisz(plik(tag, body, uczen, ust, seed), lambda p: Path(p).write_text(json.dumps(out, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tag"); ap.add_argument("--body", required=True); ap.add_argument("--uczen", required=True, choices=UCZNIOWIE); ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--zrodlo", default="main"); ap.add_argument("--ust", default="", help="ustawienia ucznia: K=0.5,forma=stala")
    ap.add_argument("--trudna", action="store_true", help="wersja trudniejsza: dwie przyczyny naraz i przyczyna spoza listy")
    ap.add_argument("--stol", action="store_true", help="wersja trudniejsza (b): stół pochylony o 10° (spoza listy) i przyczyny z listy, bez par")
    ap.add_argument("--lata", type=int, default=1, help="0 = bez łaty szumu")
    a = ap.parse_args()

    def liczba(v):
        for typ in (int, float):
            try:
                return typ(v)
            except ValueError:
                pass
        return v

    ust = {k: liczba(v) for k, v in (x.split("=") for x in a.ust.split(",") if x)}
    if plik(a.tag, a.body, a.uczen, ust, a.seed).exists():  # bieg wznawialny: gotowy wynik pomijam
        sys.exit(0)
    o = bieg(a.uczen, a.body, a.seed, a.zrodlo, ust, a.tag, trudna="stol" if a.stol else a.trudna, lata=bool(a.lata))
    print(f"koniec {a.uczen} {a.body} {a.seed} przed {o['przed']['sukces']:.2f} " + " | ".join(f"{e['zmiana']['przyczyna']}: {[round(v['sukces'], 2) for v in e['oceny'].values()]} dekl {e['deklaracja']}" for e in o["epizody"]) + f" czas {o['czas_s']:.0f}", flush=True)
