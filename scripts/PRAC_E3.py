"""Pracownia, etap 3 (tylko symulacja, wersja tekstowa): dane, trening i gra „mózgów”.
  dane    --rot r --pula 300|wszystkie --ep 60000   → logs/PRAC/e3/dane_r{rot}_{pula}.npz (zapisy gier gracza bayesowskiego znającego TYLKO prawa treningowe + 10% gier losowych)
  trening --rot r --wariant M0|M1|M2|M3|M23|M4|POM  → logs/PRAC/e3/mozg_r{rot}_{wariant}.pt
  gra     --rot r --wariant …                       → logs/PRAC/e3/gra_r{rot}_{wariant}.json (warstwy T0–T4, G⁺; po n praw)
Warianty: M0 zwykły (300 praw, stałe nazwy); M1 = M0 + cel „nazwij prawo”; M2 = wszystkie prawa treningowe + w każdym epizodzie losowo zamienione nazwy wartości (meta-uczenie);
M3 = M0 + wejście obiektowe; M23 = M2 + M3; M4 = M23 + cel, a w grze hipotezy mózgu sprawdza kod; POM = M0 na logach z przemieszanymi lampami (kontrola)."""
import argparse
import itertools
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import PRAC_E1 as M  # noqa: E402
from src.learning import mozg as Z  # noqa: E402
from src.sim.pracownia import LIT, N, RODZINY, TR, TYPY, ind  # noqa: E402

B, OUT = M.B, M.LOGI / "e3"
WARIANTY = dict(M0=dict(pula="300"), M1=dict(pula="300", cel=True), M2=dict(pula="wszystkie", alias=True), M3=dict(pula="300", obiekty=True), M23=dict(pula="wszystkie", alias=True, obiekty=True),
                M4=dict(pula="wszystkie", alias=True, obiekty=True, cel=True), POM=dict(pula="300", pomieszane=True))
DL = 320  # najdłuższy zapis [znaki]


# ---------- dane ----------
class Tren:
    """Gracz bayesowski, który zna tylko podane prawa (treningowe): szybki, bo praw jest kilka tysięcy, a nie 2,6 mln."""

    def __init__(s, prawa, rng, tau=0.34, C=6):
        P = M.przestrzen()
        s.h, s.z, s.rng, s.tau, s.C = np.asarray(prawa), P.z[prawa], rng, tau, C
        s.tab = P.linie(s.h, np.arange(len(TR)))
        g = P.g[s.h]
        s.w0 = (0.5 ** g / np.bincount(g, minlength=4)[g]).astype(np.float32)
        s.qtr = np.array(B.QTR)

    def reset(s):
        s.w = s.w0.copy()

    def widzi(s, rodzaj, e, co, lampa):
        if rodzaj == "przyklad":
            ok = (s.z == 1) | s.tab[:, ind(*e)]
        elif rodzaj == "pytanie":
            ok = s.tab[:, ind(*co)] == lampa
        else:
            ok = s._lampa(np.vstack([e, co])) == lampa
        w = s.w * ok
        if w.sum() > 0:
            s.w = w
            return
        s.reset()  # nic z treningu nie pasuje
        if e is not None:
            s.w = s.w * ((s.z == 1) | s.tab[:, ind(*e)])

    def _lampa(s, b):
        w, k = s.tab[:, ind(b[:, 0], b[:, 1], b[:, 2])].all(1), s.tab[:, ind(b[0], b[1], b[2])].all(1)
        return np.where(s.z == 0, w, np.where(s.z == 1, k, w & k))

    def akcja(s, e):
        kand = []
        for _ in range(4):
            if s.w.sum() <= 0:
                s.reset()
            src = s.rng.choice(len(s.w), s.C, p=s.w / s.w.sum())
            for h in dict.fromkeys(src.tolist()):
                x = B.wypelnienie(s.tab[h], int(s.z[h]), e, s.rng)
                if x is None:
                    s.w[h] = 0
                else:
                    kand.append(x)
            if kand:
                break
        if not kand or s.w.sum() <= 0:
            return "gotowe", s.rng.permutation(N)[:6].reshape(2, 3)
        zy = np.flatnonzero(s.w)
        p = s.w / s.w.sum()
        pf = np.array([p @ s._lampa(np.vstack([e, x])) for x in kand])
        if pf.max() >= s.tau:
            return "gotowe", kand[int(pf.argmax())]
        q = s.rng.choice(s.qtr, 300, replace=False)
        pq = p[zy] @ s.tab[np.ix_(zy, q)].astype(np.float32)
        hq, hf = (M.h2(np.clip(x.astype(float), 1e-9, 1 - 1e-9)) for x in (pq, pf))
        hf = hf + 1e-6 * pf
        return ("pytanie", TR[q[int(hq.argmax())]]) if hq.max() > hf.max() + 1e-3 else ("gotowe", kand[int(hf.argmax())])


