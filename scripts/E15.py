"""E15: dzieciństwo w świecie pchania (tylko symulacja, 0 USD). Plan: plans/E15.json, projekt: to_human/E15_PROJEKT.md, prerejestracja: PREREG.md (Iteracja 108).
Jedna jednostka = (klocek, ziarno). Faza 1 (2000 pchnięć na zwykłym świecie): K0 (cele losowe), K1 (pchnięcia losowe), K3 (cele według postępu uczenia, LP z E9), POM (K1 z pomieszanymi skutkami).
Faza 2: 3 zmiany świata z puli, po 300 pchnięć każda; wszyscy ćwiczą tą samą regułą „cel” (losowy cel, pchnięcie o najmniejszym przewidywanym koszcie).
Dodatkowo: Z0 (od zera), Z+ (od zera, 2300 pchnięć), seria z przenoszeniem wag (zadania 2 i 3), przeszczep T0–T4 (reguła eksploracji „los” / „lp” ze statystykami albo bez, sieć świeża albo po dzieciństwie).
Każdy wynik składowej zapisywany od razu (logs/E15/<tag>/<klocek>_s<ziarno>.json + wagi), wznowienie pomija gotowe składowe.
  python scripts/E15.py jednostka --body KW --seed 100 --tag pilot"""
import argparse
import dataclasses
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import R4  # noqa: E402
from src.sim.pchanie import STOL, w_prostokacie  # noqa: E402
from src.sim.pchanie_ukryte import Ukryty  # noqa: E402

E9 = R4.E9
OUT = Path("logs/E15")
KRYT = (5.0, 5.0)
N1, N2, NZ = 2000, 300, 2300  # pchnięcia: faza 1, jedno zadanie fazy 2, Z+
OCENY2 = (0, 50, 100, 200, 300)
CO_UCZ, KROKI_AD, F_NOWE = 5, 60, 0.5  # uczenie co 5 pchnięć po 60 kroków (12 kroków na pchnięcie, jak w E9 main: 300 kroków na 25 pchnięć); połowa wsadu z bieżącego świata (jak R4)
LISTA_ZMIAN = ("tarcie2", "masa3", "srodek", "naped", "rozmiar", "stol", "klocek")
ZMIANY = dict(tarcie2=[dict(przyczyna="tarcie", mnoznik=2.0)], masa3=[dict(przyczyna="masa", mnoznik=3.0)], srodek=[dict(przyczyna="srodek", mm=[8.0, 0.0])],
              naped=[dict(przyczyna="naped", droga=0.95)], rozmiar=[dict(przyczyna="rozmiar", mnoznik=1.3)], stol=[dict(przyczyna="stol", deg=10, os="x")], klocek=[])
WYBRANE = ("tarcie2", "masa3", "srodek", "naped", "klocek")  # 5 zmian rdzenia; po pilocie reguła z dopisku PREREG może je podmienić (plik wybor.json)
INNY = dict(KW="PR", PR="KW")


def zmiany_rdzenia():
    f = OUT / "wybor_zmian.json"
    return tuple(json.loads(f.read_text())) if f.exists() else WYBRANE


def harmonogram(seed, lista):
    """3 zmiany dla ziarna: obrót listy o numer ziarna (każda zmiana występuje na każdej pozycji tak samo często w cyklu 5 ziaren)."""
    i = seed % len(lista)
    return [lista[(i + j) % len(lista)] for j in range(3)]


def swiat(body, seed, zmiana, os_seed):
    """Świat po zmianie (zmiana None = zwykły). Klocek: zmiana „klocek” podmienia KW↔PR; reszta przez Ukryty."""
    nb = INNY[body] if zmiana == "klocek" else body
    k = E9.BODIES[nb]
    return Ukryty(k, seed=os_seed, zmiany=ZMIANY.get(zmiana, []), lata=True), k


def cele15(body, seed, n=50):
    """Stałe cele testowe (stan startowy, cel), niezależne od ziaren E9 i R4; te same dla wszystkich ramion."""
    rng = np.random.default_rng(61_000 + seed)
    los = lambda m: np.array([rng.uniform(STOL[0] + m, STOL[1] - m), rng.uniform(STOL[2] + m, STOL[3] - m), rng.uniform(-np.pi, np.pi)])
    return [(los(0.02), los(0.03)) for _ in range(n)]


_SW = {}


