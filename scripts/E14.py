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
MALE = dict(ruchow=3000, kroki=12, rund=2, d=32, warstw=2, glow=2, lr=1e-3, wsad=2000, n_test=2)  # sprawdzenie działania


def pula_N(rot, N, seed):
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

    def __init__(s, m, wyobraznia=True, **kw):
        super().__init__(m, **kw)
        s.wyobraznia = wyobraznia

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
        for a in range(0, len(x), 64):  # po 64 ciągi: cała paczka naraz nie mieści się w pamięci karty
            xa = x[a:a + 64].to(s.dev)
            zd, mi = Z.polozenia(xa)
            l = s.m(xa, zd, mi, Z.maska_przyczynowa(xa))[0][:, -1]
            p.append(torch.softmax(l[:, [Z.TAK, Z.NIE]].float(), -1)[:, 0].cpu())
        p = torch.cat(p).view(B, K).numpy()
        rozne = np.array([[len(set(q.tolist())) == 6 for q in pr] for pr in proby])
        return np.where(rozne, p, 0.0)

    def ruchy(s, hist):
        out = []
        ent = lambda p: -(p * np.log2(p + 1e-9) + (1 - p) * np.log2(1 - p + 1e-9))
        for a in range(0, len(hist), s.kaw):
            cz = hist[a:a + s.kaw]
            x, zd, _, pam = s._prefiks(cz + [[Z.START]] * (s.kaw - len(cz)))
            kp, pp = s._probki(x, zd, pam, Z.PRO)
            kq, pq = s._probki(x, zd, pam, Z.PYT)
            kp, pp = kp[:len(cz)], pp[:len(cz)]
            if s.wyobraznia:
                ke = s._probki(x, zd, pam, Z.PRZ)[0][:len(cz)]
                kw = np.concatenate([ke, np.roll(ke, 1, 1)], 2)
                del pam
                kp, pp = np.concatenate([kp, kw], 1), np.concatenate([pp, s._ocen(cz, kw)], 1)
            for i in range(len(cz)):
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


def pytan_z_rzedu(h):
    n = 0
    for t in reversed(h):
        if t in (Z.PRO, Z.PRZ):
            break
        n += t == Z.PYT
    return n


def nagroda(x, pole):
    """Wynik całego epizodu: pole, gdy kryterium; inaczej 0,3 × odsetek trafionych prób (bez kary za odpowiedzi na pytania)."""
    if pole > 0:
        return pole
    x = np.asarray(x)
    i = np.flatnonzero(x == Z.PRO)
    i = i[i + 7 < len(x)]  # zapis obcięty do DL znaków
    return 0.3 * float(np.mean(x[i + 7] == Z.TAK)) if len(i) else 0.0


def gra_puli(G, h, e_bank, rng, budzet=30):
    """Jak PRAC_E3.gra, ale przykłady z banku praw treningowych (losowanie przykładu planszy na świeżo trwa do 0,15 s, a słaba sieć zużywa ich setki)."""
    P = M.przestrzen()
    pr = [P.prawo(int(q)) for q in h]
    e = [E3.daj_przyklad(p, b, rng) for p, b in zip(pr, e_bank)]
    hist = [[Z.START] + Z.znaki("przyklad", x) for x in e]
    seria, kryt, akt = [0] * len(pr), [None] * len(pr), list(range(len(pr)))
    for ruch in range(1, budzet + 1):
        for i, (rodzaj, co) in zip(akt, G.ruchy([hist[i] for i in akt])):
            co = np.asarray(co)
            lampa = bool(pr[i].rzedy(co[None], e[i])[0]) if rodzaj == "pytanie" else bool(pr[i].plansze(np.vstack([e[i], co])[None])[0])
            hist[i] += Z.znaki(rodzaj, co, lampa)
            if rodzaj == "gotowe":
                seria[i] = seria[i] + 1 if lampa else 0
                if seria[i] == 3:
                    kryt[i] = ruch
                else:
                    e[i] = E3.daj_przyklad(pr[i], e_bank[i], rng)
                    hist[i] += Z.znaki("przyklad", e[i])
        akt = [i for i in akt if kryt[i] is None]
        if not akt:
            break
    return [(x, 0.0 if c is None else (budzet - c + 1) / budzet) for x, c in zip(hist, kryt)]


def gra_wlasna(m, rot, N, budzet, seed, runda, dev):
    """Sieć gra sama na prawach z puli; zwraca zapisy z wagami ruchów = wynik całego epizodu (ważenie AWR) i średnie pole."""
    h, eb = pula_N(rot, N, seed)
    G, rng, out, n = Gracz(m, kawalek=32, seed=seed * 100 + runda), np.random.default_rng([rot, seed, runda, 15]), [], 0
    while n < budzet:
        j = rng.integers(len(h), size=256)
        for x, pole in gra_puli(G, h[j], eb[j], rng):
            x = x[:DL]
            out.append((np.array(x, np.int8), maska_gry(x), nagroda(x, pole)))
            n += ruchow(x)
            if n >= budzet:
                break
    R = np.array([o[2] for o in out])
    a = np.exp(np.clip((R - R.mean()) / max(R.std(), 0.05), -5, 2))
    a = a / a.mean()
    return [(x, wagi(x, u, ai)) for (x, u, _), ai in zip(out, a)], float(R.mean())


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


