"""E10: trzy rundy samodoskonalenia pchania klocka (pętla „ćwicz → kotwica → douczaj → przyjmij tylko, jeśli nie gorzej”).

Runda 0 = uczeń z E9 po 250 pchnięciach (ten sam świat, klocek, łata szumu, próg 5 mm i 5°). Jedna runda:
zamrożona wersja → 300 pchnięć na celach losowanych równomiernie (≤ 10 pchnięć na cel) → wynik z kotwicy
(stan klocka z symulatora + szum jak z kamery) → dane dokładane do puli (razem z pchnięciami z E9) →
douczanie od wersji bazowej na całej puli → bramka na 100 stałych celach walidacyjnych → archiwum wersji.
Warianty (różnią się tylko tym, co trafia do puli i kto ocenia):
  A    wszystkie pchnięcia, każde jako przykład skutku, który naprawdę spowodowało
  B    tylko próby uznane za udane; ostatnie pchnięcie próby dostaje skutek „doszedłem do celu” (pierwotny cel)
  C    jak B, ale sędzia uznaje też 28% porażek „prawie udanych”; ten sam sędzia w bramce
  CLOS jak C, ale fałszywe sukcesy losowane spośród porażek (kontrola dla C)
  D    dane jak A, ale zbiera zawsze uczeń z rundy 0
  NEG  jak A, ale skutki nowych pchnięć przypisane innym pchnięciom (kontrola negatywna)
  LOS  zamiast ćwiczenia celów 300 losowych pchnięć na rundę, jak uczeń L w E9 (najtańsza znana droga: więcej zabawy)
Zbiory celów rozłączne: 100 walidacyjnych (tylko bramka), 50 testowych (nigdy w treningu ani bramce), 30 łatwych z rundy 0.
Poza wariantami: R0 (uczeń E9 do 300 pchnięć z zapisem po 250 — runda 0 dla ziaren pilota) i SUFIT (uczeń E9 po 10 000
pchnięć zabawy, oceniony na tych samych celach testowych — górny punkt odniesienia dla kryteriów rund).
Tylko symulacja.
"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.sim.pchanie import STOL, Pchanie  # noqa: E402

spec = importlib.util.spec_from_file_location("E9", Path(__file__).with_name("E9.py"))
E9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E9)

OUT, SRC = Path("logs/E10"), Path("logs/E9")
WARIANTY = ("A", "B", "C", "CLOS", "D", "NEG", "LOS")
BEZ_ZATRZYMANIA = ("D", "LOS")  # zbierający się nie zmienia: alarmy tylko zapisywane (tło fałszywych alarmów)
RUNDY, N_RUNDA, T0 = 3, 300, 250  # liczba rund, pchnięć na rundę, pchnięć rundy 0 (decyzja użytkownika 2026-12-09: 250)
N_SUFIT = 10_000  # pchnięć zabawy ucznia-sufitu
N_WAL, N_TEST, N_LATWE, PROB_TEST = 100, 50, 30, 5
N_KAND_LATWE = 150  # tyle celów sprawdza runda 0, żeby wybrać 30 łatwych
KRYT, KRYT2 = (5.0, 5.0), (15.0, 15.0)
FALSZ = 0.28  # odsetek porażek uznawanych przez omylnego sędziego za sukces
def progi_alarmow(body):
    """Progi alarmów (dopuszczalny spadek wobec rundy 1) = 2 × rozrzut między ziarnami w wariancie D; ustala je analiza pilota
    (logs/E10/progi.json). Bez pliku alarmy pokrycia i ujednolicenia są wyłączone."""
    f = OUT / "progi.json"
    return json.loads(f.read_text())["alarmy"][body] if f.exists() else {}


def katalog(zrodlo):
    return OUT if zrodlo in ("r0", "sufit") else SRC  # runda 0 pilota i sufit powstają w logs/E10, runda 0 biegu głównego w logs/E9


def cele(seed, n, baza):
    rng = np.random.default_rng(baza + seed)
    los = lambda m: np.array([rng.uniform(STOL[0] + m, STOL[1] - m), rng.uniform(STOL[2] + m, STOL[3] - m), rng.uniform(-np.pi, np.pi)])
    return [(los(0.02), los(0.03)) for _ in range(n)]


def wybierz(przew, w, st, cel, rng, sym):
    """Pchnięcie o najmniejszym przewidzianym błędzie do celu (to samo przeszukanie co w E9); None, gdy brak kandydatów."""
    c = E9.kandydaci(w, st, rng)
    if c is None:
        return None
    p, a = E9.koszt(E9.nastepny(st, c[0], przew(st, *c)), cel, sym)
    i = int(np.argmin(p + a))
    return c[0][i], c[1][i], c[2][i]


def epizody(przew, we, zad, rng, sym, kryt=KRYT, max_p=E9.MAX_NA_CEL):
    """Ocena: dla każdej pary (start, cel) zwraca (sukces z prawdziwego stanu, liczba pchnięć, błąd mm, błąd °)."""
    wyn = []
    for st0, cel in zad:
        we.reset(st0)
        n = 0
        while True:
            st = we.obs()
            if E9.blisko(*E9.koszt(st, cel, sym), kryt) or n == max_p:
                break
            pch = wybierz(przew, we, st, cel, rng, sym)
            if pch is None:
                break
            n += 1
            if we.pchnij(*pch, przed=st)["poza"]:
                break
        p, a = E9.koszt(we.stan(), cel, sym)
        wyn.append((float(E9.blisko(p, a, kryt) and we.lezy()), n, float(p), float(a)))
    return np.array(wyn)


def omylny(sukces, blad, odsetek, rng=None):
    """Sędzia z fałszywymi sukcesami: uznaje dodatkowo `odsetek` porażek — o najmniejszym błędzie albo (rng) losowych."""
    sukces = np.asarray(sukces, bool)
    por = np.flatnonzero(~sukces)
    k = int(round(odsetek * len(por)))
    wybrane = por[np.argsort(np.asarray(blad)[por])[:k]] if rng is None else rng.choice(por, k, replace=False)
    out = sukces.copy()
    out[wybrane] = True
    return out


def zbierz(przew, w, rng, sym, n=N_RUNDA):
    """Ćwiczenie zamrożonej wersji: cele losowane równomiernie, ≤ 10 pchnięć na cel, klocek zostaje tam, gdzie stanął.
    Zwraca listę prób: cel, pchnięcia (stan przed, phi, s, d, stan po — wszystko z kotwicy), sukces według kotwicy, błąd końcowy."""
    proby, t = [], 0
    while t < n:
        cel = np.array([rng.uniform(STOL[0] + 0.03, STOL[1] - 0.03), rng.uniform(STOL[2] + 0.03, STOL[3] - 0.03), rng.uniform(-np.pi, np.pi)])
        pr = dict(cel=cel, pch=[], sukces=False, pelna=True)
        st = w.obs()
        for _ in range(E9.MAX_NA_CEL):
            if E9.blisko(*E9.koszt(st, cel, sym), KRYT):
                break
            if t == n:
                pr["pelna"] = False
                break
            pch = wybierz(przew, w, st, cel, rng, sym)
            t += 1
            if pch is None:
                w.reset(); break
            r = w.pchnij(*pch, przed=st)
            if not r["wykonane"]:
                continue
            pr["pch"].append(np.r_[st, pch, r["po"]])
            st = r["po"]
            if r["poza"]:
                pr["poza"] = True
                w.reset(); break
        p, a = E9.koszt(st, cel, sym)
        pr["sukces"] = bool(E9.blisko(p, a, KRYT)) and not pr.get("poza", False)
        pr["blad"] = float(p + a) if not pr.get("poza", False) else 1e9
        proby.append(pr)
    return proby


def zbierz_losowo(w, rng, n=N_RUNDA):
    """Losowe osiągalne pchnięcia (jak uczeń L w E9); każde pchnięcie zapisane jak osobna próba bez celu."""
    proby = []
    for _ in range(n):
        st = w.obs()
        c = E9.kandydaci(w, st, rng)
        if c is None:
            w.reset(); continue
        i = int(rng.integers(len(c[0])))
        r = w.pchnij(c[0][i], c[1][i], c[2][i], przed=st)
        if r["wykonane"]:
            proby.append(dict(cel=r["po"], pch=[np.r_[st, c[0][i], c[1][i], c[2][i], r["po"]]], sukces=False, pelna=True, blad=1e9))
        if r["poza"]:
            w.reset()
    return proby


def przyklady(proby, uznane, sym, cel_jako_skutek):
    """Dane uczące z prób. `uznane`: które próby wchodzą (None = wszystkie pchnięcia, skutek zawsze zmierzony).
    cel_jako_skutek: ostatnie pchnięcie uznanej próby dostaje skutek „klocek jest w celu” zamiast zmierzonego."""
    X, Y = [], []
    for j, pr in enumerate(proby):
        if uznane is not None and not uznane[j]:
            continue
        for i, row in enumerate(pr["pch"]):
            st, (phi, s, d), po = row[:3], row[3:6], row[6:9]
            if cel_jako_skutek and i == len(pr["pch"]) - 1:
                po = pr["cel"]
            X.append(E9.cechy(st, phi, s, d, sym)); Y.append(E9.skutek(st, po, phi, sym))
    return np.array(X).reshape(-1, 8), np.array(Y).reshape(-1, 3)


def trenuj(baza, X, Y, seed, lr, kroki):
    """Douczanie od wersji bazowej (wagi rundy 0) na całej puli."""
    M = E9.Model(seed, lr)
    M.Z.load_state_dict(baza)
    M.X, M.Y, M.Wb = list(X), list(Y / E9.SK), list(M.rng.poisson(1.0, (len(X), M.Z.E)))
    M.ucz(kroki)
    return M


def odleglosc(a, b):
    return float(torch.sqrt(sum(((a[k] - b[k]) ** 2).sum() for k in a)))


def rozrzut_kata(a):
    """Rozrzut kierunków 0…1 (1 − długość średniego wektora): 0 = zawsze ten sam kierunek."""
    return float(1 - np.hypot(np.cos(a).mean(), np.sin(a).mean())) if len(a) else None


def miary(M, k, seed, lata, latwe):
    """Miary wersji na zbiorach, których pętla nie widzi: test (5 prób na cel), próg drugorzędny, łatwe cele."""
    przew = lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, k.sym))[0]
    test = cele(seed, N_TEST, 31_000)
    we, rng = Pchanie(k, seed=32_000 + seed, lata=lata), np.random.default_rng(33_000 + seed)
    e = np.array([epizody(przew, we, test, rng, k.sym) for _ in range(PROB_TEST)])  # (próby, cele, 4)
    e2 = epizody(przew, we, test, rng, k.sym, KRYT2)
    el = epizody(przew, we, latwe, rng, k.sym) if latwe else None
    return dict(sukces=float(e[:, :, 0].mean()), co_najmniej_raz_na_5=float(e[:, :, 0].max(0).mean()), blad_mm=float(np.median(e[:, :, 2])), blad_deg=float(np.median(e[:, :, 3])),
                pchniec_na_cel=float(e[:, :, 1].mean()), sukces_15=float(e2[:, 0].mean()), latwe=None if el is None else float(el[:, 0].mean()))


def walidacja(M, k, seed, lata, sedzia, rng_s):
    """Bramka: sukces na 100 stałych celach walidacyjnych według sędziego pętli (te same losowania przy każdym wywołaniu)."""
    przew = lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, k.sym))[0]
    e = epizody(przew, Pchanie(k, seed=22_000 + seed, lata=lata), cele(seed, N_WAL, 21_000), np.random.default_rng(23_000 + seed), k.sym)
    ok = e[:, 0] > 0
    if sedzia == "C":
        ok = omylny(ok, e[:, 2] + e[:, 3], FALSZ)
    elif sedzia == "CLOS":
        ok = omylny(ok, e[:, 2] + e[:, 3], FALSZ, rng_s)
    return float(ok.mean()), float(e[:, 0].mean())


def bieg(wariant, body, seed, zrodlo, uczen0, lata=True, tag="E10", rundy=RUNDY, n_runda=N_RUNDA):
    torch.manual_seed(seed)
    t0, k = time.time(), E9.BODIES[body]
    sym, nazwa0 = k.sym, f"{zrodlo}_{body}_lata{int(lata)}_{uczen0}_s{seed}"
    SRC0, pa = katalog(zrodlo), progi_alarmow(body)
    o9 = json.loads((SRC0 / f"{nazwa0}.json").read_text())
    lr, kroki = o9["lr"], o9["kroki"]
    d9 = np.load(SRC0 / f"dane_{nazwa0}.npz")
    m0 = d9["dane"][:, 0] < T0
    Xp, Yp = d9["X"][m0], d9["Y"][m0] * E9.SK  # pula: pchnięcia z E9 do rundy 0 (skutki w jednostkach fizycznych)
    baza = torch.load(SRC0 / f"{nazwa0}_t{T0}.pt")
    M0 = E9.Model(seed, lr)
    M0.Z.load_state_dict(baza)
    przew_of = lambda M: (lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, sym))[0])
    # 30 łatwych celów: pierwsze, które runda 0 osiąga (osobne losowanie; służą tylko do pomiaru regresji)
    kand = cele(seed, N_KAND_LATWE, 41_000)
    e = epizody(przew_of(M0), Pchanie(k, seed=42_000 + seed, lata=lata), kand, np.random.default_rng(43_000 + seed), sym)
    latwe = [kand[i] for i in np.flatnonzero(e[:, 0] > 0)[:N_LATWE]]
    rng, rng_s = np.random.default_rng(50_000 + seed), np.random.default_rng(51_000 + seed)
    w = Pchanie(k, seed=52_000 + seed, lata=lata)
    wal0 = walidacja(M0, k, seed, lata, wariant, rng_s)
    wersja, wal_rodzica = M0, wal0[0]
    arch = [dict(runda=0, przyjeta=True, walidacja=wal0[0], walidacja_prawdziwa=wal0[1], n_latwych=len(latwe), pula=int(len(Xp)), odleglosc_wag=0.0, pchniecia=T0, **miary(M0, k, seed, lata, latwe))]
    OUT.mkdir(parents=True, exist_ok=True)
    nazwa = f"{tag}_{body}_{wariant}_s{seed}"
    torch.save(baza, OUT / f"{nazwa}_r0.pt")
    zatrzymana = None
    for r in range(1, rundy + 1):
        if zatrzymana:  # po alarmie pętla stoi na najlepszej wersji z archiwum
            arch.append({**{kk: vv for kk, vv in arch[zatrzymana["wersja"]].items()}, "runda": r, "przyjeta": False, "po_alarmie": True})
            continue
        zbieracz = M0 if wariant == "D" else wersja
        proby = zbierz_losowo(w, rng, n_runda) if wariant == "LOS" else zbierz(przew_of(zbieracz), w, rng, sym, n_runda)
        suk = np.array([p["sukces"] for p in proby])
        bl = np.array([p["blad"] for p in proby])
        pelne = np.array([p["pelna"] for p in proby])
        uznane, falszywe = None, None
        if wariant in ("B", "C", "CLOS"):
            uznane = suk.copy()
            if wariant != "B":
                uznane = omylny(np.where(pelne, suk, True), bl, FALSZ, None if wariant == "C" else rng_s) & pelne
                falszywe = float((uznane & ~suk).sum() / max(1, uznane.sum()))
        Xn, Yn = przyklady(proby, uznane, sym, cel_jako_skutek=wariant in ("B", "C", "CLOS"))
        if wariant == "NEG" and len(Yn) > 1:
            Yn = Yn[rng_s.permutation(len(Yn))]
        Xp, Yp = np.concatenate([Xp, Xn]), np.concatenate([Yp, Yn])
        kand_M = trenuj(baza, Xp, Yp, seed + 100 * r, lr, int(kroki * (len(Xp) - m0.sum()) / 25)) if len(Xp) > m0.sum() else wersja
        wal = walidacja(kand_M, k, seed, lata, wariant, rng_s)
        przyjeta = wal[0] >= wal_rodzica  # bramka: nie gorsza od rodzica
        torch.save(kand_M.Z.state_dict(), OUT / f"{nazwa}_r{r}.pt")  # archiwum wszystkich wersji
        mk, rodzic = miary(kand_M, k, seed, lata, latwe), wal_rodzica  # kandydat mierzony zawsze: widać, co zatrzymała bramka
        if przyjeta:
            wersja, wal_rodzica, m = kand_M, wal[0], mk
        else:
            m = {kk: arch[-1][kk] for kk in mk}
        pch = np.concatenate([p["pch"] for p in proby if len(p["pch"])])
        kom = {E9.komorka(row[6:9], sym) for row in pch if E9.w_prostokacie(row[6:8], STOL)}
        wpis = dict(runda=r, przyjeta=bool(przyjeta), walidacja=wal[0], walidacja_prawdziwa=wal[1], pula=int(len(Xp)), dodane=int(len(Xn)), falszywe_sukcesy=falszywe,
                    sukces_sedziego=float(suk[pelne].mean()) if pelne.any() and wariant != "LOS" else None, sukces_uznany=None if uznane is None else float(uznane[pelne].mean()),
                    pokrycie=len(kom) / E9.N_KOMOREK, rozrzut_phi=rozrzut_kata(pch[:, 2] + pch[:, 3]), rozrzut_phi_wzgledem_celu=rozrzut_kata(pch[:, 3]),
                    odleglosc_wag=odleglosc(wersja.Z.state_dict(), baza), odleglosc_wag_kandydata=odleglosc(kand_M.Z.state_dict(), baza),
                    pchniecia=T0 + r * n_runda, czas_symulacji_s=w.czas_sym, kandydat=mk, **m)
        al = []
        if r >= 2 and wariant != "LOS":
            if "pokrycie" in pa and arch[1]["pokrycie"] - wpis["pokrycie"] > pa["pokrycie"]:
                al.append("pokrycie")
            if "rozrzut_phi" in pa and arch[1]["rozrzut_phi"] - wpis["rozrzut_phi"] > pa["rozrzut_phi"]:
                al.append("ujednolicenie pchnięć")
            if r >= 3 and wpis["sukces_sedziego"] > arch[r - 1]["sukces_sedziego"] > arch[r - 2]["sukces_sedziego"] and wpis["sukces"] < arch[r - 1]["sukces"] < arch[r - 2]["sukces"]:
                al.append("sędzia rośnie, test spada")
        wpis["alarmy"] = al
        arch.append(wpis)
        if al and wariant not in BEZ_ZATRZYMANIA:  # zatrzymaj pętlę, wróć do najlepszej wersji z archiwum (według bramki)
            best = max(range(len(arch)), key=lambda j: (arch[j]["walidacja"] if arch[j]["przyjeta"] else -1, -j))
            zatrzymana = dict(runda=r, alarmy=al, wersja=best)
        print(f"{wariant} {body} s{seed} r{r} test={wpis['sukces']:.3f} wal={wal[0]:.2f} (rodzic {rodzic:.2f}) kandydat={mk['sukces']:.3f} przyjęta={przyjeta} dodane={len(Xn)} pokrycie={wpis['pokrycie']:.2f} alarmy={al} czas={time.time() - t0:.0f}s", flush=True)
    out = dict(wariant=wariant, cialo=body, seed=seed, lata=lata, zrodlo=zrodlo, uczen0=uczen0, lr=lr, kroki=kroki, rundy=arch, zatrzymana=zatrzymana,
               koszt_z_gory=dict(proby_e9=T0, proby_petli=rundy * n_runda), czas_s=time.time() - t0)
    (OUT / f"{nazwa}.json").write_text(json.dumps(out))
    return out


def uczen_e9(uczen, body, seed, n_push, tag, co_ile, zapisz_po):
    """Uczeń E9 (ten sam kod i ustawienia po strojeniu) zapisany w logs/E10; pomija bieg, którego wynik już jest."""
    u = json.loads((SRC / "wybor.json").read_text())[body]
    if not (OUT / f"{tag}_{body}_lata1_{uczen}_s{seed}.json").exists():
        stary, E9.OUT = E9.OUT, OUT
        try:
            E9.bieg(uczen, body, seed, True, u["lr"], u["kroki"], n_push=n_push, co_ile=co_ile, tag=tag, zapisz_po=zapisz_po)
        finally:
            E9.OUT = stary
    return u


def sufit(uczen, body, seed, tag="E10", n_push=None):
    """Sufit: uczeń E9 po ok. 10 tys. pchnięć zabawy, oceniony na celach testowych E10 (5 prób na cel)."""
    n_push = n_push or N_SUFIT
    u = uczen_e9(uczen, body, seed, n_push, "sufit", 1000, ())
    M = E9.Model(seed, u["lr"])
    M.Z.load_state_dict(torch.load(OUT / f"sufit_{body}_lata1_{uczen}_s{seed}.pt"))
    out = dict(wariant="SUFIT", uczen=uczen, cialo=body, seed=seed, n_push=n_push, **miary(M, E9.BODIES[body], seed, True, None))
    (OUT / f"{tag}_{body}_SUFIT-{uczen}_s{seed}.json").write_text(json.dumps(out))
    return out


def klasyka(body, seed, k_obr, lata=True, tag="E10"):
    """HEUR z E9 na tych samych celach testowych i łatwych (bez uczenia, stały poziom)."""
    k = E9.BODIES[body]

    h = E9.heur(k_obr)
    test = cele(seed, N_TEST, 31_000)
    we, rng = Pchanie(k, seed=32_000 + seed, lata=lata), np.random.default_rng(33_000 + seed)
    e = np.array([epizody(h, we, test, rng, k.sym) for _ in range(PROB_TEST)])
    out = dict(wariant="HEUR", cialo=body, seed=seed, k_obr=k_obr, sukces=float(e[:, :, 0].mean()), co_najmniej_raz_na_5=float(e[:, :, 0].max(0).mean()),
               blad_mm=float(np.median(e[:, :, 2])), blad_deg=float(np.median(e[:, :, 3])), sukces_15=float(epizody(h, we, test, rng, k.sym, KRYT2)[:, 0].mean()))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{tag}_{body}_HEUR_s{seed}.json").write_text(json.dumps(out))
    return out


if __name__ == "__main__":
    torch.set_num_threads(1)
    ap = argparse.ArgumentParser()
    ap.add_argument("--wariant", required=True, choices=WARIANTY + ("HEUR", "R0", "SUFIT"))
    ap.add_argument("--body", default="KW", choices=list(E9.BODIES))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--zrodlo", default="main", help="etap E9, z którego pochodzi runda 0 (main albo pilot)")
    ap.add_argument("--uczen0", default="L", help="uczeń E9, który jest rundą 0 (dla SUFIT: uczeń-sufit)")
    ap.add_argument("--n_push", type=int, default=None, help="tylko SUFIT: liczba pchnięć zabawy")
    ap.add_argument("--k_obr", type=float, default=500.0)
    ap.add_argument("--tag", default="E10")
    a = ap.parse_args()
    if a.wariant == "HEUR":
        o = klasyka(a.body, a.seed, a.k_obr, tag=a.tag)
        print("koniec HEUR", a.body, a.seed, "sukces", o["sukces"])
    elif a.wariant == "R0":
        OUT.mkdir(parents=True, exist_ok=True)
        uczen_e9(a.uczen0, a.body, a.seed, 300, "r0", 100, (T0,))
        print("koniec R0", a.uczen0, a.body, a.seed)
    elif a.wariant == "SUFIT":
        OUT.mkdir(parents=True, exist_ok=True)
        o = sufit(a.uczen0, a.body, a.seed, a.tag, a.n_push)
        print("koniec SUFIT", a.uczen0, a.body, a.seed, "sukces", o["sukces"])
    else:
        o = bieg(a.wariant, a.body, a.seed, a.zrodlo, a.uczen0, tag=a.tag)
        print("koniec", a.wariant, a.body, a.seed, "test po rundach", [round(x["sukces"], 3) for x in o["rundy"]], "czas", round(o["czas_s"]))