def epizod(prawo, przyklady, gracz, rng, losowy=False, p_los=0.15):
    """Jedno prawo: znaki i maska „to przewidujemy” (ruchy gracza i lampy; nie: przykłady ani ruchy losowe)."""
    x, w, seria, e = [Z.START], [False], 0, None
    gracz.reset()
    for ruch in range(30):
        if e is None:
            e = daj_przyklad(prawo, przyklady, rng)
            zn = Z.znaki("przyklad", e)
            x += zn; w += [True] + [False] * 3  # znak PRZYKŁAD po próbie jest przewidywalny, klocki przykładu nie
            gracz.widzi("przyklad", e, None, None)
        los = losowy or rng.random() < p_los
        if los:
            rodzaj, co = ("pytanie", rng.permutation(N)[:3]) if not losowy or rng.random() < 0.5 else ("gotowe", rng.permutation(N)[:6].reshape(2, 3))
        else:
            rodzaj, co = gracz.akcja(e)
        lampa = bool(prawo.rzedy(co[None], e)[0]) if rodzaj == "pytanie" else bool(prawo.plansze(np.vstack([e, co])[None])[0])
        zn = Z.znaki(rodzaj, co, lampa)
        x += zn; w += [not los] * (len(zn) - 1) + [True]
        if not losowy:
            gracz.widzi(rodzaj, e, co, lampa)
        if rodzaj == "gotowe":
            seria, e = (seria + 1 if lampa else 0), None
            if seria == 3:
                break
        if len(x) > DL - 13:
            break
    return x, w


N_PRZ = 120  # tyle przykładów ma w banku prawo o zakresie „plansza” (tam losowanie trwa dziesiątki ms); przy wierszach i kolumnach przykład jest losowany na świeżo.
# Do 2026-12-11 KAŻDE prawo miało tylko 12 przykładów: mózg mógł wykuć „przykład → prawo” (strata lampy M1 spadła poniżej najlepszej możliwej) zamiast uczyć się gry.


def _bank(a):
    """[(prawo, przykłady [N_PRZ, 3] dla zakresu plansza albo None)] — tylko prawa, dla których runda da się ułożyć."""
    P, out = M.przestrzen(), []
    for h in a:
        pr, rng, e = P.prawo(h), np.random.default_rng([9, int(h)]), None
        if pr.przyklad(rng) is None:
            continue
        if P.z[h] == 2:
            x = [pr.przyklad(rng) for _ in range(N_PRZ)]
            x = [y for y in x if y is not None]
            e = np.array((x * N_PRZ)[:N_PRZ])
        out.append((h, e))
    return out


def bank(rot, P=8):
    f = OUT / f"bank2_r{rot}.npz"
    if not f.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        h = np.flatnonzero(M.warstwy(rot)[0] == 0).tolist()
        with Pool(P) as pool:
            r = list(itertools.chain.from_iterable(pool.imap(_bank, [h[a:a + 5] for a in range(0, len(h), 5)])))
        np.savez_compressed(f, h=np.array([x[0] for x in r]), e=np.array([x[1] if x[1] is not None else np.full((N_PRZ, 3), -1) for x in r]))
    d = np.load(f)
    return d["h"], d["e"]


def daj_przyklad(prawo, bank_e, rng):
    """Świeży przykład: plansza — z banku; wiersz — dowolna trójka spełniająca regułę (rozwiązywalność nie zależy od przykładu); kolumna — losowany do skutku."""
    if prawo.z == 2:
        return bank_e[rng.integers(len(bank_e))]
    if prawo.z == 0:
        return TR[rng.choice(prawo.idx)]
    e = None
    while e is None:
        e = prawo.przyklad(rng)
    return e


def pula(rot, nazwa):
    h, e = bank(rot)
    i = np.sort(np.random.default_rng([rot, 31]).permutation(len(h))[:int(nazwa)]) if nazwa != "wszystkie" else np.arange(len(h))
    return h[i], e[i]


