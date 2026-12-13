"""E14 „uczenie się uczenia” (tylko symulacja; Pracownia w wersji tekstowej; 0 USD).

Ta sama mała sieć (Mozg z etapu 3), ten sam budżet RUCHÓW w świecie i te same kroki gradientu; różni się tylko, skąd biorą się doświadczenia:
  A  własne eksperymenty: sieć gra sama (pytania i próby wybiera po własnych przewidywaniach lampy) i uczy się na swoich zapisach.
     Lampa uczona zawsze (zła odpowiedź nie jest karą); ruchy ważone wynikiem CAŁEGO epizodu (pole: czy i jak szybko kryterium; pytanie kosztuje ruch).
     Runda 0 = losowe eksperymenty (ta sama część budżetu co u B).
  B  losowe eksperymenty (pytania i próby losowe; lampa prawdziwa).
  C  eksperymenty gracza bayesowskiego znającego prawa z puli (jak dane etapu 3: 15% ruchów losowych).
  D  jak A, ale odpowiedzi lampy w danych treningowych przemieszane (kontrola negatywna).
N = liczba praw (światów) w puli treningowej; 0 = wszystkie prawa treningowe. Ocena: wagi zamrożone, gra na warstwach T0 (prawa z puli), T1–T4, G⁺.
  bieg  --ramie A --N 10 --seed 0  → logs/E14/r{rot}_{ramie}_N{N}_s{seed}.json (+ .pt)
  info  plik.json                  → dopisuje odsetek ruchów informacyjnych i współczynnik falsyfikacji (dokładny posterior na całej gramatyce)
"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import PRAC_E3 as E3  # noqa: E402
from src.learning import mozg as Z  # noqa: E402
from src.sim.pracownia import ind  # noqa: E402

M, OUT, DL = E3.M, Path("logs/E14"), E3.DL
USTAW = dict(ruchow=200_000, kroki=3000, rund=5, d=128, warstw=4, glow=4, lr=6e-4, wsad=12000, n_test=30)
ZAPIS_CO = 900  # [s] co ile zapis stanu (wznawianie)
MALE = dict(ruchow=3000, kroki=12, rund=2, d=32, warstw=2, glow=2, lr=1e-3, wsad=2000, n_test=2)  # sprawdzenie działania


def bank_T4(rot, n=856, P=8):
    """Kontrola pozytywna: pula n praw z rodziny T4 (głębokość ≤ 2), bez praw z testu — sieć uczona wprost na rodzinie, którą potem sprawdzamy."""
    f = OUT / f"bank_T4_r{rot}.npz"
    if not f.exists():
        Pp, B = M.przestrzen(), E3.B
        et = M.warstwy(rot)[0]
        test = {h for k, h, _ in E3.prawa_testowe(rot, 50) if k == "T4"}
        kand = [int(h) for h in np.flatnonzero((et == B.ETYKIETY.index("T4")) & (Pp.g <= 2)) if int(h) not in test]
        kand = np.random.default_rng([rot, 44]).permutation(kand)[:int(1.2 * n)].tolist()
        with Pool(P) as pool:
            r = [x for c in pool.imap(E3._bank, [kand[a:a + 5] for a in range(0, len(kand), 5)]) for x in c][:n]
        OUT.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, h=np.array([x[0] for x in r]), e=np.array([x[1] if x[1] is not None else np.full((E3.N_PRZ, 3), -1) for x in r]))
    d = np.load(f)
    return d["h"], d["e"]


def urzadzenie():
    """Jawny wybór: karta NVIDIA (cuda), potem karta Maca (mps), potem procesor."""
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


def pula_N(rot, N, seed):
    if N == -4:
        return bank_T4(rot)
    h, e = E3.bank(rot)
    i = np.arange(len(h)) if N == 0 else np.sort(np.random.default_rng([rot, seed, 14]).permutation(len(h))[:N])
    return h[i], e[i]


def ruchow(x):
    x = np.asarray(x)
    return int(((x == Z.PYT) | (x == Z.PRO)).sum())


def wagi(x, uczony, a=1.0):
    """Wagi znaków w stracie: lampa 3 (zawsze, także po ruchu losowym), znaki ruchów ucznia a, znak PRZYKŁAD i jego klocki 1 (przykłady pokazuje świat,
    każdemu ramieniu tak samo; od pilota 3 — wcześniej klocki przykładu 0), START 0."""
    x, u = np.asarray(x), np.asarray(uczony, bool)
    lampa = (x == Z.TAK) | (x == Z.NIE)
    prz = np.zeros(len(x), bool)
    for i in np.flatnonzero(x == Z.PRZ):
        prz[i:i + 4] = True
    prz[:5] = False  # pierwszy przykład w grze: nie ma z czego go przewidzieć
    return np.where(lampa, 3.0, np.where(prz, 1.0, np.where(u, a, 0.0))).astype(np.float32)


def maska_gry(x):
    """Zapis z gry sieci → które znaki są jej ruchami (wszystko poza START i klockami przykładów)."""
    u, i = np.zeros(len(x), bool), 1
    while i < len(x):
        n = Z.ILE[x[i]]
        if x[i] == Z.PRZ:
            i += 1 + n
        else:
            u[i:i + 1 + n] = True
            i += 2 + n
    return u


def _porcja(a):
    """Epizody B (losowe) albo C (gracz bayesowski znający pulę) do wyczerpania budżetu ruchów."""
    rot, N, seed, ramie, s, budzet = a
    P = M.przestrzen()
    h, e = pula_N(rot, N, seed)
    rng = np.random.default_rng([rot, seed, s, 14])
    gr, out, n = E3.Tren(h, rng), [], 0
    while n < budzet:
        j = int(rng.integers(len(h)))
        x, w = E3.epizod(P.prawo(int(h[j])), e[j], gr, rng, losowy=ramie == "B")
        lampa = np.isin(x, [Z.TAK, Z.NIE])
        out.append((np.array(x, np.int8), wagi(x, np.array(w) & ~lampa)))
        n += ruchow(x)
    return out


def dane_cudze(rot, N, seed, ramie, budzet, P=8):
    cz = max(1, min(P * 4, budzet // 2000))
    with Pool(P) as pool:
        r = pool.map(_porcja, [(rot, N, seed, ramie, s, budzet // cz) for s in range(cz)])
    return [q for x in r for q in x]


class Gracz(Z.Gracz):
    """Gracz etapu 3 z dwiema zmianami, te same dla wszystkich ramion (po pilotach z 2026-12-12: sieć uczona na losowych danych tylko pytała, a jej próby
    prawie nigdy nie trafiały, także na prawach z treningu):
    1) po MAX_PYT pytaniach z rzędu w rundzie robi próbę o największej własnej szansie na TAK;
    2) wyobraźnia: do K prób z głowy ruchów dokłada K prób złożonych z dwóch WYOBRAŻONYCH przykładów (sieć uczy się przewidywać klocki przykładów,
       które pokazuje świat) i wybiera spośród wszystkich po własnej szansie na TAK."""
    MAX_PYT = 3

    def __init__(s, m, wyobraznia=True, tryb="stary", **kw):
        """tryb: stary — reguła z pilotów (pytaj, gdy własna niepewność pytania większa; po 3 pytaniach z rzędu próba);
        p1a — rodzaj ruchu (pytanie / próba) losowany z głowy ruchów sieci, treść pytania = jej pierwsza próbka, próba = najlepsza wg własnej szansy;
        p1b — jak p1a, ale bez powtarzania pytania zadanego przy tym samym przykładzie (nowa plansza albo nowe prawo = zakaz od nowa)."""
        super().__init__(m, **kw)
        s.wyobraznia, s.tryb, s.rng = wyobraznia, tryb, np.random.default_rng(kw.get("seed", 0))
        s.kand = []

    @torch.no_grad()
    def _ocen(s, hist, proby):
        """Własna szansa na TAK dla prób [B, K, 6] dopisanych do historii każdej gry."""
        B, K = proby.shape[:2]
        seq = [h + [Z.PRO] + [Z.KL + int(t) for t in p] for h, pr in zip(hist, proby) for p in pr]
        T = -(-max(map(len, seq)) // 32) * 32
        x = torch.full((len(seq), T), Z.PAD, dtype=torch.long)
        for i, q in enumerate(seq):
            x[i, T - len(q):] = torch.tensor(q)
        p = []
        c = 64 if T <= 320 else 16  # po 64 (przy długich historiach po 16) ciągów: cała paczka naraz nie mieści się w pamięci karty
        for a in range(0, len(x), c):
            xa = x[a:a + c].to(s.dev)
            zd, mi = Z.polozenia(xa)
            l = s.m(xa, zd, mi, Z.maska_przyczynowa(xa))[0][:, -1]
            p.append(torch.softmax(l[:, [Z.TAK, Z.NIE]].float(), -1)[:, 0].cpu())
        p = torch.cat(p).view(B, K).numpy()
        rozne = np.array([[len(set(q.tolist())) == 6 for q in pr] for pr in proby])
        return np.where(rozne, p, 0.0)

    def ruchy(s, hist):
        out, s.kand = [], []
        ent = lambda p: -(p * np.log2(p + 1e-9) + (1 - p) * np.log2(1 - p + 1e-9))
        L = max(map(len, hist))  # długie historie (tanie pytania): mniejsze paczki o kilku stałych rozmiarach (karta Maca trzyma osobną pamięć na każdy kształt)
        kaw = min(s.kaw, 32 if L <= 160 else 16 if L <= 320 else 8 if L <= 640 else 4)
        for a in range(0, len(hist), kaw):
            cz = hist[a:a + kaw]
            x, zd, hl, pam = s._prefiks(cz + [[Z.START]] * (kaw - len(cz)))
            if s.tryb != "stary":
                with torch.no_grad():
                    p_pyt = torch.softmax(s.m.gl(hl[:len(cz)])[:, [Z.PYT, Z.PRO]].float(), -1)[:, 0].cpu().numpy()
            kp, pp = s._probki(x, zd, pam, Z.PRO)
            kq, pq = s._probki(x, zd, pam, Z.PYT)
            kp, pp = kp[:len(cz)], pp[:len(cz)]
            if s.wyobraznia:
                ke = s._probki(x, zd, pam, Z.PRZ)[0][:len(cz)]
                kw = np.concatenate([ke, np.roll(ke, 1, 1)], 2)
                del pam
                kp, pp = np.concatenate([kp, kw], 1), np.concatenate([pp, s._ocen(cz, kw)], 1)
            for i in range(len(cz)):
                s.kand.append((kp[i], pp[i]))
                if s.tryb != "stary":
                    zak = zadane_w_rundzie(cz[i]) if s.tryb == "p1b" else set()
                    q = next((k for k in range(len(kq[i])) if tuple(kq[i, k].tolist()) not in zak), None) if s.rng.random() < p_pyt[i] else None
                    out.append(("pytanie", kq[i, q]) if q is not None else ("gotowe", kp[i, int(pp[i].argmax())].reshape(2, 3)))
                    continue
                j, q, e = int(pp[i].argmax()), int(ent(pq[i]).argmax()), int(ent(pp[i]).argmax())
                dosc = pytan_z_rzedu(cz[i]) >= s.MAX_PYT
                if pp[i, j] >= s.tau or dosc:
                    out.append(("gotowe", kp[i, j].reshape(2, 3)))
                elif ent(pp[i, e]) >= ent(pq[i, q]):
                    out.append(("gotowe", kp[i, e].reshape(2, 3)))
                else:
                    out.append(("pytanie", kq[i, q]))
            if s.dev.type == "mps":
                torch.mps.empty_cache()
        return out


def zadane_w_rundzie(h):
    """Trójki zapytane od ostatniego przykładu (ten sam przykład = ta sama plansza; nowy przykład albo nowe prawo zaczyna rundę od nowa).
    Czyta same znaczniki, więc działa też na zapisie bez znaków lampy (test lampy „ukryta”)."""
    out = set()
    for i, t in enumerate(h):
        if t == Z.PRZ:
            out = set()
        elif t == Z.PYT:
            out.add(tuple(int(q) - Z.KL for q in h[i + 1:i + 4]))
    return out


def pytan_z_rzedu(h):
    n = 0
    for t in reversed(h):
        if t in (Z.PRO, Z.PRZ):
            break
        n += t == Z.PYT
    return n


def pole_z_zapisu(x, budzet=30):
    """Pole policzone z samego zapisu (3 trafione próby z rzędu według lamp w zapisie) — dla kontroli D po przemieszaniu lamp."""
    x, ruch, seria, i = np.asarray(x), 0, 0, 1
    while i < len(x):
        n = Z.ILE[int(x[i])]
        if x[i] == Z.PRZ:
            i += 1 + n
            continue
        ruch += 1
        if i + 1 + n < len(x) and x[i] == Z.PRO:
            seria = seria + 1 if x[i + 1 + n] == Z.TAK else 0
            if seria == 3:
                return (budzet - ruch + 1) / budzet
        i += 2 + n
    return 0.0


def nagroda2(x, pole):
    """Nagroda 2 (od 2026-12-12): każde zwycięstwo warte więcej niż dowolna przegrana — zwycięstwo 0,5 + 0,5 × pole (0,52–1), przegrana 0,4 × odsetek trafionych prób (0–0,4)."""
    return 0.5 + 0.5 * pole if pole > 0 else 4 / 3 * nagroda(x, 0.0)


def nagroda(x, pole):
    """Wynik całego epizodu: pole, gdy kryterium; inaczej 0,3 × odsetek trafionych prób (bez kary za odpowiedzi na pytania)."""
    if pole > 0:
        return pole
    x = np.asarray(x)
    i = np.flatnonzero(x == Z.PRO)
    i = i[i + 7 < len(x)]  # zapis obcięty do DL znaków
    return 0.3 * float(np.mean(x[i + 7] == Z.TAK)) if len(i) else 0.0


def graj(G, pr, nowy_przyklad, budzet=30, koszt=1.0, limit=None):
    """Wspólna pętla gry. Próba kosztuje 1 ruch budżetu, pytanie `koszt` (kierunek 3: 1, 0,5 albo 0); niezależnie od kosztu najwyżej `limit`
    interakcji ze światem (domyślnie 2 × budżet). Kryterium = budżet zużyty do 3. trafienia z rzędu; pole = (budżet − zużyty + 1) / budżet.
    Przy koszcie 1 identyczne z dotychczasową grą."""
    limit = limit or 2 * budzet
    e = [nowy_przyklad(i, 0) for i in range(len(pr))]
    hist = [[Z.START] + Z.znaki("przyklad", x) for x in e]
    seria, proby, kryt, pyt, zuz, inter = ([0] * len(pr) for _ in range(6))
    kryt = [None] * len(pr)
    akt = list(range(len(pr)))
    while akt:
        for i, (rodzaj, co) in zip(akt, G.ruchy([hist[i] for i in akt])):
            co = np.asarray(co)
            lampa = bool(pr[i].rzedy(co[None], e[i])[0]) if rodzaj == "pytanie" else bool(pr[i].plansze(np.vstack([e[i], co])[None])[0])
            hist[i] += Z.znaki(rodzaj, co, lampa)
            inter[i] += 1
            if rodzaj == "pytanie":
                pyt[i] += 1; zuz[i] += koszt
                continue
            zuz[i] += 1
            seria[i], proby[i] = (seria[i] + 1 if lampa else 0), proby[i] + 1
            if seria[i] == 3:
                kryt[i] = zuz[i]
            else:
                e[i] = nowy_przyklad(i, proby[i])
                hist[i] += Z.znaki("przyklad", e[i])
        akt = [i for i in akt if kryt[i] is None and zuz[i] + 1e-9 < budzet and inter[i] < limit]
    return [dict(historia=x, kryterium=c, pole=0.0 if c is None else (budzet - c + 1) / budzet, pytan=q, interakcji=n) for x, c, q, n in zip(hist, kryt, pyt, inter)]


def gra_puli(G, h, e_bank, rng, budzet=30, koszt=1.0):
    """Gra na prawach z puli; przykłady z banku praw treningowych (losowanie przykładu planszy na świeżo trwa do 0,15 s, a słaba sieć zużywa ich setki)."""
    P = M.przestrzen()
    pr = [P.prawo(int(q)) for q in h]
    w = graj(G, pr, lambda i, n: E3.daj_przyklad(pr[i], e_bank[i], rng), budzet, koszt)
    return [(g["historia"], g["pole"]) for g in w]


def gra_test(rot, lista, G, koszt, budzet=30):
    """Ocena z kosztem pytania: te same prawa i przykłady co PRAC_E3.gra (numer gry → przykłady)."""
    P = M.przestrzen()
    pr = [E3.B.G_PLUS_B[h] if k == "G+" else P.prawo(h) for k, h, _ in lista]
    w = graj(G, pr, lambda i, n: M.E.przyklad(pr[i], rot * 1000 + lista[i][2], 0, n), budzet, koszt)
    for g, (k, h, _) in zip(w, lista):
        g.update(warstwa=k, h=h)
    return w


def gra_wlasna(m, rot, N, budzet, seed, runda, dev, pomieszane=False, stan=None, zapisz=None, nagr="1", tryb="stary", koszt=1.0):
    """Sieć gra sama na prawach z puli; zwraca zapisy z wagami ruchów = wynik całego epizodu (ważenie AWR) i średnie pole.
    pomieszane (kontrola D): lampy w zapisach mieszane PRZED policzeniem nagrody i wag — wynik prawdziwej gry nie przecieka do treningu.
    stan / zapisz: wznawianie — (zapisy, stan losowania, licznik ruchów) i funkcja wołana co ok. 15 min."""
    h, eb = pula_N(rot, N, seed)
    G, rng, out, n = Gracz(m, kawalek=32, seed=seed * 100 + runda, tryb=tryb), np.random.default_rng([rot, seed, runda, 15]), [], 0
    if stan is not None:
        out, n = stan[0], stan[2]
        rng.bit_generator.state = stan[1]
    t = time.time()
    while n < budzet:
        j = rng.integers(len(h), size=256)
        for x, pole in gra_puli(G, h[j], eb[j], rng, koszt=koszt):
            out.append((np.array(x[:DL], np.int8), pole))
            n += ruchow(x[:DL])
            if n >= budzet:
                break
        if zapisz is not None and time.time() - t > ZAPIS_CO:
            zapisz((out, rng.bit_generator.state, n)); t = time.time()
    return wazone(out, pomieszane, rng, nagr)


def wazone(out, pomieszane, rng, nagr="1"):
    """[(zapis, pole prawdziwe)] → [(zapis, wagi)], średnia nagroda. Przy kontroli D lampy mieszane NAJPIERW, a nagroda i wagi liczone z zapisu po
    przemieszaniu (do 2026-12-12 wagi liczono z prawdziwych wyników, więc informacja o sukcesie przeciekała do D)."""
    X, fn = [x for x, _ in out], nagroda2 if nagr == "2" else nagroda
    if pomieszane:
        X = [x for x, _ in pomieszaj([(x, None) for x in X], rng)]
        R = np.array([fn(x, pole_z_zapisu(x)) for x in X])
    else:
        R = np.array([fn(x, p) for x, p in out])
    a = np.exp(np.clip((R - R.mean()) / max(R.std(), 0.05), -5, 2))
    a = a / a.mean()
    return [(x, wagi(x, maska_gry(x), ai)) for x, ai in zip(X, a)], float(R.mean())


def pomieszaj(D, rng):
    """Kontrola D: odpowiedzi lampy przemieszane między wszystkimi miejscami w nowej porcji danych (częstość TAK bez zmian)."""
    X = [x.copy() for x, _ in D]
    pozycje = [(i, j) for i, x in enumerate(X) for j in np.flatnonzero((x == Z.TAK) | (x == Z.NIE))]
    wart = rng.permutation([X[i][j] for i, j in pozycje])
    for (i, j), v in zip(pozycje, wart):
        X[i][j] = v
    return [(x, w) for x, (_, w) in zip(X, D)]


def strata(m, x, w):
    zd, mi = Z.polozenia(x)
    l = m(x, zd, mi, None)[0]
    ce = F.cross_entropy(l[:, :-1].reshape(-1, Z.V), x[:, 1:].reshape(-1), reduction="none").view(x.shape[0], -1)
    lam = ((x[:, 1:] == Z.TAK) | (x[:, 1:] == Z.NIE)).float()
    return (ce * w[:, 1:]).sum() / w[:, 1:].sum().clamp(min=1e-6), (ce * lam).sum() / lam.sum().clamp(min=1)


def ucz(m, opt, D, od, ile, kroki, u, rng, dev, log, alias=None, zapisz=None):
    """ile kroków na danych D (lista (x, w)); paczki z gier o podobnej długości, długość w górę do wielokrotności 32 (stałe kształty dla karty)."""
    dl = np.array([len(x) for x, _ in D])
    T = np.minimum(-(-dl // 32) * 32, DL)
    hist, t_zap = [], time.time()
    for krok in range(od, od + ile):
        for g in opt.param_groups:
            g["lr"] = u["lr"] * min(1, (krok + 1) / 200) * 0.5 * (1 + np.cos(np.pi * krok / kroki))
        t = int(T[rng.integers(len(D))])
        kand = np.flatnonzero(T == t)
        i = rng.choice(kand, min(len(kand), max(1, u["wsad"] // t)), replace=False)
        x, w = np.zeros((len(i), t), np.int64), np.zeros((len(i), t), np.float32)
        for r, q in enumerate(i):
            x[r, :dl[q]], w[r, :dl[q]] = D[q][0][:t], D[q][1][:t]
        if alias is not None:  # ramię AL: każdy zapis z losowo przemianowanymi wartościami (kolory, kształty, rozmiary) — jak M2 / MLC
            x = np.take_along_axis(alias[rng.integers(len(alias), size=len(i))], x, 1)
        m.train()
        st, sl = strata(m, torch.tensor(x, device=dev), torch.tensor(w, device=dev))
        opt.zero_grad(); st.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        hist.append((float(st.detach()), float(sl.detach())))
        if zapisz is not None and time.time() - t_zap > ZAPIS_CO:
            zapisz(krok + 1); t_zap = time.time()
        if (krok + 1) % 250 == 0 or krok + 1 == od + ile:
            h = np.array(hist[-250:])
            log(f"  krok {krok + 1}: strata {h[:, 0].mean():.3f}, lampa {h[:, 1].mean():.3f}")
    return hist


def lista_testu(rot, h, n):
    """Warstwy T1–T4 i G⁺ jak w etapie 3 (te same numery gier = te same przykłady co u uczniów odniesienia); T0 = prawa z puli."""
    t = [x for x in E3.prawa_testowe(rot, n) if x[0] != "T0"]
    return [("T0", int(h[i % len(h)]), 5000 + i) for i in range(n)] + t


def ocena(m, rot, h, n, dev, tryb="stary", koszt=None):
    """koszt None: dotychczasowa gra (PRAC_E3.gra); liczba: gra z kosztem pytania (kierunek 3)."""
    G = Gracz(m, kawalek=32, seed=7, tryb=tryb)
    w = E3.gra(rot, lista_testu(rot, h, n), lambda akt, hist, e: G.ruchy(hist)) if koszt is None else gra_test(rot, lista_testu(rot, h, n), G, koszt)
    t = E3.podsumuj(w)
    for k, v in t.items():
        x = [g for g in w if g["warstwa"] == k]
        v["ruchow_do_kryterium"] = float(np.mean([31 if g["kryterium"] is None else g["kryterium"] for g in x]))  # 31 = nie doszła w 30 (wynik cenzurowany)
    return t, w


def bieg(ramie, N, seed, rot=2, male=False, dev=None, nagr="1", tryb="stary", start=None, koszt=None, **zmiany):
    """Jedna komórka (ramię × pula × ziarno × rotacja). Stan zapisywany co ok. 15 min do .ckpt; ponowne uruchomienie wznawia."""
    u = dict(MALE if male else USTAW, **{k: v for k, v in zmiany.items() if v is not None})
    dev = dev or urzadzenie()
    if dev == "mps":
        torch.mps.set_per_process_memory_fraction(0.5)
    OUT.mkdir(parents=True, exist_ok=True)
    nazwa = f"r{rot}_{ramie}_N{N}_s{seed}" + ("_male" if male else "") + ("" if u["ruchow"] == USTAW["ruchow"] or male else f"_b{u['ruchow'] // 1000}k") \
        + ("_n2" if nagr == "2" else "") + ("" if tryb == "stary" else f"_{tryb}") + (f"_z{Path(start).stem.split('_')[1]}" if start else "") + ("" if koszt is None else f"_k{str(koszt).replace('.', '')}")
    if (OUT / f"{nazwa}.json").exists():
        print(nazwa, "już policzone", flush=True)
        return json.loads((OUT / f"{nazwa}.json").read_text())
    logf = open(OUT / f"{nazwa}.log", "a")

    def log(*a):
        print(nazwa, *a, flush=True)
        print(*a, file=logf, flush=True)
    t0 = time.time(); M.przestrzen()
    h, _ = pula_N(rot, N, seed)
    rng = np.random.default_rng([rot, seed, 16])
    torch.manual_seed(seed)
    m = Z.Mozg(d=u["d"], warstw=u["warstw"], glow=u["glow"]).to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=u["lr"], weight_decay=0.01, betas=(0.9, 0.98))
    if start and not (OUT / f"{nazwa}.ckpt").exists():
        m.load_state_dict(torch.load(start, weights_only=False)["stan"])  # kontrola C→C / C→A: ten sam stan startowy
    alias = None
    if ramie == "AL":
        per = E3.zamiany()[0]
        alias = np.concatenate([np.tile(np.arange(Z.KL), (len(per), 1)), per + Z.KL], 1)
    ck = OUT / f"{nazwa}.ckpt"
    if ck.exists():
        S = torch.load(ck, weights_only=False)
        m.load_state_dict(S["m"]); opt.load_state_dict(S["opt"]); rng.bit_generator.state = S["rng"]
        zap, D, postep = S["zap"], S["D"], S["postep"]
        log(f"wznowienie: {postep['r']=} {postep['krok']=} gra w toku: {postep['gra'] is not None}")
    else:
        zap = dict(ramie=ramie, N=N, praw_w_puli=len(h), seed=seed, rot=rot, ustawienia=u, urzadzenie=dev, nagroda=nagr, tryb=tryb, start=start, koszt_pytania=koszt, rundy=[])
        postep = dict(r=0, krok=0, gra=None)
        if ramie in ("B", "C"):
            D = dane_cudze(rot, N, seed, ramie, u["ruchow"])
        elif start:  # C→A: od pierwszej rundy własne gry modelu startowego
            D = gra_wlasna(m, rot, N, u["ruchow"] // u["rund"], seed, 0, dev, nagr=nagr, tryb=tryb, koszt=1.0 if koszt is None else koszt)[0]
        else:  # runda 0: losowe eksperymenty (CA: eksperymenty gracza bayesowskiego, czyli start z C)
            D = dane_cudze(rot, N, seed, "C" if ramie == "CA" else "B", u["ruchow"] // u["rund"])
            D = pomieszaj(D, rng) if ramie == "D" else D
        zap["rundy"].append(dict(runda=0, ruchow=sum(ruchow(x) for x, _ in D), epizodow=len(D), pole_wlasne=None))

    def zapisz(**zm):
        postep.update(zm)
        torch.save(dict(m={k: v.cpu() for k, v in m.state_dict().items()}, opt=opt.state_dict(), rng=rng.bit_generator.state, zap=zap, D=D, postep=postep), str(ck) + ".tmp")
        os.replace(str(ck) + ".tmp", ck)
    if ramie in ("B", "C"):
        ucz(m, opt, D, postep["krok"], u["kroki"] - postep["krok"], u["kroki"], u, rng, dev, log, zapisz=lambda k: zapisz(krok=k))
    else:
        na_runde, kr = u["ruchow"] // u["rund"], u["kroki"] // u["rund"]
        for r in range(postep["r"], u["rund"]):
            if postep["gra"] is None:
                od = max(postep["krok"], r * kr)
                ucz(m, opt, D, od, (r + 1) * kr - od, u["kroki"], u, rng, dev, log, alias, zapisz=lambda k: zapisz(krok=k))
                zapisz(krok=(r + 1) * kr)
            if r + 1 < u["rund"]:
                t1 = time.time()
                nowe, pole = gra_wlasna(m, rot, N, na_runde, seed, r + 1, dev, pomieszane=ramie == "D", stan=postep["gra"], zapisz=lambda st: zapisz(gra=st), nagr=nagr, tryb=tryb, koszt=1.0 if koszt is None else koszt)
                D += nowe
                zap["rundy"].append(dict(runda=r + 1, ruchow=sum(ruchow(x) for x, _ in nowe), pole_wlasne=pole, s_gry=time.time() - t1))
                log(f"runda {r + 1}: pole we własnych grach {pole:.3f}" + (" (z lamp po przemieszaniu)" if ramie == "D" else ""))
            zapisz(r=r + 1, gra=None)
    zap["ruchow_w_swiecie"] = int(sum(q["ruchow"] for q in zap["rundy"]))
    zap["kroki"] = u["kroki"]
    torch.save(dict(stan={k: v.cpu() for k, v in m.state_dict().items()}, ust=u), OUT / f"{nazwa}.pt")
    t1 = time.time()
    zap["warstwy"], zap["gry"] = ocena(m, rot, h, u["n_test"], dev, tryb, koszt)
    zap["s_oceny"], zap["s_razem"] = time.time() - t1, time.time() - t0
    (OUT / f"{nazwa}.json").write_text(json.dumps(zap, default=lambda v: v.item() if hasattr(v, "item") else str(v)))
    ck.unlink(missing_ok=True)
    log({k: (round(v["pole"], 3), round(v["ruchow_do_kryterium"], 1), round(v["pytan"], 1)) for k, v in zap["warstwy"].items()}, f"{zap['s_razem'] / 60:.1f} min")
    return zap


# ---------- uczniowie odniesienia na TYCH SAMYCH grach co ramiona ----------
class TrenBezLampN(E3.TrenU):
    """Zna tylko prawa z puli tej komórki i ignoruje lampę (uczy się wyłącznie z przykładów) — główne odniesienie E14."""

    def __init__(s, h, rng):
        s.t, s.e = E3.Tren(h, rng), None
        s.t.reset()

    def wynik(s, *_):
        pass


def _odn(a):
    rot, N, seed, nazwa, el = a
    M.przestrzen()
    rng = np.random.default_rng([rot, el[2], 5])
    u = TrenBezLampN(pula_N(rot, N, seed)[0], rng) if nazwa == "TREN_BEZ_LAMP" else M.ZnawcaK(tryb="eig", tau=0.34, rng=rng)
    st = {}

    def f(akt, hist, es):
        if st:
            u.wynik(st["r"], st["c"], E3.zdarzenia(hist[0])[0][-1][3])
        st["r"], st["c"] = u.akcja(es[0])
        return [(st["r"], st["c"])]
    g = E3.gra(rot, [el], f)[0]
    g.pop("historia")
    return g


def odniesienia(rot, N, seed, n=30, P=8):
    """TREN_BEZ_LAMP (pula tej komórki) na wszystkich grach komórki; BAYES_EIG raz na rotację (warstwy T1–G⁺ nie zależą od puli)."""
    f = OUT / f"odn_r{rot}_N{N}_s{seed}.json"
    if f.exists():
        return json.loads(f.read_text())
    lista = lista_testu(rot, pula_N(rot, N, seed)[0], n)
    out = {}
    with Pool(P) as pool:
        out["TREN_BEZ_LAMP"] = pool.map(_odn, [(rot, N, seed, "TREN_BEZ_LAMP", el) for el in lista], chunksize=1)
        fb = OUT / f"odn_r{rot}_BAYES_EIG.json"
        if not fb.exists():
            fb.write_text(json.dumps(pool.map(_odn, [(rot, N, seed, "BAYES_EIG", el) for el in lista if el[0] != "T0"], chunksize=1), default=lambda v: v.item()))
    out["BAYES_EIG"] = json.loads(fb.read_text())
    f.write_text(json.dumps(out, default=lambda v: v.item() if hasattr(v, "item") else v))
    return out


# ---------- ruchy informacyjne (dokładny posterior na całej gramatyce) ----------
def informacyjnosc(hist, prog=0.05):
    """Dla każdego ruchu: szansa na TAK według ucznia bayesowskiego znającego całą gramatykę, po tej samej historii.
    Ruch informacyjny: szansa w (prog, 1 − prog). Falsyfikacja: wynik przeciwny do bardziej prawdopodobnego (obala to, czego się spodziewano)."""
    P = M.przestrzen()
    w0 = 0.5 ** P.g / np.bincount(P.g, minlength=4)[P.g]
    ev, _ = E3.zdarzenia(hist)
    zyw, e_ost, out = np.arange(len(P.z)), None, []

    def od_przykladu(h, e):
        return h[(P.z[h] == 1) | P.linie(h, [ind(*e)])[:, 0]]
    for rodzaj, e, co, lampa in ev:
        if e_ost is None or not np.array_equal(e, e_ost):
            zyw, e_ost = od_przykladu(zyw, e), e
            if len(zyw) == 0:
                zyw = od_przykladu(np.arange(len(P.z)), e)
        pr = P.linie(zyw, [ind(*co)])[:, 0] if rodzaj == "pytanie" else P.lampa(zyw, np.vstack([e, co]))
        p = float(w0[zyw] @ pr / w0[zyw].sum()) if len(zyw) else 0.5
        out.append((rodzaj, p, bool(lampa)))
        zyw = zyw[pr == lampa]
        if len(zyw) == 0:  # poza gramatyką (G⁺) albo sprzeczność: od nowa, z bieżącym przykładem
            zyw = od_przykladu(np.arange(len(P.z)), e)
    return out


def _info(g):
    M.przestrzen()
    r = informacyjnosc(g["historia"])
    n = len(r)
    inf = [x for x in r if 0.05 < x[1] < 0.95]
    return dict(warstwa=g["warstwa"], ruchow=n, informacyjne=len(inf), falsyfikacje=sum((x[1] >= 0.5) != x[2] for x in inf),
                pytania=sum(x[0] == "pytanie" for x in r), pytania_inf=sum(x[0] == "pytanie" for x in inf))


def info(plik, P=6):
    z = json.loads(Path(plik).read_text())
    with Pool(P) as pool:
        r = pool.map(_info, z["gry"], chunksize=1)
    t = {}
    for k in dict.fromkeys(x["warstwa"] for x in r):
        x = [q for q in r if q["warstwa"] == k]
        s = {c: sum(q[c] for q in x) for c in ("ruchow", "informacyjne", "falsyfikacje", "pytania", "pytania_inf")}
        t[k] = dict(odsetek_informacyjnych=s["informacyjne"] / max(1, s["ruchow"]), falsyfikacji_na_ruch=s["falsyfikacje"] / max(1, s["ruchow"]),
                    odsetek_pytan=s["pytania"] / max(1, s["ruchow"]), pytan_informacyjnych=s["pytania_inf"] / max(1, s["pytania"]))
    z["informacyjnosc"] = t
    Path(plik).write_text(json.dumps(z))
    print(Path(plik).name, {k: (round(v["odsetek_informacyjnych"], 2), round(v["falsyfikacji_na_ruch"], 2), round(v["odsetek_pytan"], 2)) for k, v in t.items()}, flush=True)
    return t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["bieg", "info", "odn"])
    ap.add_argument("plik", nargs="?")
    ap.add_argument("--ramie", choices=["A", "B", "C", "D", "AL", "CA"])
    ap.add_argument("--N", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--rot", type=int, default=2)
    ap.add_argument("--male", action="store_true")
    ap.add_argument("--dev")
    ap.add_argument("--ruchow", type=int)
    ap.add_argument("--kroki", type=int)
    ap.add_argument("--nagroda", default="1", choices=["1", "2"])
    ap.add_argument("--tryb", default="stary", choices=["stary", "p1a", "p1b"])
    ap.add_argument("--koszt", type=float, help="koszt pytania w ruchach budżetu (kierunek 3): 1, 0.5, 0; brak = dotychczasowa gra")
    ap.add_argument("--start", help="wagi startowe (.pt), np. modelu C — kontrola C→C / C→A")
    a = ap.parse_args()
    if a.etap == "bieg":
        bieg(a.ramie, a.N, a.seed, a.rot, a.male, a.dev, a.nagroda, a.tryb, a.start, a.koszt, ruchow=a.ruchow, kroki=a.kroki)
    elif a.etap == "odn":
        odniesienia(a.rot, a.N, a.seed)
    else:
        info(a.plik)
