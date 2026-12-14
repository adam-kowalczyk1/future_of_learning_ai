"""E17-0 (PREREG Iteracja 111): dlaczego po zmianie świata dalsze uczenie pomaga przy innym klocku, a szkodzi na stole? Tylko symulacja, Mac, bez chmury.
X1 uczenie vs zamrożone wagi (sukces i błędy sond w t = 0, 50, 100, 200, 300); X2 udział nowych danych we wsadzie; X3 tempo × liczba kroków; X4 wykrywanie zmiany z błędów przewidywania.
Każda składowa = osobny plik JSON (wznawialne); równoległość po składowych (Pool). Brak nowych mechanizmów: parametry istniejącego uczenia (E16.adaptuj) i pomiary.
  python scripts/E17.py zbierz --exp x1|x2|x3|x4 [--pilot] [-P 10] | bench"""
import argparse
import copy
import json
import os
import resource
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E16  # noqa: E402
from E16 import E15, E9  # noqa: E402

OUT = Path(os.environ.get("E17_OUT", "logs/E17"))
T5 = (0, 50, 100, 200, 300)
LRS, STS = (0.25, 0.5, 1.0), (15, 30, 60)
SEEDY, SEEDY_X3 = list(range(12)), list(range(6))
BODIES = ("KW", "PR")
N_STR, N_CAL, N_TEST, N_CH, DL_STR = 60, 20, 8, 8, 60  # X4
PILOT_SEED = 100


W171 = ["e171_stol14", "e171_stol7", "e171_naped07", "e171_tarcie3", "e171_rozmiar07", "klocek"]
NSW171 = ["e171_naped07", "e171_tarcie3", "e171_rozmiar07", "klocek"]
T9 = (0, 1, 5, 10, 25, 50, 100, 200, 300)
SEEDY171 = list(range(20, 32))


def _reg171():
    E15.ZMIANY.update({"e171_stol7": E16.spec("stol", 7.0, "x"), "e171_stol14": E16.spec("stol", 14.0, "x"), "e171_naped07": E16.spec("naped", 0.7),
                       "e171_tarcie3": E16.spec("tarcie", 3.0), "e171_rozmiar07": E16.spec("rozmiar", 0.7)})


def swiaty():
    E16.swiaty_testowe()  # rejestruje światy w E15.ZMIANY
    _reg171()
    return [z for z, _ in E16.swiaty_testowe()]


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6  # macOS: bajty


# ---------------------------------------------------------------- sondy (pomiary, nie interakcje ramion)
def sondy(body, seed, zm, pilot=False):
    """Trzy stałe zbiory sond dla (jednostka, świat), deterministyczne i zapisywane na dysku: nowy (30 losowych pchnięć), zadaniowy (40 pchnięć celowych planisty modelu bazowego), stary (30 losowych)."""
    f = OUT / "sondy" / f"{body}_s{seed}_{zm}.npz"
    n1, n2 = (10, 12) if pilot else (30, 40)
    if f.exists():
        d = np.load(f)
        return dict(nowy=(d["nX"], d["nY"]), zad=(d["zX"], d["zY"]), stary=(d["sX"], d["sY"]))
    sw = swiaty()
    w, k = E15.swiat(body, seed, zm, 6100 + 10 * seed)
    nX, nY = E16.sonda(w, k, np.random.default_rng([seed, 61, 1]), n1)
    wt, kt = E15.swiat(body, seed, zm, 6101 + 10 * seed)
    pt = E16.Pol(E16.baza(body, seed), kt, wt, np.random.default_rng([seed, 61, 2]), "cel")
    zX, zY = [], []
    for _ in range(3 * n2):
        r = pt.krok()
        if r is not None:
            zX.append(r[0]); zY.append(r[1])
        if len(zX) == n2:
            break
    wo, ko = E15.swiat(body, seed, None, 6102 + 10 * seed)
    sX, sY = E16.sonda(wo, ko, np.random.default_rng([seed, 61, 3]), n1)
    f.parent.mkdir(parents=True, exist_ok=True)
    np.savez(str(f) + ".tmp.npz", nX=nX, nY=nY, zX=np.array(zX), zY=np.array(zY), sX=sX, sY=sY)
    os.replace(str(f) + ".tmp.npz", f)
    return sondy(body, seed, zm, pilot)


