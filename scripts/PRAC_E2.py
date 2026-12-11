"""Pracownia, etap 2 (tylko symulacja): obie gry — Pracownia i Lampa przyczyn — bez ramienia („tekst”) i z ramieniem w MuJoCo (idealny / realny chwyt).
Uczeń jest ten sam i dostaje to samo API: akcja(e) → (rodzaj, co), wynik(rodzaj, co, odpowiedź świata). W MuJoCo lampa ocenia to, co NAPRAWDĘ leży na stole
(osiągnięte), i to widzi uczeń; dziennik trzyma obok to, co kazał (zamierzone), więc błąd rozumowania i błąd wykonania są rozdzielone.
Użycie: PRAC_E2.py bieg --gra pracownia|lampa --swiat tekst,idealny,realny --seeds 100,101 --uczniowie BAYES_EIG,… --tag pilot2 -P 4
        PRAC_E2.py generator   → logs/PRAC/generator_lampa.json
Wyniki: logs/PRAC/e2/{tag}_{gra}_{swiat}_{uczen}_s{seed}_p{nr}.json (bieg wznawialny)."""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import PRAC_E1 as M  # noqa: E402
from src.sim import lampa as L  # noqa: E402
from src.sim import pracownia_mj as MJ  # noqa: E402

OUT, BUDZET, Z_RZEDU = M.LOGI / "e2", 30, 3


class GraPracownia:
    """Pracownia 0b: prawo A z warstwy, prawo B z treningu — układ i przykłady dokładnie jak w etapie 1."""
    UCZNIOWIE = {u: M.UCZNIOWIE[u] for u in ("BAYES_EIG", "BAYES_MAP", "WYCZERPUJACY", "LLM_ELIM", "LLM_GOLY")}

    def __init__(s, seed, nr):
        P = M.przestrzen()
        s.seed, s.nr, s.P = seed, nr, P
        s.skad, a, b = M.uklad_warstwy(seed)[nr]
        s.prawa = [M.B.G_PLUS_B[a] if s.skad == "G+" else P.prawo(a), P.prawo(b)]
        s.opisy = [p.opis for p in s.prawa]

    def uczen(s, nazwa, ust):
        return s.UCZNIOWIE[nazwa](rng=np.random.default_rng([s.seed, s.nr, 5]), tau_b=0.34, tau_e=1.0, eps=0.0003)

    def runda(s, k, n):
        return M.E.przyklad(s.prawa[k], s.seed * 1000 + s.nr, k, n)

    def przygotuj(s, stol):
        pass

    def wykonaj(s, stol, e, rodzaj, co):
        o = stol.wykonaj_probe(e, co) if rodzaj == "gotowe" else stol.wykonaj_pytanie(co)
        return o, o if (o >= 0).all() else None

    def sedzia(s, k, e, rodzaj, co):
        return bool(s.prawa[k].plansze(np.vstack([e, co])[None])[0]) if rodzaj == "gotowe" else bool(s.prawa[k].rzedy(np.asarray(co)[None], e)[0])

    def opis_ruchu(s, rodzaj, co):
        return [M.NAZWY[int(t)] if t >= 0 else "—" for t in np.ravel(co)]