def cele_obrot(body, seed, n=50):
    """Cele „obrót w miejscu”: to samo położenie co start, kąt inny o 60–150° (znak losowy). Niezależne od ziaren E9 i R4."""
    rng = np.random.default_rng(62_000 + seed)
    out = []
    for _ in range(n):
        st = np.array([rng.uniform(STOL[0] + 0.03, STOL[1] - 0.03), rng.uniform(STOL[2] + 0.03, STOL[3] - 0.03), rng.uniform(-np.pi, np.pi)])
        cel = st.copy()
        cel[2] += rng.choice([-1, 1]) * np.radians(rng.uniform(60, 150))
        out.append((st, cel))
    return out


def ocena(M, body, seed, zmiana, t):
    """Sukces na 50 stałych celach (5 mm, 5°). Świat testowy i jego szum startują identycznie dla każdego ramienia (zależą tylko od ziarna, zmiany i t)."""
    if (body, seed, zmiana) not in _SW:
        _SW[body, seed, zmiana] = swiat(body, seed, zmiana, 8000 + seed)
    we, k = _SW[body, seed, zmiana]
    we.rng = np.random.default_rng([seed, t, 91])
    przew = lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, k.sym))[0]
    o = E9.ocen(przew, we, cele15(body, seed), np.random.default_rng([seed, t, 92]), k.sym, KRYT)
    return dict(sukces=o["sukces"], pchniec_na_cel=o["pchniec_na_cel"])


# ---------- reguła ćwiczeń ----------
class Cwicz:
    """Jedno pchnięcie z wyborem według reguły. los: losowe z osiągalnych; cel: losowy cel, pchnięcie o najmniejszym przewidywanym koszcie (regiony jednakowo);
    lp: jak cel, ale rejon celu wg postępu uczenia z historii `hist` (jak LP z E9)."""

    def __init__(s, M, k, w, rng, regula, hist=None):
        s.M, s.k, s.sym, s.w, s.rng, s.regula = M, k, k.sym, w, rng, regula
        s.hist = hist if hist is not None else [[] for _ in range(E9.K_REG)]
        s.cel, s.n_cel, s.cel_reg, s.n = None, 0, 0, 0
        s.przed = None  # E17-2: opcjonalny hak wywoływany z cechami wykonywanej akcji PRZED ujawnieniem skutku pchnięcia

    def _nowy_cel(s):
        wagi = np.full(E9.K_REG, np.nan)
        for r_, h in enumerate(s.hist):
            if len(h) >= 4:
                kk = np.array(h[-10:])
                m = len(kk) // 2
                wagi[r_] = max(0.0, kk[:m, 0].mean() - kk[m:, 0].mean()) * (1 - kk[:, 1].mean()) + 0.02
        wagi[np.isnan(wagi)] = max(np.nanmax(wagi), 0.05) if np.isfinite(wagi).any() else 1.0
        rng = s.rng
        reg = rng.integers(E9.K_REG) if (s.regula == "cel" or rng.random() < 0.2) else rng.choice(E9.K_REG, p=wagi / wagi.sum())
        ix, iy, ia = reg // (E9.REG[1] * E9.REG[2]), reg // E9.REG[2] % E9.REG[1], reg % E9.REG[2]
        dx, dy, p = (STOL[1] - STOL[0]) / E9.REG[0], (STOL[3] - STOL[2]) / E9.REG[1], 2 * np.pi / s.sym
        s.cel = np.array([STOL[0] + (ix + rng.random()) * dx, STOL[2] + (iy + rng.random()) * dy, (ia + rng.random()) * p / E9.REG[2]])
        s.cel_reg, s.n_cel = int(reg), 0

    def krok(s):
        """Zwraca (x, y) do nauki albo None."""
        w, M, sym, rng = s.w, s.M, s.sym, s.rng
        st = w.obs()
        c = E9.kandydaci(w, st, rng)
        if c is None:
            w.reset(); s.cel = None
            return None
        phi, sg, d = c
        i = 0
        if s.regula != "los":
            if s.cel is None:
                s._nowy_cel()
            pk, ak = E9.koszt(E9.nastepny(st, phi, M(E9.cechy(st, phi, sg, d, sym))[0]), s.cel, sym)
            i = int(np.argmin(pk + ak))
            z = np.array([phi[i] + rng.normal(0, 0.1), np.clip(sg[i] + rng.normal(0, 0.003), *E9.S), np.clip(d[i] + rng.normal(0, 0.005), *E9.D)])
            if w.mozna(st, *z):
                phi, sg, d, i = z[:1], z[1:2], z[2:], 0
        if s.przed is not None:
            s.przed(E9.cechy(st, phi[i], sg[i], d[i], sym))
        r = w.pchnij(phi[i], sg[i], d[i], przed=st)
        wyn = None
        if r["wykonane"]:
            wyn = (E9.cechy(st, phi[i], sg[i], d[i], sym), E9.skutek(st, r["po"], phi[i], sym))
            if s.regula != "los":
                s.n_cel += 1
                pk, ak = E9.koszt(r["po"], s.cel, sym)
                if E9.blisko(pk, ak, E9.KRYTERIA[-1]) or s.n_cel == E9.LP_NA_CEL or r["poza"]:
                    s.hist[s.cel_reg].append((float(pk + ak), float(E9.blisko(pk, ak, E9.KRYTERIA[-1]))))
                    s.cel = None
            if r["poza"]:
                w.reset(); s.cel = None
        s.n += 1
        return wyn