# ---------------------------------------------------------------- składowe
def x1_uczenie(body, seed, zm, j, pilot, lr=1.0, kroki=None, f=E16.F_NOWE, oceny=T5, t_bl=T5, stare_t=(0, 100, 300)):
    M = E16.baza(body, seed)
    sd = sondy(body, seed, zm, pilot)
    r, _, _ = E16.adaptuj(M, body, seed, zm, "K0", j, oceny=oceny, stare=True, stare_t=stare_t, sondy17=sd, t_bl=t_bl, lr_scale=lr, kroki=kroki, f=f)
    return r


def x1_zamrozony(body, seed, zm, j, pilot):
    M = E16.baza(body, seed)
    sd = sondy(body, seed, zm, pilot)
    kr = {str(t): E15.ocena(M, body, seed, zm, t) for t in T5}
    st = {str(t): E15.ocena(M, body, seed, None, 1000 + t) for t in (0, 100, 300)}
    bl0 = {k: E16.blad_sondy(M, *v) for k, v in sd.items()}
    return dict(krzywa=kr, stary=st, bl={str(t): bl0 for t in T5}, U={str(t): float(M(sd["nowy"][0])[1].mean()) for t in T5}, pchniecia=0, kroki_uczenia=0)


def x4_strumienie(body, seed, zm, rola, pilot):
    """Strumienie pchnięć z zamrożonym modelem bazowym i polityką „cel”: reszty (3 wymiary, jednostki SK) po kolei. rola: cal | test | zmiana."""
    n_str = {"cal": N_CAL, "test": N_TEST, "zmiana": N_CH}[rola]
    dl = 20 if pilot else DL_STR
    if pilot:
        n_str = max(2, n_str // 4)
    M = E16.baza(body, seed)
    baza_id = {"cal": 0, "test": 1000, "zmiana": 2000}[rola]
    zid = 0 if zm is None else 100 * (1 + swiaty().index(zm))
    out = []
    for i in range(n_str):
        w, k = E15.swiat(body, seed, zm, 9000 + 100 * seed + baza_id + zid + i)
        pol = E16.Pol(M, k, w, np.random.default_rng([seed, 77, baza_id + zid + i]), "cel")
        res = []
        for _ in range(int(1.6 * dl)):
            st = w.obs()
            r = pol.krok()
            if r is not None:
                F, y = r
                res.append(((M(F[None])[0][0] - y) / E16.SK).tolist())
            if len(res) == dl:
                break
        out.append(res)
    return dict(strumienie=out, pchniecia=sum(len(s) for s in out))


def z171_zamrozony(body, seed, zm, pilot):
    M = E16.baza(body, seed)
    sd = sondy(body, seed, zm, pilot)
    kr = {str(t): E15.ocena(M, body, seed, zm, t) for t in T9}
    bl0 = {k: E16.blad_sondy(M, *v) for k, v in sd.items()}
    return dict(krzywa=kr, bl={str(t): bl0 for t in T9}, U={str(t): float(M(sd["nowy"][0])[1].mean()) for t in T9}, pchniecia=0, kroki_uczenia=0)


def z171_stary(body, seed):
    M = E16.baza(body, seed)
    return dict(stary={str(t): E15.ocena(M, body, seed, None, 1000 + t) for t in (0, 100, 300)}, pchniecia=0, kroki_uczenia=0)


def z171_ucz(body, seed, zm, j, lr, pilot):
    M = E16.baza(body, seed)
    sd = sondy(body, seed, zm, pilot)
    r, _, _ = E16.adaptuj(M, body, seed, zm, "K0", j, oceny=T9, stare=True, stare_t=(100, 300), sondy17=sd, t_bl=T9, lr_scale=lr)
    return r


def z171_lancuch(body, seed, A, B, lr, pilot):
    M = E16.baza(body, seed)
    E16.adaptuj(M, body, seed, A, "K0", 10, oceny=(), stare=False, lr_scale=lr)
    sd = sondy(body, seed, B, pilot)
    rb, _, _ = E16.adaptuj(M, body, seed, B, "K0", 11, oceny=(0, 300), stare=False, sondy17=sd, t_bl=(0, 300), lr_scale=1.0)  # tempo ustawione już przy A (optymalizator zachowany)
    rb.update(A=A, B=B, pchniecia=2 * E16.N_AD)
    return rb


# ---------------------------------------------------------------- E17-2: bramka akceptacji aktualizacji (PREREG Iteracja 113)
SEEDY172 = list(range(32, 44))


def stan_hash(M):
    """Skrót wag, stanu optymalizatora i generatorów modelu (do testów akceptacji / odrzucenia)."""
    import hashlib
    h = hashlib.sha256()
    for p_ in M.Z.parameters():
        h.update(p_.detach().numpy().tobytes())
    for p_ in M.Z.parameters():
        st = M.opt.state.get(p_, {})
        for k_ in sorted(st):
            v = st[k_]
            h.update((v.numpy() if hasattr(v, "numpy") else np.array(v)).tobytes())
    h.update(M.g.get_state().numpy().tobytes())
    h.update(json.dumps(M.rng.bit_generator.state, default=str).encode())
    return h.hexdigest()


def strata(mu, y):
    return float(min((((np.asarray(mu) - np.asarray(y)) / E16.SK) ** 2).sum(), 50.0))


def decyzja_R1(l_M, l_C):
    """AKCEPTUJ iff średnia strata kandydata < średnia modelu ORAZ kandydat lepszy na ≥ 3 z 5 akcji; reszta (w tym niejednoznaczne i remisy) → ODRZUĆ."""
    l_M, l_C = np.asarray(l_M), np.asarray(l_C)
    if len(l_M) == 0:
        return False, False
    lepsze = int((l_C < l_M).sum())
    sr = l_C.mean() < l_M.mean()
    maj = lepsze * 2 > len(l_M)
    return bool(sr and maj), bool(sr != maj or l_C.mean() == l_M.mean())


def bramka(M, body, seed, zm, idx, n=300, oceny=T9, stare_t=(100, 300), sd=None, t_bl=T9, lr_scale=1.0, kroki=None, f=E16.F_NOWE, force=None, debug=None, p_akc=None):
    """Jedna zmiana świata z bramką: po każdym bloku 5 pchnięć kandydat (kopia M) trenowany; następny blok = blok kontrolny sterowany przez M; predykcje obu modeli zapisane przed skutkiem; decyzja R1.
    force: None | 'akceptuj' | 'odrzuc' (tylko testy). Zwraca (wynik, M końcowy)."""
    t0 = time.time()
    kroki = E16.KROKI_AD if kroki is None else kroki
    w, k = E15.swiat(body, seed, zm, 7000 + 10 * seed + idx)
    rng = np.random.default_rng([seed, idx, 93])
    M.od = len(M.X)
    if lr_scale != 1.0:
        for g_ in M.opt.param_groups:
            g_["lr"] *= lr_scale
    pol = E15.Cwicz(M, k, w, rng, "cel", None)
    C, pend, blokdane, bloki = None, [], [], []
    wpis_M = wpis_C = None
    rng_los = np.random.default_rng([seed, idx, 5])  # tylko dla ramienia kontrolnego „losowe przerzedzenie” (p_akc)
    krzywa, stary, bl, Ubl, Nupd, Nprop, Dw = {}, {}, {}, {}, {}, {}, {}
    th0 = [p_.detach().clone() for p_ in M.Z.parameters()]
    n_prop = n_akc = 0
    zdarz = debug.setdefault("zdarzenia", []) if debug is not None else None

    def hak(F):
        if zdarz is not None:
            zdarz.append("przed")
        if C is not None:
            pend.append((F, np.array(pol.M(F[None])[0][0]), np.array(C(F[None])[0][0])))
    pol.przed = hak
    if zdarz is not None:
        orig = w.pchnij
        def wrap(*a, **kw):
            zdarz.append("pchnij")
            return orig(*a, **kw)
        w.pchnij = wrap
    for t in range(n + 1):
        if t in oceny:
            krzywa[str(t)] = E15.ocena(pol.M, body, seed, zm, t)
            if t in stare_t:
                stary[str(t)] = E15.ocena(pol.M, body, seed, None, 1000 + t)
        if sd is not None and t in t_bl:
            bl[str(t)] = {k_: E16.blad_sondy(pol.M, *v) for k_, v in sd.items()}
            Ubl[str(t)] = float(pol.M(sd["nowy"][0])[1].mean())
            Nupd[str(t)] = n_akc * kroki
            Nprop[str(t)] = n_prop * kroki
            Dw[str(t)] = float(torch.sqrt(sum(((p_.detach() - q_) ** 2).sum() for p_, q_ in zip(pol.M.Z.parameters(), th0))))
        if t == n:
            break
        n0 = len(pend)
        wyn = pol.krok()
        if wyn is None:
            del pend[n0:]  # pchnięcie niewykonane — bez skutku, bez wpisu
        else:
            blokdane.append(wyn)
        if (t + 1) % E16.CO_UCZ == 0:
            Mc = pol.M
            n_buf = len(Mc.X)
            if C is not None:
                if debug is not None:
                    assert len(Mc.X) == n_buf  # blok kontrolny nie wszedł do bufora przed decyzją
                lM = [strata(a[1], y) for a, (_, y) in zip(pend, blokdane)]
                lC = [strata(a[2], y) for a, (_, y) in zip(pend, blokdane)]
                akc, niejedn = decyzja_R1(lM, lC)
                akc_R1 = bool(akc)
                if p_akc is not None:
                    akc = bool(rng_los.random() < p_akc)
                if force == "akceptuj":
                    akc = True
                elif force == "odrzuc":
                    akc = False
                wpis = dict(blok=len(bloki) + 1, t=t + 1, e_M=float(np.mean(lM)) if lM else None, e_C=float(np.mean(lC)) if lC else None, lepsze=int(sum(c < m for c, m in zip(lC, lM))), n_kontr=len(lM),
                            akceptacja=bool(akc), akceptacja_R1=akc_R1, niejednoznaczne=bool(niejedn), pred_M=[a[1].tolist() for a in pend], pred_C=[a[2].tolist() for a in pend], skutek=[np.asarray(y).tolist() for _, y in blokdane],
                            sondy_M=wpis_M, sondy_C=wpis_C)
                if debug is not None:
                    debug.setdefault("hashe", []).append(dict(przed=stan_hash(Mc), C=stan_hash(C), akc=bool(akc)))
                if akc:
                    n_akc += 1
                    Mc = C
                    pol.M = C
                bloki.append(wpis)
                if debug is not None:
                    debug["hashe"][-1]["po"] = stan_hash(Mc)
            for F, y in blokdane:
                Mc.dodaj(F, y)
            blokdane, pend = [], pend[:0]
            C = None
            if t + 1 < n and len(Mc.X) > Mc.od:
                C = copy.deepcopy(Mc)
                C.ucz_mix(kroki, f)
                n_prop += 1
                wpis_M = {k_: E16.blad_sondy(Mc, *v) for k_, v in sd.items()} if sd is not None else None
                wpis_C = {k_: E16.blad_sondy(C, *v) for k_, v in sd.items()} if sd is not None else None
    wyn = dict(krzywa=krzywa, stary=stary, bl=bl, U=Ubl, nupd=Nupd, nprop=Nprop, dw=Dw, bloki=bloki, kroki_uczenia=n_akc * kroki, kroki_zaproponowane=n_prop * kroki, aktualizacje_podjete=n_prop, aktualizacje_zaakceptowane=n_akc,
               pchniecia=n, czas_s=time.time() - t0)
    return wyn, pol.M


def z172_bramka(body, seed, zm, lr, pilot, **kw):  # kw może zawierać p_akc
    M = E16.baza(body, seed)
    sd = sondy(body, seed, zm, pilot)
    r, _ = bramka(M, body, seed, zm, W171.index(zm), sd=sd, lr_scale=lr, **kw)
    return r


def z172_lancuch_bramka(body, seed, A, B, lr, pilot):
    M = E16.baza(body, seed)
    _, M = bramka(M, body, seed, A, 10, oceny=(), stare_t=(), sd=None, lr_scale=lr)
    sd = sondy(body, seed, B, pilot)
    rb, _ = bramka(M, body, seed, B, 11, oceny=(0, 300), stare_t=(), sd=sd, t_bl=(0, 300), lr_scale=1.0)
    rb.update(A=A, B=B, pchniecia=2 * E16.N_AD)
    return rb


def x5(body, seed, par, pilot):
    """X5: łańcuch A→B (jak w E16 dla K0) z czynnikami: wagi po A {zachowane, reset do bazy} × bufor {z danymi A, bez A}. Mierzy start i koniec na B."""
    sw = swiaty()
    A, B = sw[seed % len(sw)], sw[(seed + 3) % len(sw)]
    M0 = E16.baza(body, seed)
    n0 = len(M0.X)
    M = E16.baza(body, seed)
    E16.adaptuj(M, body, seed, A, "K0", 10, oceny=(), stare=False)
    if par["wagi"] == "reset":
        M.Z.load_state_dict(M0.Z.state_dict())
        M.opt = torch.optim.Adam(M.Z.parameters(), lr=E15.lr_body(body))
    if par["bufor"] == "bezA":
        M.X, M.Y, M.Wb = M.X[:n0], M.Y[:n0], M.Wb[:n0]
    sd = sondy(body, seed, B, pilot)
    rb, _, _ = E16.adaptuj(M, body, seed, B, "K0", 11, oceny=(0, 300), stare=True, stare_t=(0, 300), sondy17=sd, t_bl=(0, 300))
    rb.update(A=A, B=B, pchniecia=2 * E16.N_AD)
    return rb


def komp(a):
    exp, body, seed, klucz, par, pilot = a
    torch.set_num_threads(1)
    f = OUT / exp / f"{body}_s{seed}__{klucz}.json"
    if f.exists():
        return str(f)
    t0 = time.time()
    zm = par.get("zm")
    j = swiaty().index(zm) if zm in swiaty() else 99
    if exp == "e172":
        if os.environ.get("E17_DEADLINE") and time.time() > float(os.environ["E17_DEADLINE"]):
            return "pominiete (termin)"
    if exp.startswith("e171"):
        exp = "e171"
    if exp == "e172":
        swiaty()
        t = par["typ"]
        if t == "zam":
            r = z171_zamrozony(body, seed, zm, pilot)
        elif t == "zam_stary":
            r = z171_stary(body, seed)
        elif t == "ucz":
            r = z171_ucz(body, seed, zm, W171.index(zm), par["lr"], pilot)
        elif t == "bram":
            r = z172_bramka(body, seed, zm, par["lr"], pilot, **({"p_akc": par["p"]} if "p" in par else {}))
        elif par["arm"].startswith("bram"):
            r = z172_lancuch_bramka(body, seed, par["A"], par["B"], par["lr"], pilot)
        else:
            r = z171_lancuch(body, seed, par["A"], par["B"], par["lr"], pilot)
    elif exp == "e171":
        swiaty()
        t = par["typ"]
        if t == "zam":
            r = z171_zamrozony(body, seed, zm, pilot)
        elif t == "zam_stary":
            r = z171_stary(body, seed)
        elif t == "ucz":
            r = z171_ucz(body, seed, zm, W171.index(zm), par["lr"], pilot)
        else:
            r = z171_lancuch(body, seed, par["A"], par["B"], par["lr"], pilot)
    elif exp == "x5":
        r = x5(body, seed, par, pilot)
    elif exp == "x4":
        r = x4_strumienie(body, seed, zm, par["rola"], pilot)
    elif exp == "x1":
        r = x1_zamrozony(body, seed, zm, j, pilot) if par["ramie"] == "zamrozony" else x1_uczenie(body, seed, zm, j, pilot)
    else:  # x2, x3: tylko t = 0 i t = 300
        r = x1_uczenie(body, seed, zm, j, pilot, lr=par.get("lr", 1.0), kroki=par.get("kroki"), f=par.get("f", E16.F_NOWE), oceny=(300,), t_bl=(0, 300), stare_t=(300,))
    r.update(body=body, seed=seed, klucz=klucz, par={k: v for k, v in par.items()}, wall_s=time.time() - t0, rss_mb=rss_mb(), pid=os.getpid())
    f.parent.mkdir(parents=True, exist_ok=True)
    (Path(str(f) + ".tmp")).write_text(json.dumps(r))
    os.replace(str(f) + ".tmp", f)
    return str(f)


def zadania171(stage, pilot):
    Z = []
    LR = dict(std=1.0, kand=0.25, osma=0.125)
    seeds = [PILOT_SEED] if pilot else SEEDY171
    W = [W171[0], W171[5]] if pilot else W171
    for s in seeds:
        for b in BODIES:
            ch = [(W171[0], NSW171[s % 4]), (W171[1], NSW171[(s + 1) % 4]), (NSW171[(s + 2) % 4], W171[0] if s % 2 == 0 else W171[1])]
            if pilot:
                ch = [(W171[0], W171[5])]
            if stage == "a":
                Z.append(("e171", b, s, "zam_stary", dict(typ="zam_stary"), pilot))
                for z in W:
                    Z.append(("e171", b, s, f"zam__{z}", dict(typ="zam", zm=z), pilot))
                    for arm in ("std", "kand"):
                        Z.append(("e171", b, s, f"{arm}__{z}", dict(typ="ucz", zm=z, lr=LR[arm], arm=arm), pilot))
            elif stage == "b":
                for arm in ("std", "kand"):
                    for A, B in ch:
                        Z.append(("e171", b, s, f"lan__{arm}__A{A}__B{B}", dict(typ="lan", A=A, B=B, lr=LR[arm], arm=arm), pilot))
            elif stage == "c" and (s < 26 or pilot):
                for z in W:
                    Z.append(("e171", b, s, f"osma__{z}", dict(typ="ucz", zm=z, lr=LR["osma"], arm="osma"), pilot))
                for A, B in ch:
                    Z.append(("e171", b, s, f"lan__osma__A{A}__B{B}", dict(typ="lan", A=A, B=B, lr=LR["osma"], arm="osma"), pilot))
    return Z


def zadania172(stage, pilot):
    """stage a: główne (jednostka po jednostce, kompletne jednostki); stage b: eksploracyjne G1 (bramka ×1)."""
    Z = []
    LR = dict(std=1.0, kand=0.25, bram4=0.25, bram1=1.0)
    seeds = [PILOT_SEED] if pilot else SEEDY172
    W = [W171[0], W171[5]] if pilot else W171
    arms = ("std", "kand", "bram4") if stage == "a" else (("bram4los",) if stage == "c" else ("bram1",))
    PAKC = json.loads(Path("logs/E17/analiza_e172.json").read_text())["swiaty"] if stage == "c" else None
    for s in seeds:
        for b in BODIES:
            ch = [(W171[0], NSW171[s % 4]), (W171[1], NSW171[(s + 1) % 4]), (NSW171[(s + 2) % 4], W171[0] if s % 2 == 0 else W171[1])]
            if pilot:
                ch = [(W171[0], W171[5])]
            if stage == "a":
                Z.append(("e172", b, s, "zam_stary", dict(typ="zam_stary"), pilot))
                for z in W:
                    Z.append(("e172", b, s, f"zam__{z}", dict(typ="zam", zm=z), pilot))
            for z in W:
                for arm in arms:
                    par_ = dict(typ="bram" if arm.startswith("bram") else "ucz", zm=z, lr=LR.get(arm, 0.25), arm=arm)
                    if arm == "bram4los":
                        par_["p"] = round(float(PAKC[z]["bram4"]["aktualizacje"]["odsetek_akceptacji"][0]), 3)  # ten sam średni odsetek akceptacji co bramka w tym świecie (opisowo, eksploracyjnie)
                    Z.append(("e172", b, s, f"{arm}__{z}", par_, pilot))
            for arm in (arms if stage != "c" else ()):
                for A, B in ch:
                    Z.append(("e172", b, s, f"lan__{arm}__A{A}__B{B}", dict(typ="lan", A=A, B=B, lr=LR[arm], arm=arm), pilot))
    return Z


def zadania(exp, pilot):
    sw = swiaty()
    ss = [PILOT_SEED] if pilot else (SEEDY_X3 if exp in ("x2", "x3", "x5") else SEEDY)
    sw_ = sw[:2] if pilot else sw
    if exp == "x2":
        sw_ = [z for z in ("t_stol", "klocek", "t_naped") if (not pilot or z in sw_ or True)]
        sw_ = sw_[:2] if pilot else sw_
    Z = []
    for s in ss:
        for b in BODIES:
            if exp == "x1":
                for z in sw_:
                    for ramie in ("uczenie", "zamrozony"):
                        Z.append((exp, b, s, f"{ramie}__{z}", dict(zm=z, ramie=ramie), pilot))
            elif exp == "x3":
                cells = [(l, k) for l in LRS for k in STS if (l, k) != (1.0, 60)]
                cells = cells[:2] if pilot else cells
                for z in sw_:
                    for l, k in cells:
                        Z.append((exp, b, s, f"lr{l}_st{k}__{z}", dict(zm=z, lr=l, kroki=k), pilot))
            elif exp == "x5":
                for w_ in ("zachowaj", "reset"):
                    for b_ in ("zA", "bezA"):
                        Z.append((exp, b, s, f"{w_}_{b_}", dict(wagi=w_, bufor=b_), pilot))
            elif exp == "x2":
                for z in sw_:
                    for nm, fv in (("nowe", 1.0), ("pula", None)):
                        Z.append((exp, b, s, f"f{nm}__{z}", dict(zm=z, f=fv), pilot))
            else:
                Z.append((exp, b, s, "stary_cal", dict(zm=None, rola="cal"), pilot))
                Z.append((exp, b, s, "stary_test", dict(zm=None, rola="test"), pilot))
                for z in sw_:
                    Z.append((exp, b, s, f"zmiana__{z}", dict(zm=z, rola="zmiana"), pilot))
    return Z


def bench(P_list=(1, 2, 5, 10)):
    """Wydajność: ta sama składowa (K0, KW, ziarno 100, świat t_tarcie, 300 pchnięć, bez ocen sukcesu) w 1, 2, 5, 10 równoległych procesach."""
    res = {}
    for P_ in P_list:
        t0 = time.time()
        with Pool(P_) as p:
            w = p.map(_bench1, [P_] * P_)
        res[P_] = dict(wall_total_s=time.time() - t0, wall_komp_srednia_s=float(np.mean([x[0] for x in w])), rss_max_mb=max(x[1] for x in w))
        print("bench", P_, res[P_], flush=True)
    base = res[P_list[0]]["wall_komp_srednia_s"]
    for P_ in P_list:
        res[P_]["efektywnosc"] = base / res[P_]["wall_komp_srednia_s"]
    (OUT / "bench.json").write_text(json.dumps(res, indent=1))
    return res


def _bench1(_):
    torch.set_num_threads(1)
    t0 = time.time()
    M = E16.baza("KW", PILOT_SEED)
    E16.adaptuj(M, "KW", PILOT_SEED, swiaty()[0], "K0", 0, oceny=(), stare=False)
    return time.time() - t0, rss_mb()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["zbierz", "bench", "baza171", "baza172"])
    ap.add_argument("--exp", default="x1")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("-P", type=int, default=10)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.etap == "bench":
        bench()
    elif a.etap == "baza172":
        with Pool(a.P) as p:
            p.starmap(E16.baza_przygotuj, [(b, s) for s in SEEDY172 for b in BODIES])
    elif a.etap == "baza171":
        with Pool(a.P) as p:
            p.starmap(E16.baza_przygotuj, [(b, s) for s in SEEDY171 for b in BODIES])
    else:
        if a.pilot:
            os.environ["E17_OUT"] = str(OUT / "pilot")
        Z = zadania172(a.exp[-1], a.pilot) if a.exp.startswith("e172") else (zadania171(a.exp[-1], a.pilot) if a.exp.startswith("e171") else zadania(a.exp, a.pilot))
        print(f"{a.exp}: {len(Z)} składowych, P = {a.P}", flush=True)
        t0 = time.time()
        with Pool(a.P) as p:
            for i, f in enumerate(p.imap_unordered(komp, Z), 1):
                if i % 10 == 0 or i == len(Z):
                    print(f"{time.strftime('%H:%M:%S')} {i}/{len(Z)} gotowe, {time.time() - t0:.0f} s", flush=True)