_g = {}


def porcja(a):
    rot, nazwa, seed, n = a
    if (rot, nazwa) not in _g:
        _g[rot, nazwa] = pula(rot, nazwa)
    (pr, prz), rng, P = _g[rot, nazwa], np.random.default_rng([rot, seed, 41]), M.przestrzen()
    gr = Tren(pr, rng)
    out = []
    for i in range(n):
        j = int(rng.integers(len(pr)))
        h = int(pr[j])
        out.append((h, *epizod(P.prawo(h), prz[j], gr, rng, losowy=rng.random() < 0.1)))
    return out


def dane(rot, nazwa, ep, P=8):
    f = OUT / f"dane_r{rot}_{nazwa}{'' if ep == 60000 else f'_{ep // 1000}k'}_v2.npz"
    if f.exists():
        return f
    OUT.mkdir(parents=True, exist_ok=True)
    bank(rot, P)
    t0, n = time.time(), 250
    with Pool(P) as pool:
        cz = list(itertools.chain.from_iterable(pool.imap(porcja, [(rot, nazwa, s, n) for s in range(ep // n)])))
    X, W, Hh = np.zeros((len(cz), DL), np.int8), np.zeros((len(cz), DL), bool), np.array([c[0] for c in cz])
    for i, (_, x, w) in enumerate(cz):
        X[i, :len(x)], W[i, :len(w)] = x[:DL], w[:DL]
    np.savez_compressed(f, X=X, W=W, h=Hh)
    d = (X != 0).sum(1)
    print(f"{f.name}: {len(cz)} epizodów, {len(np.unique(Hh))} praw, średnio {d.mean():.0f} znaków (max {d.max()}), zakończone 3 trafieniami {np.mean([c[1][-8] == Z.PRO and c[1][-1] == Z.TAK for c in cz]):.2f}, {time.time() - t0:.0f} s", flush=True)
    return f


# ---------- zamiana nazw (meta-uczenie) ----------
def zamiany():
    """[288, 24] zamiana typów i [288, K] odpowiadająca jej zamiana literałów (żeby cel „nazwij prawo” pozostał prawdziwy)."""
    per = [np.array([int(np.flatnonzero((TYPY == [a[t[0]], b[t[1]], c[t[2]]]).all(1))[0]) for t in TYPY]) for a in itertools.permutations(range(4)) for b in itertools.permutations(range(3)) for c in itertools.permutations(range(2))]
    gdzie = {LIT[l].tobytes(): l for l in range(len(LIT))}
    lit = []
    for p in per:
        odw = np.argsort(p)  # literał l po zamianie jest prawdziwy na trójce (x, y, z), gdy l był prawdziwy na trójce sprzed zamiany
        i = ind(odw[TR[:, 0]], odw[TR[:, 1]], odw[TR[:, 2]])
        lit.append([gdzie[LIT[l][i].tobytes()] for l in range(len(LIT))])
    return np.array(per), np.array(lit)


# ---------- trening ----------
def trening(rot, wariant, kroki=4000, ep=60000, d=256, wsad=12000, lr=6e-4, seed=0, log=print, dopisek=""):
    ust, dev = WARIANTY[wariant], "mps"
    torch.mps.set_per_process_memory_fraction(0.5)
    f = OUT / f"mozg_r{rot}_{wariant}{dopisek}.pt"
    z = np.load(dane(rot, ust["pula"], ep))
    X, W, h = z["X"].astype(np.int64), z["W"], z["h"]
    rng = np.random.default_rng([seed, 51])
    if ust.get("pomieszane"):  # kontrola: odpowiedzi lampy przemieszane między wszystkimi miejscami (częstość TAK bez zmian)
        m = (X == Z.TAK) | (X == Z.NIE)
        X[m] = rng.permutation(X[m])
    P, dl = M.przestrzen(), (X != 0).sum(1)
    cel = ust.get("cel", False)
    per, plit = zamiany() if ust.get("alias") else (None, None)
    tab_per = None
    if per is not None:
        tab_per = np.concatenate([np.tile(np.arange(Z.KL), (len(per), 1)), per + Z.KL], 1)
    torch.manual_seed(seed)
    m = Z.Mozg(d=d, obiekty=ust.get("obiekty", False), cel=cel).to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=0.01, betas=(0.9, 0.98))
    kolej = np.argsort(dl + rng.random(len(dl)))
    val = set(rng.choice(len(X), 500, replace=False).tolist())
    kolej = np.array([i for i in kolej if i not in val])
    paczki, dlp = [], {}  # stałe kształty paczek (karta Maca kompiluje każdy nowy kształt osobno): długość w górę do progu, stała liczba gier na próg
    od = 0
    for prog in (64, 96, 128, 192, DL):
        gr = [int(q) for q in kolej if od < dl[q] <= prog]
        n = wsad // prog
        rng.shuffle(gr)
        for q in range(0, len(gr) - n + 1, n):
            paczki.append(np.array(gr[q:q + n])); dlp[len(paczki) - 1] = prog
        od = prog

    def daj(i, T=DL, zam=True):
        x, w, lit, zak = X[i, :T].copy(), W[i, :T], None, None
        pr = np.full(len(i), -1)
        if per is not None and zam:
            pr = rng.integers(len(per), size=len(i))
            x = np.take_along_axis(tab_per[pr], x, 1)
        if cel:
            lit = np.zeros((len(i), len(LIT)), np.float32)
            for r, (q, p) in enumerate(zip(h[i], pr)):
                for l in (P.i[q], P.j[q], P.k[q]):
                    if l >= 0:
                        lit[r, plit[p, l] if p >= 0 else l] = 1
            lit, zak = torch.tensor(lit, device=dev), torch.tensor(P.z[h[i]].astype(np.int64), device=dev)
        return torch.tensor(x, device=dev), torch.tensor(w, device=dev), (lit, zak) if cel else None

    t0, krok, hist, sr = time.time(), 0, [], []
    while krok < kroki:
        for j in rng.permutation(len(paczki)):
            u = krok / kroki
            if u >= 1:
                break
            for g in opt.param_groups:
                g["lr"] = lr * min(1, (krok + 1) / 300) * 0.5 * (1 + np.cos(np.pi * u))
            m.train()
            st, inf = Z.strata(m, *daj(paczki[j], dlp[j]))
            opt.zero_grad(); st.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
            opt.step()
            sr.append(st.detach()); krok += 1
            if krok % 250 == 0:
                m.eval()
                with torch.no_grad():
                    vi = np.array(sorted(val, key=lambda q: dl[q]))
                    v = [Z.strata(m, *daj(vi[q:q + 25], zam=False))[1] for q in range(0, 500, 25)]
                r = dict(krok=krok, min=round((time.time() - t0) / 60, 2), strata=float(torch.stack(sr).mean()), **{k: float(np.mean([float(q[k]) for q in v])) for k in v[0]})
                sr = []
                hist.append(r)
                assert np.isfinite(r["strata"]), f"{wariant}: trening się rozsypał w kroku {krok}"
                log(wariant, r, flush=True)
    torch.save(dict(stan={k: v.cpu() for k, v in m.state_dict().items()}, d=d, wariant=wariant, rot=rot, kroki=krok, minut=(time.time() - t0) / 60, hist=hist, seed=seed, parametry=sum(p.numel() for p in m.parameters())), f)
    log(f"koniec treningu {wariant} r{rot}: {krok} kroków, {sum(p.numel() for p in m.parameters()) / 1e6:.2f} mln parametrów", flush=True)


def wczytaj(rot, wariant, dev="mps"):
    torch.mps.set_per_process_memory_fraction(0.5)
    z = torch.load(OUT / f"mozg_r{rot}_{wariant}.pt", weights_only=False)
    wariant = z["wariant"]
    m = Z.Mozg(d=z["d"], obiekty=WARIANTY[wariant].get("obiekty", False), cel=WARIANTY[wariant].get("cel", False))
    m.load_state_dict(z["stan"])
    return m.to(dev).eval()


# ---------- gra ----------
def prawa_testowe(rot, n, ktore="test"):
    """[(warstwa, numer prawa albo numer G⁺, numer gry)] — po n z każdej warstwy; te same filtry co w etapie 1."""
    P, rng = M.przestrzen(), np.random.default_rng([rot, 61])
    et, ip, il = M.warstwy(rot)
    w = "" if ktore == "test" else "wal_"
    kod = {"T0": "trening", "T1": w + "T1", "T2": w + "T2", "T3a": w + "T3a", "T3b": "T3b", "T4": w + "T4"}
    out = []
    for k, e in kod.items():
        maska = np.isin(np.arange(len(et)), pula(rot, "300")[0]) if k == "T0" else (et == B.ETYKIETY.index(e)) & {"T4": P.g <= 2, "T3b": ip > 0, "T2": il > 0}.get(k, True)
        kom, got = np.flatnonzero(maska), []
        for h in rng.permutation(kom):
            if P.prawo(h).przyklad(np.random.default_rng([rot, 98, int(h)])) is not None:
                got.append(int(h))
            if len(got) == n:
                break
        out += [(k, h) for h in got]
    out += [("G+", i % len(B.G_PLUS_B)) for i in range(n)]
    return [(k, h, i) for i, (k, h) in enumerate(out)]


def gra(rot, lista, ruchy_f, budzet=30):
    """Gra wszystkich praw naraz. ruchy_f(hist, rundy, aktywne) → ruchy; przykłady rund zależą tylko od (rot, numer gry, numer próby)."""
    P = M.przestrzen()
    pr = [B.G_PLUS_B[h] if k == "G+" else P.prawo(h) for k, h, _ in lista]
    prz = lambda i, n: M.E.przyklad(pr[i], rot * 1000 + lista[i][2], 0, n)
    e = [prz(i, 0) for i in range(len(pr))]
    hist = [[Z.START] + Z.znaki("przyklad", x) for x in e]
    seria, proby, kryt, pyt = ([0] * len(pr) for _ in range(4))
    kryt = [None] * len(pr)
    akt = list(range(len(pr)))
    for ruch in range(1, budzet + 1):
        R = ruchy_f(akt, [hist[i] for i in akt], [e[i] for i in akt])
        for i, (rodzaj, co) in zip(akt, R):
            co = np.asarray(co)
            lampa = bool(pr[i].rzedy(co[None], e[i])[0]) if rodzaj == "pytanie" else bool(pr[i].plansze(np.vstack([e[i], co])[None])[0])
            hist[i] += Z.znaki(rodzaj, co, lampa)
            if rodzaj == "pytanie":
                pyt[i] += 1
                continue
            seria[i], proby[i] = (seria[i] + 1 if lampa else 0), proby[i] + 1
            if seria[i] == 3:
                kryt[i] = ruch
            else:
                e[i] = prz(i, proby[i])
                hist[i] += Z.znaki("przyklad", e[i])
        akt = [i for i in akt if kryt[i] is None]
        if not akt:
            break
    return [dict(warstwa=k, h=h, kryterium=c, pole=0.0 if c is None else (budzet - c + 1) / budzet, pytan=q, historia=hi) for (k, h, _), c, q, hi in zip(lista, kryt, pyt, hist)]


def zdarzenia(hist):
    """Ciąg znaków → lista (rodzaj, przykład, klocki, lampa) bez samych przykładów oraz bieżący przykład i wszystkie przykłady."""
    ev, prz, i = [], [], 1
    while i < len(hist):
        n = Z.ILE[hist[i]]
        kl = np.array(hist[i + 1:i + 1 + n]) - Z.KL
        if hist[i] == Z.PRZ:
            prz.append(kl); i += 1 + n
        else:
            ev.append(("pytanie" if hist[i] == Z.PYT else "gotowe", prz[-1], kl if n == 3 else kl.reshape(2, 3), hist[i + 1 + n] == Z.TAK)); i += 2 + n
    return ev, prz


def zgodne(h, ev, prz):
    """Które z praw h (numery w pełnej gramatyce) nie kłócą się z historią."""
    P, ok = M.przestrzen(), np.ones(len(h), bool)
    for e in prz:
        ok[ok] &= (P.z[h[ok]] == 1) | P.linie(h[ok], [ind(*e)])[:, 0]
    for rodzaj, e, co, lampa in ev:
        i = np.flatnonzero(ok)
        ok[i] = (P.linie(h[i], [ind(*co)])[:, 0] == lampa) if rodzaj == "pytanie" else (P.lampa(h[i], np.vstack([e, co])) == lampa)
    return ok


class M4:
    """Mózg proponuje, kod sprawdza: 2000 praw z całej gramatyki najlepiej ocenionych przez mózg → zostają zgodne z historią → ruch jak u ucznia bayesowskiego z wagami mózgu.
    Gdy żadna propozycja nie przetrwa: przegląd gramatyki od najkrótszych praw (w obrębie głębokości w losowej kolejności)."""

    def __init__(s, gracz, rng, tau=0.34, n=2000, obca=False):
        """obca: kontrola — mózg dostaje historię INNEJ gry, kod nadal sprawdza na właściwej."""
        P, s.obca = M.przestrzen(), obca
        s.g, s.rng, s.tau, s.n, s.licz = gracz, rng, tau, n, dict(ruchow=0, sprawdzonych=0, przeglad=0)
        s.L = np.stack([P.i, P.j, P.k]).astype(np.int32)
        s.L[s.L < 0] = len(LIT)
        s.kolej = np.concatenate([rng.permutation(np.flatnonzero(P.g == g)) for g in (1, 2, 3)])

    def ruchy(s, hist, es):
        P, out = M.przestrzen(), []
        lit, zak = s.g.prawo(hist if not s.obca else hist[1:] + hist[:1])
        for x, l, z, e in zip(hist, lit, zak, es):
            ev, prz = zdarzenia(x)
            oc = np.append(l, 0.0)[s.L].sum(0) + (z - np.log(np.exp(z).sum()))[P.z]
            naj = np.argpartition(-oc, s.n)[:s.n]
            naj = naj[zgodne(naj, ev, prz)]
            s.licz["ruchow"] += 1; s.licz["sprawdzonych"] += s.n
            w = None if len(naj) == 0 else np.exp(oc[naj] - oc[naj].max())
            a = 0
            while len(naj) == 0 and a < len(s.kolej):
                cz = s.kolej[a:a + 50000]
                naj, a = cz[zgodne(cz, ev, prz)][:64], a + 50000
                s.licz["sprawdzonych"] += len(cz); s.licz["przeglad"] += a == 50000
                w = np.ones(len(naj))
            if len(naj) == 0:
                out.append(("gotowe", s.rng.permutation(N)[:6].reshape(2, 3)))
                continue
            t = Tren(naj, s.rng, s.tau)
            t.w0 = w.astype(np.float32)
            t.reset()  # kopia: gracz zeruje wagi praw, których przy tym przykładzie nie da się spełnić
            out.append(t.akcja(e))
        return out


class TrenU:
    """Uczeń odniesienia: bayesowski, zna TYLKO prawa treningowe (sufit tego, co da się przejąć z danych bez uogólniania)."""

    def __init__(s, rot, rng):
        s.t, s.e = Tren(pula(rot, "wszystkie")[0], rng), None
        s.t.reset()

    def akcja(s, e):
        if e is not s.e:
            s.e = e
            s.t.widzi("przyklad", e, None, None)
        return s.t.akcja(e)

    def wynik(s, rodzaj, co, lampa):
        s.t.widzi(rodzaj, s.e, co, lampa)


def bayes_prior(rot, rng):
    """Kontrola dla M4: dokładny uczeń bayesowski na CAŁEJ gramatyce, ale z nastawieniem policzonym z praw treningowych (częstość głębokości, zakresu i każdego literału;
    wygładzone o 0,5) — bez sieci. Jeśli dorówna M4, to M4 niczego nie zyskuje na czytaniu historii przez mózg."""
    u = M.ZnawcaK(tryb="eig", tau=0.34, rng=rng)
    P, h = u.P, pula(rot, "wszystkie")[0]
    L = np.stack([P.i, P.j, P.k]).astype(int)
    cz = np.bincount(L[:, h][L[:, h] >= 0], minlength=len(LIT)) + 0.5
    lf = np.append(np.log(cz / cz.sum()), 0.0)  # indeks −1 = brak literału
    gl = np.log(np.bincount(P.g[h], minlength=4) + 0.5) - np.log(np.bincount(P.g, minlength=4) + 1e-9)
    w = np.exp(lf[L].sum(0) * 1.0 - np.array([0, 1, 2, 3])[P.g] * lf[:-1].mean() + gl[P.g] + np.log((np.bincount(P.z[h], minlength=3) + 0.5) / len(h))[P.z])
    u.w = u.w0 = w / w.sum()
    return u


class Wycz(M.ZnawcaK):
    """Przegląd po kolei od najkrótszych, w obrębie głębokości w losowej kolejności (w etapie 1 zaczynał zawsze od praw wierszowych)."""

    def __init__(s, rng):
        super().__init__(tryb="wycz", rng=rng)
        s.porz = np.random.default_rng(0).permutation(len(s.P.z))

    def akcja(s, e):
        if e is not s.e:
            s.e = e
            s._dodaj(("przyklad", e))
        for _ in range(300):
            h = s.zyw[s.P.g[s.zyw] == s.P.g[s.zyw].min()]
            k = s._kandydaci(e, [h[np.argmin(s.porz[h])]])
            if k:
                return "gotowe", k[0]
        return "gotowe", s.rng.permutation(N)[:6].reshape(2, 3)


class TrenBezLamp(TrenU):
    """TREN, który nie widzi lampy: uczy się tylko z przykładów — ile da się ugrać bez patrzenia na odpowiedzi świata (odczyt kontroli POM)."""

    def wynik(s, *_):
        pass


ODNIESIENIA = dict(BAYES_PRIOR=bayes_prior, TREN_BEZ_LAMP=lambda rot, rng: TrenBezLamp(rot, rng), TREN=lambda rot, rng: TrenU(rot, rng), BAYES_EIG=lambda rot, rng: M.ZnawcaK(tryb="eig", tau=0.34, rng=rng), WYCZERPUJACY=lambda rot, rng: Wycz(rng))


def gra_odniesienia(a):
    rot, nazwa, el = a
    M.przestrzen()  # najpierw właściwa przestrzeń praw (próg 0,012), bo uczeń bierze ją z modułu wersji 0b
    u, st = ODNIESIENIA[nazwa](rot, np.random.default_rng([rot, el[2], 5])), {}

    def f(akt, hist, es):
        if st:
            u.wynik(st["r"], st["c"], zdarzenia(hist[0])[0][-1][3])
        st["r"], st["c"] = u.akcja(es[0])
        return [(st["r"], st["c"])]
    return gra(rot, [el], f)[0]


def podsumuj(wyn):
    t = {}
    for k in ("T0", "T1", "T2", "T3a", "T3b", "T4", "G+"):
        x = [w for w in wyn if w["warstwa"] == k]
        if x:
            t[k] = dict(pole=float(np.mean([w["pole"] for w in x])), z_kryterium=float(np.mean([w["kryterium"] is not None for w in x])), pytan=float(np.mean([w["pytan"] for w in x])), n=len(x))
    return t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["dane", "trening", "gra"])
    ap.add_argument("--rot", type=int, default=2)
    ap.add_argument("--wariant", default="M0")
    ap.add_argument("--pula", default="300")
    ap.add_argument("--ep", type=int, default=60000)
    ap.add_argument("--kroki", type=int, default=4000)
    ap.add_argument("--dopisek", default="", help="dopisek do nazwy pliku wag, np. _dl")
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--tau", type=float, default=0.34)
    ap.add_argument("-P", type=int, default=8)
    a = ap.parse_args()
    if a.etap == "dane":
        dane(a.rot, a.pula, a.ep, a.P)
    elif a.etap == "trening":
        trening(a.rot, a.wariant, a.kroki, a.ep, dopisek=a.dopisek)
    else:
        t0, lista, lm = time.time(), prawa_testowe(a.rot, a.n), None
        if a.wariant in ODNIESIENIA:
            M.przestrzen()
            with Pool(a.P) as pool:
                w = pool.map(gra_odniesienia, [(a.rot, a.wariant, el) for el in lista], chunksize=1)
        else:
            G = Z.Gracz(wczytaj(a.rot, a.wariant if a.wariant != "M4_OBCA" else "M4"), tau=a.tau)
            if a.wariant.startswith("M4"):
                lm = M4(G, np.random.default_rng([a.rot, 71]), a.tau, obca=a.wariant == "M4_OBCA")
                w = gra(a.rot, lista, lambda akt, hist, e: lm.ruchy(hist, e))
            else:
                w = gra(a.rot, lista, lambda akt, hist, e: G.ruchy(hist))
        t = podsumuj(w)
        (OUT / f"gra_r{a.rot}_{a.wariant}.json").write_text(json.dumps(dict(rot=a.rot, wariant=a.wariant, tau=a.tau, warstwy=t, czas_s=time.time() - t0, licznik=lm.licz if lm else None, gry=w), default=lambda v: v.item()))
        print(a.wariant, {k: (round(v["pole"], 3), round(v["z_kryterium"], 2), round(v["pytan"], 1)) for k, v in t.items()}, f"{time.time() - t0:.0f} s", lm.licz if lm else "", flush=True)