def lr_body(body):
    """Współczynnik uczenia dobrany w E9 dla klocka (logs/E9/wybor.json: KW 0,001, PR 0,003) — ten sam dla wszystkich ramion i faz danego klocka."""
    return json.loads((E9.OUT / "wybor.json").read_text())[body]["lr"]


def nowy_model(seed, lr=1e-3):
    M = R4.ModelE(seed, lr, 5)
    return M


def wczytaj_E9(uczen, body, seed):
    """Model po fazie 1 z zapisanych danych i wag E9 (uczeń L albo POMIESZANE, 2000 pchnięć, łata szumu włączona)."""
    naz = f"main_{body}_lata1_{uczen}_s{seed}"
    z, o = np.load(E9.OUT / f"dane_{naz}.npz"), json.loads((E9.OUT / f"{naz}.json").read_text())
    M = nowy_model(seed, o["lr"])
    for x, y in zip(z["X"], z["Y"] * E9.SK):
        M.dodaj(x, y)
    M.Z.load_state_dict(torch.load(E9.OUT / f"{naz}.pt"))
    M.opt = torch.optim.Adam(M.Z.parameters(), lr=o["lr"])
    M.g, M.rng = torch.Generator().manual_seed(seed + 11), np.random.default_rng(seed + 12)
    return M


def faza1(arm, body, seed, n_push=N1, lr=None, kroki=300):
    """Faza 1 (kopia E9.bieg dla uczniów L, LP, POMIESZANE z tym samym RNG i kolejnością operacji, więc K1 i K3 dają wagi E9) + K0 (LP z rejonami zawsze losowymi).
    Bez ocen w trakcie. Zwraca (model, historia rejonów LP, czas)."""
    torch.manual_seed(seed)
    lr = lr_body(body) if lr is None else lr
    k = E9.BODIES[body]
    sym, t0 = k.sym, time.time()
    w = E9.Pchanie(k, seed=1000 + seed, lata=True)
    rng = np.random.default_rng(5000 + seed)
    M = E9.Model(seed, lr, pomieszane=(arm == "POM"))
    M = _na_modelE(M, seed, lr)
    hist = [[] for _ in range(E9.K_REG)]
    cel, n_cel, cel_reg = None, 0, 0
    for t in range(n_push):
        st = w.obs()
        c = E9.kandydaci(w, st, rng)
        if c is None:
            w.reset(); cel = None
        else:
            phi, s, d = c
            i = 0
            if arm in ("K3", "K0"):
                if cel is None:
                    wagi = np.full(E9.K_REG, np.nan)
                    for r_, h in enumerate(hist):
                        if len(h) >= 4:
                            kk = np.array(h[-10:])
                            m = len(kk) // 2
                            wagi[r_] = max(0.0, kk[:m, 0].mean() - kk[m:, 0].mean()) * (1 - kk[:, 1].mean()) + 0.02
                    wagi[np.isnan(wagi)] = max(np.nanmax(wagi), 0.05) if np.isfinite(wagi).any() else 1.0
                    reg = rng.integers(E9.K_REG) if (arm == "K0" or rng.random() < 0.2) else rng.choice(E9.K_REG, p=wagi / wagi.sum())
                    ix, iy, ia = reg // (E9.REG[1] * E9.REG[2]), reg // E9.REG[2] % E9.REG[1], reg % E9.REG[2]
                    dx, dy, p = (STOL[1] - STOL[0]) / E9.REG[0], (STOL[3] - STOL[2]) / E9.REG[1], 2 * np.pi / sym
                    cel = np.array([STOL[0] + (ix + rng.random()) * dx, STOL[2] + (iy + rng.random()) * dy, (ia + rng.random()) * p / E9.REG[2]])
                    cel_reg, n_cel = int(reg), 0
                pk, ak = E9.koszt(E9.nastepny(st, phi, M(E9.cechy(st, phi, s, d, sym))[0]), cel, sym)
                i = int(np.argmin(pk + ak))
                z = np.array([phi[i] + rng.normal(0, 0.1), np.clip(s[i] + rng.normal(0, 0.003), *E9.S), np.clip(d[i] + rng.normal(0, 0.005), *E9.D)])
                if w.mozna(st, *z):
                    phi, s, d, i = z[:1], z[1:2], z[2:], 0
            r = w.pchnij(phi[i], s[i], d[i], przed=st)
            if r["wykonane"]:
                x, y = E9.cechy(st, phi[i], s[i], d[i], sym), E9.skutek(st, r["po"], phi[i], sym)
                M.dodaj(x, y)
                if arm in ("K3", "K0"):
                    n_cel += 1
                    pk, ak = E9.koszt(r["po"], cel, sym)
                    if E9.blisko(pk, ak, E9.KRYTERIA[-1]) or n_cel == E9.LP_NA_CEL or r["poza"]:
                        hist[cel_reg].append((float(pk + ak), float(E9.blisko(pk, ak, E9.KRYTERIA[-1]))))
                        cel = None
                if r["poza"]:
                    w.reset()
        if (t + 1) % 25 == 0 and len(M.X) >= 8:
            M.ucz(kroki)
    return M, hist, time.time() - t0