def ucz(m, opt, D, od, ile, kroki, u, rng, dev, log, alias=None):
    """ile kroków na danych D (lista (x, w)); paczki z gier o podobnej długości, długość w górę do wielokrotności 32 (stałe kształty dla karty)."""
    dl = np.array([len(x) for x, _ in D])
    T = np.minimum(-(-dl // 32) * 32, DL)
    hist = []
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
        if (krok + 1) % 250 == 0 or krok + 1 == od + ile:
            h = np.array(hist[-250:])
            log(f"  krok {krok + 1}: strata {h[:, 0].mean():.3f}, lampa {h[:, 1].mean():.3f}")
    return hist


def lista_testu(rot, h, n):
    """Warstwy T1–T4 i G⁺ jak w etapie 3 (te same numery gier = te same przykłady co u uczniów odniesienia); T0 = prawa z puli."""
    t = [x for x in E3.prawa_testowe(rot, n) if x[0] != "T0"]
    return [("T0", int(h[i % len(h)]), 5000 + i) for i in range(n)] + t


def ocena(m, rot, h, n, dev):
    G = Gracz(m, kawalek=32, seed=7)
    w = E3.gra(rot, lista_testu(rot, h, n), lambda akt, hist, e: G.ruchy(hist))
    t = E3.podsumuj(w)
    for k, v in t.items():
        x = [g for g in w if g["warstwa"] == k]
        v["ruchow_do_kryterium"] = float(np.mean([31 if g["kryterium"] is None else g["kryterium"] for g in x]))  # 31 = nie doszła w 30 (wynik cenzurowany)
    return t, w


def bieg(ramie, N, seed, rot=2, male=False, dev=None, **zmiany):
    u = dict(MALE if male else USTAW, **{k: v for k, v in zmiany.items() if v is not None})
    dev = dev or ("mps" if torch.backends.mps.is_available() else "cpu")
    if dev == "mps":
        torch.mps.set_per_process_memory_fraction(0.5)
    OUT.mkdir(parents=True, exist_ok=True)
    nazwa = f"r{rot}_{ramie}_N{N}_s{seed}" + ("_male" if male else "") + ("" if u["ruchow"] == USTAW["ruchow"] or male else f"_b{u['ruchow'] // 1000}k")
    logf = open(OUT / f"{nazwa}.log", "w")

    def log(*a):
        print(nazwa, *a, flush=True)
        print(*a, file=logf, flush=True)
    t0 = time.time(); M.przestrzen()
    h, _ = pula_N(rot, N, seed)
    rng = np.random.default_rng([rot, seed, 16])
    torch.manual_seed(seed)
    m = Z.Mozg(d=u["d"], warstw=u["warstw"], glow=u["glow"]).to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=u["lr"], weight_decay=0.01, betas=(0.9, 0.98))
    alias = None
    if ramie == "AL":
        per = E3.zamiany()[0]
        alias = np.concatenate([np.tile(np.arange(Z.KL), (len(per), 1)), per + Z.KL], 1)
    zap = dict(ramie=ramie, N=N, praw_w_puli=len(h), seed=seed, rot=rot, ustawienia=u, rundy=[])
    if ramie in ("B", "C"):
        D = dane_cudze(rot, N, seed, ramie, u["ruchow"])
        zap["rundy"].append(dict(ruchow=sum(ruchow(x) for x, _ in D), epizodow=len(D), s_dane=time.time() - t0))
        ucz(m, opt, D, 0, u["kroki"], u["kroki"], u, rng, dev, log)
    else:
        na_runde, kr = u["ruchow"] // u["rund"], u["kroki"] // u["rund"]
        D = dane_cudze(rot, N, seed, "B", na_runde)  # runda 0: losowe eksperymenty
        D = pomieszaj(D, rng) if ramie == "D" else D
        zap["rundy"].append(dict(runda=0, ruchow=sum(ruchow(x) for x, _ in D), pole_wlasne=None))
        for r in range(u["rund"]):
            ucz(m, opt, D, r * kr, kr, u["kroki"], u, rng, dev, log, alias)
            if r + 1 < u["rund"]:
                t1 = time.time()
                nowe, pole = gra_wlasna(m, rot, N, na_runde, seed, r + 1, dev)
                D += pomieszaj(nowe, rng) if ramie == "D" else nowe
                zap["rundy"].append(dict(runda=r + 1, ruchow=sum(ruchow(x) for x, _ in nowe), pole_wlasne=pole, s_gry=time.time() - t1))
                log(f"runda {r + 1}: pole we własnych grach {pole:.3f}")
    zap["ruchow_w_swiecie"] = int(sum(q["ruchow"] for q in zap["rundy"]))
    zap["kroki"] = u["kroki"]
    torch.save(dict(stan={k: v.cpu() for k, v in m.state_dict().items()}, ust=u), OUT / f"{nazwa}.pt")
    t1 = time.time()
    zap["warstwy"], zap["gry"] = ocena(m, rot, h, u["n_test"], dev)
    zap["s_oceny"], zap["s_razem"] = time.time() - t1, time.time() - t0
    (OUT / f"{nazwa}.json").write_text(json.dumps(zap, default=lambda v: v.item() if hasattr(v, "item") else str(v)))
    log({k: (round(v["pole"], 3), round(v["ruchow_do_kryterium"], 1), round(v["pytan"], 1)) for k, v in zap["warstwy"].items()}, f"{zap['s_razem'] / 60:.1f} min")
    return zap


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
    ap.add_argument("etap", choices=["bieg", "info"])
    ap.add_argument("plik", nargs="?")
    ap.add_argument("--ramie", choices=["A", "B", "C", "D", "AL"])
    ap.add_argument("--N", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--rot", type=int, default=2)
    ap.add_argument("--male", action="store_true")
    ap.add_argument("--dev")
    ap.add_argument("--ruchow", type=int)
    ap.add_argument("--kroki", type=int)
    a = ap.parse_args()
    if a.etap == "bieg":
        bieg(a.ramie, a.N, a.seed, a.rot, a.male, a.dev, ruchow=a.ruchow, kroki=a.kroki)
    else:
        info(a.plik)