class GraLampa:
    """Lampa przyczyn: prawo A z rodziny nr `nr` (albo G⁺), prawo B losowe z gramatyki, ta sama taca."""
    UCZNIOWIE = L.UCZNIOWIE

    def __init__(s, seed, nr):
        s.seed, s.nr, s.skad = seed, nr, (L.RODZINY + ("G+",))[nr]
        s.S = L.Sesja(seed, s.skad)
        s.opisy = [L.opis(p if isinstance(p, str) else L.PRAWA[p]) for p in s.S.prawa]

    def uczen(s, nazwa, ust):
        return s.UCZNIOWIE[nazwa](s.S.taca, np.random.default_rng([s.seed, s.nr, 5]), **({"tau": ust["tau_l"]} if "tau_l" in ust else {}))

    def runda(s, k, n):
        return s.S.runda(k, n)

    def przygotuj(s, stol):
        stol.taca = {int(t) for t in s.S.taca.typy}

    def wykonaj(s, stol, e, rodzaj, co):
        typy = s.S.taca.typy
        if rodzaj == "gotowe":
            stol.lampa(None)
            for b in co:
                stol.press("gotowe" if b else "pytanie")
            return co, co
        if rodzaj == "waga":
            ok = stol.zwaz(int(typy[co]))
            return co if ok else -1, co if ok else None
        o = stol.wykonaj_pytanie([int(typy[k]) for k in L.UKLADY[co] if k >= 0])
        lezy = [int(np.flatnonzero(typy == t)[0]) for t in o if t >= 0]  # to, co naprawdę stoi na płycie, po kolei
        u = np.flatnonzero((L.UKLADY == lezy + [-1] * (3 - len(lezy))).all(1)) if lezy else []
        return (int(u[0]), int(u[0])) if len(u) else (-1, None)

    def sedzia(s, k, e, rodzaj, co):
        return s.S.sedzia(k, e, rodzaj, co)

    def opis_ruchu(s, rodzaj, co):
        n = lambda k: M.NAZWY[int(s.S.taca.typy[k])]
        if rodzaj == "gotowe":
            return ["TAK" if b else "NIE" for b in co]
        return "—" if np.ndim(co) == 0 and co < 0 else [n(co)] if rodzaj == "waga" else [n(k) for k in L.UKLADY[co] if k >= 0]


GRY = dict(pracownia=(GraPracownia, 7), lampa=(GraLampa, 6))  # klasa, ile sesji na ziarno


def sesja(gra, uczen, stol=None, budzet=BUDZET):
    """Dwa prawa po kolei. stol = None: bez ramienia (zamierzone = osiągnięte)."""
    wyn = []
    for k in (0, 1):
        n_got, seria, kryt, ruchy, t0 = 0, 0, None, [], time.time()
        licz0, sym0 = (dict(stol.licz), stol.d.time) if stol else ({}, 0.0)
        sym, e = 0.0, gra.runda(k, 0)
        for ruch in range(1, budzet + 1):
            rodzaj, co = uczen.akcja(e)
            pelne, osiag = co, co
            if rodzaj == "niewazny":
                osiag = None
            elif stol:
                stol.do_zapasu()
                sym0 = stol.d.time
                pelne, osiag = gra.wykonaj(stol, e, rodzaj, co)
                sym += stol.d.time - sym0
            odp = None if osiag is None else gra.sedzia(k, e, rodzaj, osiag)
            zam = None if rodzaj == "niewazny" else gra.sedzia(k, e, rodzaj, co)  # co powiedziałby świat, gdyby ruch się udał (tylko do dziennika)
            if stol:
                stol.lampa(bool(odp) if rodzaj != "waga" else None)
            if rodzaj == "gotowe":
                seria, n_got = (seria + 1 if odp else 0), n_got + 1
            if osiag is not None:
                uczen.wynik(rodzaj, osiag, odp)
            elif rodzaj == "niewazny":
                uczen.wynik(rodzaj, None, False)
            else:  # ramię nie wykonało ruchu: uczeń widzi, że się nie udało; ruch przepada
                if rodzaj == "gotowe":
                    uczen.seria = 0
            ruchy.append(dict(ruch=ruch, rodzaj=rodzaj, zamierzone=None if rodzaj == "niewazny" else gra.opis_ruchu(rodzaj, co), osiagniete=None if rodzaj == "niewazny" else gra.opis_ruchu(rodzaj, pelne),
                              wykonany=osiag is not None, odpowiedz=odp, odpowiedz_gdyby_sie_udalo=zam, **getattr(uczen, "ost", {})))
            if seria == Z_RZEDU:
                kryt = ruch
                break
            if rodzaj == "gotowe":
                e = gra.runda(k, n_got)
        proby = [r for r in ruchy if r["rodzaj"] == "gotowe"]
        wyn.append(dict(prawo=gra.opisy[k], proby_do_kryterium=kryt, pole=0.0 if kryt is None else (budzet - kryt + 1) / budzet, pytan=sum(r["rodzaj"] == "pytanie" for r in ruchy), wazen=sum(r["rodzaj"] == "waga" for r in ruchy),
                        prob_gotowe=len(proby), nieudane_proby=sum(not r["odpowiedz"] for r in proby), nieudane_przez_wykonanie=sum(not r["odpowiedz"] and bool(r["odpowiedz_gdyby_sie_udalo"]) for r in proby),
                        ruchow_niewykonanych=sum(not r["wykonany"] for r in ruchy), czas_symulacji_s=round(sym, 1), czas_s=round(time.time() - t0, 1),
                        liczniki={x: stol.licz[x] - licz0[x] for x in stol.licz} if stol else {}, ruchy=ruchy))
    return wyn