def _na_modelE(M9, seed, lr):
    """E9.Model → ModelE z tymi samymi sieciami, generatorami i kontrolą POMIESZANE (ModelE dziedziczy po E9.Model, więc wystarczy podmienić klasę)."""
    M9.__class__ = R4.ModelE
    M9.od, M9.pom_po = 0, False
    return M9


def zapisz_model(M, hist, f):
    OUT.mkdir(parents=True, exist_ok=True)
    torch.save(dict(Z=M.Z.state_dict(), X=np.array(M.X), Y=np.array(M.Y), Wb=np.array(M.Wb), hist=hist, od=M.od), str(f) + ".tmp")
    os.replace(str(f) + ".tmp", f)


def wczytaj_model(f, seed, lr=1e-3):
    z = torch.load(f, weights_only=False)
    M = nowy_model(seed, lr)
    M.Z.load_state_dict(z["Z"])
    M.opt = torch.optim.Adam(M.Z.parameters(), lr=lr)
    M.X, M.Y, M.Wb, M.od = list(z["X"]), list(z["Y"]), list(z["Wb"]), int(z["od"])
    M.g, M.rng = torch.Generator().manual_seed(seed + 11), np.random.default_rng(seed + 12)
    return M, z["hist"]


def faza2(M, hist, body, seed, zmiana, regula, idx, n=N2, oceny=OCENY2, stare=True):
    """n pchnięć w świecie po zmianie. M uczy się dalej (połowa wsadu z bieżącego świata). Zwraca (wynik, model, historia rejonów)."""
    t0 = time.time()
    w, k = swiat(body, seed, zmiana, 7000 + 10 * seed + idx)
    rng = np.random.default_rng([seed, idx, 93])
    M.od = len(M.X)
    c = Cwicz(M, k, w, rng, regula, [list(h) for h in hist])
    krzywa, stary, n_ucz = {}, {}, 0
    for t in range(n + 1):
        if t in oceny:
            krzywa[str(t)] = ocena(M, body, seed, zmiana, t)
            if stare and t in (0, n):
                stary[str(t)] = ocena(M, body, seed, None, 1000 + t)  # zapominanie: ten sam model na świecie sprzed zmiany
        if t == n:
            break
        wyn = c.krok()
        if wyn is not None:
            M.dodaj(*wyn)
        if (t + 1) % CO_UCZ == 0 and len(M.X) > M.od:
            M.ucz_mix(KROKI_AD, F_NOWE)
            n_ucz += KROKI_AD
    return dict(krzywa=krzywa, stary=stary, kroki_uczenia=n_ucz, pchniecia=n, czas_s=time.time() - t0), M, c.hist


# ---------- jednostka ----------
class Jednostka:
    def __init__(s, body, seed, tag):
        s.body, s.seed, s.tag = body, seed, tag
        s.lr = lr_body(body)
        s.dir = OUT / tag
        s.dir.mkdir(parents=True, exist_ok=True)
        s.plik = s.dir / f"{body}_s{seed}.json"
        s.w = json.loads(s.plik.read_text()) if s.plik.exists() else dict(body=body, seed=seed, tag=tag, skladowe={})

    def zrob(s, klucz, f):
        """Składowa o kluczu `klucz`; f() zwraca dict wyniku; zapis od razu (wznowienie pomija gotowe)."""
        if klucz not in s.w["skladowe"]:
            t = time.time()
            s.w["skladowe"][klucz] = f()
            s.w["skladowe"][klucz]["s_wall"] = time.time() - t
            s.plik.write_text(json.dumps(s.w))
            print(f"[{s.body} s{s.seed}] {klucz} gotowe {time.time() - t:.0f}s", flush=True)
        return s.w["skladowe"][klucz]

    def model(s, arm):
        """Model po fazie 1 (z pliku, z E9 albo liczony)."""
        f = s.dir / f"f1_{arm}_{s.body}_s{s.seed}.pt"
        if not f.exists():
            e9 = (arm in ("K1", "POM") and s.seed < 12) or arm in ("D0", "D")
            if e9:
                M = wczytaj_E9(dict(K1="L", POM="POMIESZANE", D0="D0", D="D")[arm], s.body, s.seed)
                zapisz_model(M, [[] for _ in range(E9.K_REG)], f)
            else:
                M, hist, czas = faza1("K1" if arm == "K1" else arm, s.body, s.seed)
                zapisz_model(M, hist, f)
                s.w["skladowe"][f"f1_{arm}"] = dict(czas_s=czas, pchniecia=N1, kroki_uczenia=N1 // 25 * 300, zrodlo="liczone")
        return wczytaj_model(f, s.seed, s.lr)

    def wiedza_start(s, arm):
        M, hist = s.model(arm)
        return dict(**ocena(M, s.body, s.seed, None, 2000))

    def zad(s, arm, j, regula="cel", lancuch=False):
        """Zadanie j (0–2) z harmonogramu. Niezależnie (od modelu po fazie 1) albo w łańcuchu (od modelu po zadaniu j−1 w łańcuchu)."""
        zm = harmonogram(s.seed, zmiany_rdzenia())[j]
        nazwa = f"{arm}|{regula}|{'L' if lancuch else 'N'}{j}"
        pre = f"{arm}|{regula}|{'N' if (lancuch and j == 1) else ('L' if lancuch else 'N')}{j - 1}"  # łańcuch: zadanie 1 startuje od modelu po zadaniu 0 (to samo co niezależne N0)
        f = s.dir / f"m_{nazwa.replace('|', '_')}_{s.body}_s{s.seed}.pt"

        def licz():
            if arm == "Z0":
                if lancuch and j > 0:
                    M, hist = wczytaj_model(s.dir / f"m_{pre.replace('|', '_')}_{s.body}_s{s.seed}.pt", s.seed, s.lr)
                else:
                    M, hist = nowy_model(s.seed + 777, s.lr), [[] for _ in range(E9.K_REG)]
            elif lancuch and j > 0:
                M, hist = wczytaj_model(s.dir / f"m_{pre.replace('|', '_')}_{s.body}_s{s.seed}.pt", s.seed, s.lr)
            elif arm in ("K0", "K1", "K3", "POM", "D0", "D"):
                M, hist = s.model(arm)
            elif arm in ("T0", "T1", "T2"):  # świeża sieć; T2 z statystykami rejonów z dzieciństwa K3
                M, hist = nowy_model(s.seed + 777, s.lr), (s.model("K3")[1] if arm == "T2" else [[] for _ in range(E9.K_REG)])
            else:  # T3, T4: sieć po dzieciństwie K3; T4 z jego statystykami
                M, h3 = s.model("K3")
                hist = h3 if arm == "T4" else [[] for _ in range(E9.K_REG)]
            r, M, hist = faza2(M, hist, s.body, s.seed, zm, regula, j)
            r["zmiana"] = zm
            zapisz_model(M, hist, f)
            return r
        return s.zrob(nazwa, licz)

    def aba(s, arm):
        """E15-E: świat A → B → A. Model po zadaniach 0 i 1 łańcucha wraca do świata zadania 0; porównanie z pierwszym uczeniem tego świata (N0)."""
        zm = harmonogram(s.seed, zmiany_rdzenia())[0]
        f = s.dir / f"m_{arm}_cel_L1_{s.body}_s{s.seed}.pt"

        def licz():
            M, hist = wczytaj_model(f, s.seed, s.lr)
            r, M, hist = faza2(M, hist, s.body, s.seed, zm, "cel", 20)
            r["zmiana"] = zm
            return r
        return s.zrob(f"{arm}|cel|ABA", licz)

    def obrot(s, arm):
        """E15-F: transfer do celu jakościowo innego niż przesuwanie — obrót w miejscu (cel ma to samo położenie, kąt inny o 60–150°); model po fazie 1 (Z0: nietrenowany)."""
        def licz():
            M = nowy_model(s.seed + 777, s.lr) if arm == "Z0" else s.model(arm)[0]
            we, k = swiat(s.body, s.seed, None, 8500 + s.seed)
            we.rng = np.random.default_rng([s.seed, 95])
            przew = lambda st, phi, sg, d: M(E9.cechy(st, phi, sg, d, k.sym))[0]
            o = E9.ocen(przew, we, cele_obrot(s.body, s.seed), np.random.default_rng([s.seed, 96]), k.sym, KRYT)
            return dict(sukces=o["sukces"], pchniec_na_cel=o["pchniec_na_cel"], blad_mm=o["blad_mm"], blad_deg=o["blad_deg"])
        return s.zrob(f"obrot|{arm}", licz)

    def zplus(s, j):
        zm = harmonogram(s.seed, zmiany_rdzenia())[j]

        def licz():
            r, M, _ = faza2(nowy_model(s.seed + 888, s.lr), [[] for _ in range(E9.K_REG)], s.body, s.seed, zm, "cel", 10 + j, n=NZ, oceny=(0, 300, 1000, NZ), stare=False)
            r["zmiana"] = zm
            return r
        return s.zrob(f"Zplus|cel|N{j}", licz)


def uruchom(body, seed, tag, rdzen=True, plus=True, przeszczep=True, eksploracyjne=True):
    J = Jednostka(body, seed, tag)
    for arm in ("K0", "K1", "K3", "POM"):
        J.zrob(f"start|{arm}", lambda arm=arm: J.wiedza_start(arm))
    for arm in ("K0", "K1", "K3", "POM", "Z0"):
        for j in range(3):
            J.zad(arm, j)
        for j in (1, 2):
            J.zad(arm, j, lancuch=True)
    for arm in ("K0", "K1", "K3", "POM", "Z0"):
        J.aba(arm)
    if eksploracyjne:
        for arm in ("K0", "K1", "K3", "POM", "Z0"):
            J.obrot(arm)
        if seed < 12:  # E15-D: ciekawość — D0 (niepewność) i D (niepewność z zabezpieczeniami) z zapisanych wag E9
            for arm in ("D0", "D"):
                for j in range(3):
                    J.zad(arm, j)
    if przeszczep:
        for arm, reg in (("T0", "los"), ("T1", "lp"), ("T2", "lp"), ("T3", "lp"), ("T4", "lp")):
            for j in range(3):
                J.zad(arm, j, reg)
    if plus:
        for j in range(3):
            J.zplus(j)
    J.w["koniec"] = time.strftime("%Y-%m-%d %H:%M:%S")
    J.plik.write_text(json.dumps(J.w))
    return J.w


if __name__ == "__main__":
    torch.set_num_threads(1)
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["jednostka", "zgodnosc"])
    ap.add_argument("--body", default="KW")
    ap.add_argument("--seed", type=int, default=100)
    ap.add_argument("--tag", default="pilot")
    ap.add_argument("--bez_plus", action="store_true")
    ap.add_argument("--bez_przeszczepu", action="store_true")
    a = ap.parse_args()
    if a.etap == "jednostka":
        uruchom(a.body, a.seed, a.tag, plus=not a.bez_plus, przeszczep=not a.bez_przeszczepu)
    else:  # zgodność z E9: faza 1 K1 i K3 dla ziarna z E9 → wagi takie same jak w pliku E9
        for arm, u in (("K1", "L"), ("K3", "LP")):
            M, hist, czas = faza1(arm, a.body, a.seed)
            z = torch.load(E9.OUT / f"main_{a.body}_lata1_{u}_s{a.seed}.pt")
            r = max(float((M.Z.state_dict()[k] - z[k]).abs().max()) for k in z)
            print(f"zgodnosc {arm} {a.body} s{a.seed}: max różnica wag względem E9 = {r:.3g}, czas {czas:.0f}s", flush=True)