_stol = {}


def zadanie(x):
    tag, gra, swiat, ucz, seed, nr, ust = x
    f = OUT / f"{tag}_{gra}_{swiat}_{ucz}_s{seed}_p{nr}.json"
    if f.exists():
        return f.name
    g = GRY[gra][0](seed, nr)
    stol = None
    if swiat != "tekst":
        stol = _stol.get(swiat) or _stol.setdefault(swiat, MJ.Stol(swiat))
        stol.taca, stol.rng = set(range(MJ.N)), np.random.default_rng([seed, nr, 606])
        g.przygotuj(stol)
        stol.reset()
    w = sesja(g, g.uczen(ucz, ust), stol)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(dict(tag=tag, gra=gra, swiat=swiat, uczen=ucz, seed=seed, para=nr, skad=g.skad, ustawienia=ust, A=w[0], B=w[1]), ensure_ascii=False, default=lambda v: v.item()))
    tmp.replace(f)
    return f.name


def test_generatora_lampy(n=40):
    """Na n tacach × 5 rodzin: szansa losowego na kryterium (dokładnie: 2^−12 na egzamin), jaki odsetek egzaminów zdaje uczeń po samym przykładzie (asekuracja), ile praw jest grywalnych."""
    naj, gryw = [], []
    for s in range(1000, 1000 + n):
        for r in L.RODZINY:
            S = L.Sesja(s, r)
            u = L.Znawca(S.taca, np.random.default_rng(0), "map")
            u.akcja(e := S.runda(0, 0))
            naj.append(float(np.bincount(u._kody(e["egzamin"]).ravel(), u.w.ravel()).max()))
            gryw.append(int(sum(L.grywalne(S.taca.tab[h, S.m]) for h in range(len(L.PRAWA)))))
    p = 2.0 ** -L.N_EGZ
    return dict(losowy_szansa_kryterium=(L.BUDZET - 2) * p ** 3, losowy_ok=(L.BUDZET - 2) * p ** 3 < 1e-4, asekuracja_ponad_polowe=float(np.mean(np.array(naj) > 0.5)), asekuracja_ok=bool(np.mean(np.array(naj) > 0.5) < 0.05),
                najlepsza_odpowiedz_po_przykladzie=dict(mediana=float(np.median(naj)), max=max(naj)), grywalnych_praw=dict(min=min(gryw), mediana=float(np.median(gryw)), z=len(L.PRAWA)), tac=n)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["generator", "bieg"])
    ap.add_argument("--gra", default="pracownia,lampa")
    ap.add_argument("--swiat", default="tekst,idealny,realny")
    ap.add_argument("--uczniowie", default="BAYES_EIG,BAYES_MAP,WYCZERPUJACY")
    ap.add_argument("--seeds", default="100,101")
    ap.add_argument("--tau_l", type=float, default=0.34)
    ap.add_argument("--tag", default="pilot2")
    ap.add_argument("-P", type=int, default=4)
    a = ap.parse_args()
    if a.etap == "generator":
        o = test_generatora_lampy()
        (M.LOGI / "generator_lampa.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
        print(o)
    else:
        zad = [(a.tag, g, sw, u, int(s), nr, dict(tau_l=a.tau_l)) for s in a.seeds.split(",") for g in a.gra.split(",") for nr in range(GRY[g][1]) for sw in a.swiat.split(",") for u in a.uczniowie.split(",") if u in GRY[g][0].UCZNIOWIE]
        if "pracownia" in a.gra:
            M.przestrzen()
        with Pool(a.P) as pool:
            for n in pool.imap_unordered(zadanie, zad):
                print("koniec", n, flush=True)
        print(f"koniec biegu {a.tag}: {len(zad)} sesji", flush=True)
