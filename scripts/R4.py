"""R4 (tylko symulacja): zmiana tarcia podkładki przy pchaniu klocka — prosta korekta vs jeden model vs pięć modeli.

Świat i modele jak w E9 (scripts/E9.py). Przed zmianą: modele nauczone na 2000 losowych pchnięć ucznia L z E9 (te same dane
dla wszystkich; uczenie powtórzone na zapisanych pchnięciach — dla 5 sieci daje dokładnie wagi z E9). Po zmianie tarcia klocka
o podkładkę każdy uczeń ma ten sam budżet prawdziwych pchnięć; potem powrót na starą podkładkę.
  A_KOREKTA   bez modelu: reguła HEUR z E9 + poprawka kolejnego pchnięcia o ostatni zmierzony błąd
  A0_HEUR     ta sama reguła bez korekty
  BK_ZAMR     zamrożony jeden model sprzed zmiany + ta sama korekta (bez uczenia po zmianie)
  B_JEDEN     jedna sieć polecenie → przesunięcie, pchnięcia ćwiczebne losowe, uczy się po zmianie
  C_PIEC      pięć sieci, pchnięcia ćwiczebne wybierane po rozbieżności (reguła D z E9), uczy się po zmianie
  C_LOS       pięć sieci, pchnięcia ćwiczebne losowe
  C_SZUM      pięć sieci, pchnięcia ćwiczebne wybierane po przewidzianym szumie (zamiast rozbieżności); ramię pomocnicze
  POMIESZANE  jak C_PIEC, ale skutki pchnięć po zmianie przypisane innym pchnięciom (kontrola negatywna)
Decyzja, którą podejmuje uczeń: długość i kierunek kolejnego pchnięcia (wybór spośród 512 kandydatów według przewidywanego skutku).
Cele testowe są losowane PRZED startem (etap „cele”), zapisane w logs/R4/ i identyczne dla wszystkich wariantów.
"""
import argparse
import dataclasses
import hashlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.sim.pchanie import STOL, Pchanie, w_prostokacie  # noqa: E402

_spec = importlib.util.spec_from_file_location("E9", Path(__file__).with_name("E9.py"))
E9 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E9)

OUT, SRC = Path("logs/R4"), Path("logs/E9")
UCZNIOWIE = ("A_KOREKTA", "A0_HEUR", "BK_ZAMR", "B_JEDEN", "C_PIEC", "C_LOS", "C_SZUM", "POMIESZANE")
Z_MODELEM = ("BK_ZAMR", "B_JEDEN", "C_PIEC", "C_LOS", "C_SZUM", "POMIESZANE")
UCZY_SIE = ("B_JEDEN", "C_PIEC", "C_LOS", "C_SZUM", "POMIESZANE")
ZMIANY = (0.5, 2.0)  # mnożniki tarcia klocka o podkładkę
N_PO, N_POWROT, CO_UCZ = 300, 50, 5  # budżet pchnięć po zmianie, pchnięcia po powrocie, uczenie co tyle pchnięć
OCENY = (0, 5, 10, 25, 50, 75, 100, 150, 200, 300)  # po tylu pchnięciach od zmiany ocena na celach testowych
KRYT = (5.0, 5.0)  # sukces: błąd ≤ 5 mm i ≤ 5° (próg główny E9)
N_CELOW = 50


def nazwa_zrodla(zrodlo, body, seed):
    """Plik ucznia L z E9, z którego biorę dane sprzed zmiany: bieg główny, pilot albo strojenie (wybrane ustawienia)."""
    if zrodlo == "stroj":
        w = json.loads((SRC / "wybor.json").read_text())[body]
        return f"lr{w['lr']}k{w['kroki']}_{body}_lata1_L_s{seed}"
    return f"{zrodlo}_{body}_lata1_L_s{seed}"


def _zapisz(f, zapis):
    tmp = f.with_name(f"{f.stem}.{os.getpid()}{f.suffix}")
    zapis(tmp)
    os.replace(tmp, f)


class ModelE(E9.Model):
    """Model z E9 z dowolną liczbą sieci (jedna sieć: bez losowych wag przykładów) i z uczeniem po zmianie podkładki."""

    def __init__(s, seed, lr, E=5):
        super().__init__(seed, lr)
        if E != 5:
            s.Z = E9.Zespol(E=E, seed=seed)
            s.opt = torch.optim.Adam(s.Z.parameters(), lr=lr)
        s.od, s.pom_po = 0, False  # od: pierwszy przykład z bieżącej podkładki; pom_po: mieszaj skutki w bieżącym okresie

    def dodaj(s, x, y):
        super().dodaj(x, y)
        if s.Z.E == 1:
            s.Wb[-1] = np.ones(1, int)
        if s.pom_po and len(s.Y) - s.od > 1:  # kontrola negatywna: zamiana skutku z innym pchnięciem z tej samej podkładki
            j = s.od + s.rng.integers(len(s.Y) - s.od - 1)
            s.Y[-1], s.Y[j] = s.Y[j], s.Y[-1]

    def ucz_mix(s, kroki, f, B=64):
        """Uczenie po zmianie: f = udział przykładów z bieżącej podkładki we wsadzie (None = losowo z całej puli)."""
        X, Y, W = (torch.tensor(np.array(v), dtype=torch.float32) for v in (s.X, s.Y, s.Wb))
        n, od = len(X), s.od
        nb = 0 if (f is None or n == od or od == 0) else int(round(f * B))
        for _ in range(kroki):
            if nb == 0:
                idx = torch.randint(n, (s.Z.E, B), generator=s.g)
            else:
                idx = od + torch.randint(n - od, (s.Z.E, nb), generator=s.g)
                if nb < B:
                    idx = torch.cat([idx, torch.randint(od, (s.Z.E, B - nb), generator=s.g)], 1)
            mu, lv = s.Z(X[idx])
            loss = (W.T.gather(1, idx)[..., None] * 0.5 * (lv + (Y[idx] - mu) ** 2 / lv.exp())).mean()
            s.opt.zero_grad(); loss.backward(); s.opt.step()


def baza(zrodlo, body, seed, E=5):
    """Model sprzed zmiany: uczenie ucznia L z E9 powtórzone na jego zapisanych pchnięciach (wagi zapamiętane w logs/R4/).
    Po zmianie każdy model startuje ze świeżym stanem optymalizatora i własnymi generatorami — wynik nie zależy od pamięci podręcznej."""
    naz = nazwa_zrodla(zrodlo, body, seed)
    o, z = json.loads((SRC / f"{naz}.json").read_text()), np.load(SRC / f"dane_{naz}.npz")
    X, Y, d = z["X"], z["Y"] * E9.SK, z["dane"]
    # dane ze strojenia E9 (11 kolumn) nie mają numeru pchnięcia: przykład i liczony jako pchnięcie i (rozkład uczenia prawie ten sam)
    t = d[:, 0] if d.shape[1] == 12 else np.arange(len(X))
    M, f = ModelE(seed, o["lr"], E), OUT / f"baza_{naz}_E{E}.pt"
    if f.exists():
        for x, y in zip(X, Y):
            M.dodaj(x, y)
        M.Z.load_state_dict(torch.load(f))
    else:
        i = 0
        for tt in range(o["n_push"]):
            while i < len(t) and t[i] == tt:
                M.dodaj(X[i], Y[i]); i += 1
            if (tt + 1) % 25 == 0 and len(M.X) >= 8:
                M.ucz(o["kroki"])
        assert i == len(t), f"{naz}: do uczenia weszło {i} z {len(t)} zapisanych pchnięć"
        OUT.mkdir(parents=True, exist_ok=True)
        _zapisz(f, lambda p: torch.save(M.Z.state_dict(), p))
    M.opt = torch.optim.Adam(M.Z.parameters(), lr=o["lr"])
    M.g, M.rng = torch.Generator().manual_seed(seed + 11), np.random.default_rng(seed + 12)
    return M, dict(proby=int(o["n_push"]), kroki_uczenia=int(o["n_push"] // 25 * o["kroki"]), lr=o["lr"], kroki=int(o["kroki"]))


def cele(body, seed, n=N_CELOW):
    """Stałe cele testowe (stan startowy, cel): losowane raz, przed startem, i czytane z pliku przez wszystkie warianty."""
    f = OUT / f"cele_{body}_s{seed}_n{n}.npy"
    if not f.exists():
        rng = np.random.default_rng(51_000 + seed)
        los = lambda m: [rng.uniform(STOL[0] + m, STOL[1] - m), rng.uniform(STOL[2] + m, STOL[3] - m), rng.uniform(-np.pi, np.pi)]
        OUT.mkdir(parents=True, exist_ok=True)
        _zapisz(f, lambda p: np.save(p, np.array([los(0.02) + los(0.03) for _ in range(n)])))
    a = np.load(f)
    return [(r[:3], r[3:]) for r in a], hashlib.sha1(a.tobytes()).hexdigest()[:12]


class Korekta:
    """Prosta korekta: do przewidywania reguły (albo zamrożonego modelu) dodaje K × ostatni zmierzony błąd tego przewidywania.
    Postać „stala”: ten sam błąd dla każdego pchnięcia; „prop”: błąd przeskalowany długością pchnięcia. Pamięta jedno pchnięcie."""

    def __init__(s, przew, K, forma, sym):
        s.przew, s.K, s.forma, s.sym = przew, K, forma, sym
        s.reset()

    def reset(s):
        s.e, s.d = np.zeros(3), 1.0

    def __call__(s, st, phi, sk, d):
        skala = (np.asarray(d, float) / s.d)[..., None] if s.forma == "prop" else 1.0
        return s.przew(st, phi, sk, d) + s.K * s.e * skala

    def po(s, st, phi, sk, d, po):
        """Po wykonanym pchnięciu: zmierzony skutek minus to, co przewidywała sama reguła."""
        s.e = E9.skutek(st, po, phi, s.sym) - s.przew(st, np.array([phi]), np.array([sk]), np.array([d]))[0]
        s.d = float(d)


def ocen(przew, we, zad, rng, sym, kryt=KRYT, max_p=E9.MAX_NA_CEL, po=None):
    """Jak E9.ocen (te same losowania), z opcjonalnym wywołaniem `po` po każdym wykonanym pchnięciu (dla korekty)."""
    wyn = []
    for st0, cel in zad:
        we.reset(st0)
        n = 0
        while True:
            st = we.obs()
            p, a = E9.koszt(st, cel, sym)
            if E9.blisko(p, a, kryt) or n == max_p:
                break
            c = E9.kandydaci(we, st, rng)
            if c is None:
                break
            p, a = E9.koszt(E9.nastepny(st, c[0], przew(st, *c)), cel, sym)
            i = int(np.argmin(p + a))
            n += 1
            r = we.pchnij(c[0][i], c[1][i], c[2][i], przed=st)
            if r["poza"]:
                break
            if po is not None and r["wykonane"]:
                po(st, c[0][i], c[1][i], c[2][i], r["po"])
        p, a = E9.koszt(we.stan(), cel, sym)
        wyn.append((bool(E9.blisko(p, a, kryt) and we.lezy()), n, float(p), float(a)))
    w = np.array(wyn, dtype=float)
    return dict(sukces=float(w[:, 0].mean()), pchniec_na_cel=float(w[:, 1].mean()), blad_mm=float(np.median(w[:, 2])), blad_deg=float(np.median(w[:, 3])),
                blad_mm_sr=float(w[:, 2].mean()), blad_deg_sr=float(w[:, 3].mean()))


def podkladka(w, klocek, mnoznik):
    """Zmiana podkładki: tarcie klocka × mnożnik (świat czyta je przy każdym pchnięciu; łata szumu bez zmian)."""
    w.k = dataclasses.replace(klocek, fric=klocek.fric * mnoznik)


def bieg(uczen, body, seed, zmiana, zrodlo="main", f=None, K=1.0, forma="stala", E=5, tag="R4", n_po=N_PO, oceny=OCENY, n_powrot=N_POWROT, n_celow=N_CELOW):
    torch.manual_seed(seed)
    OUT.mkdir(parents=True, exist_ok=True)
    k = E9.BODIES[body]
    sym, t0 = k.sym, time.time()
    zad, skrot = cele(body, seed, n_celow)
    w, we = Pchanie(k, seed=7000 + seed, lata=True), Pchanie(k, seed=8000 + seed, lata=True)
    rng, rng_o = np.random.default_rng(9000 + seed), np.random.default_rng(9500 + seed)
    M, kor, koszt = None, None, dict(proby=0, kroki_uczenia=0)
    if uczen in Z_MODELEM:
        M, koszt = baza(zrodlo, body, seed, 1 if uczen in ("B_JEDEN", "BK_ZAMR") else E)
        przew = lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, sym))[0]
        kroki_ad = int(round(koszt["kroki"] * CO_UCZ / 25))
    else:
        przew = E9.heur(json.loads((SRC / "wybor.json").read_text())[body]["k_obr"])
    if uczen in ("A_KOREKTA", "BK_ZAMR"):
        przew = kor = Korekta(przew, K, forma, sym)

    def ocena():
        if kor is not None:
            kor.reset()
        return ocen(przew, we, zad, rng_o, sym, po=None if kor is None else kor.po)

    log = dict(przed=ocena(), po={}, powrot={}, pchniecia=[])
    uczy, wybiera, n_ucz = uczen in UCZY_SIE, uczen in ("C_PIEC", "C_SZUM", "POMIESZANE"), 0
    for okres, mnoznik, n, kiedy in ((1, zmiana, n_po, oceny), (2, 1.0, n_powrot, (0, n_powrot))):
        podkladka(w, k, mnoznik); podkladka(we, k, mnoznik)
        if uczy:
            M.od, M.pom_po = len(M.X), uczen == "POMIESZANE"
            bledy, bramka = [[] for _ in range(E9.K_REG)], np.zeros(E9.K_REG, int)  # reguła D: bramka postępu w rejonach
        for t in range(n + 1):
            if t in kiedy:
                log["po" if okres == 1 else "powrot"][str(t)] = ocena()
            if t == n or not uczy:
                continue
            st = w.obs()
            c = E9.kandydaci(w, st, rng)
            if c is None:
                w.reset()
            else:
                phi, s, d = c
                i = 0
                if wybiera and rng.random() >= 0.25:
                    mu, U, V = M(E9.cechy(st, phi, s, d, sym))
                    nxt = E9.nastepny(st, phi, mu)
                    ok = w_prostokacie(nxt[:, :2], STOL, 0.03) & (bramka[E9.rejon(nxt, sym)] <= t)
                    wynik = V if uczen == "C_SZUM" else U - V  # C_SZUM: sam przewidziany szum zamiast rozbieżności
                    i = int(np.argmax(np.where(ok, wynik, -np.inf) if ok.any() else wynik))
                r = w.pchnij(phi[i], s[i], d[i], przed=st)
                if r["wykonane"]:
                    x, y = E9.cechy(st, phi[i], s[i], d[i], sym), E9.skutek(st, r["po"], phi[i], sym)
                    mu, U, V = M(x)  # przewidywanie modelu sprzed nauki na tym pchnięciu
                    e, reg0 = mu[0] - y, int(E9.rejon(st, sym))
                    if wybiera:
                        bledy[reg0].append(float(np.linalg.norm(e / E9.SK)))
                        if len(bledy[reg0]) >= 10 and np.mean(bledy[reg0][-5:]) >= np.mean(bledy[reg0][-10:-5]):
                            bramka[reg0] = t + 50
                    M.dodaj(x, y)
                    log["pchniecia"].append([okres, t, None if M.Z.E == 1 else float(U[0]), float(V[0]), float(((e / E9.SK) ** 2).sum()), float(1e3 * np.hypot(e[0], e[1])),
                                             float(np.degrees(abs(e[2]))), float(r["w_lacie"]), float(r["poza"])])
                    if r["poza"]:
                        w.reset()
            if (t + 1) % CO_UCZ == 0 and len(M.X) > M.od:
                M.ucz_mix(kroki_ad, f)
                n_ucz += kroki_ad
        if uczy and okres == 1:  # wagi po zmianie podkładki (po n_po pchnięciach, przed powrotem na starą); pierwszy bieg R4 ich nie zapisywał
            _zapisz(OUT / f"{tag}_{body}_z{zmiana}_{uczen}_s{seed}_po.pt", lambda p: torch.save(M.Z.state_dict(), p))
    out = dict(uczen=uczen, cialo=body, seed=seed, zmiana=zmiana, zrodlo=zrodlo, f=f, K=K, forma=forma, E=0 if M is None else M.Z.E, cele=skrot, n_celow=n_celow,
               oceny=list(oceny), n_po=n_po, n_powrot=n_powrot, kolumny_pchniec=["okres", "t", "U", "V", "blad2", "blad_mm", "blad_deg", "w_lacie", "poza"], **log,
               koszt_z_gory=koszt, kroki_uczenia_po_zmianie=n_ucz, pchniecia_cwiczebne=len(log["pchniecia"]), czas_symulacji_s=w.czas_sym, czas_symulacji_ocen_s=we.czas_sym, czas_s=time.time() - t0)
    (OUT / f"{tag}_{body}_z{zmiana}_{uczen}_s{seed}.json").write_text(json.dumps(out))
    return out


if __name__ == "__main__":
    torch.set_num_threads(1)
    ap = argparse.ArgumentParser()
    ap.add_argument("--uczen", required=True, choices=UCZNIOWIE + ("CELE", "BAZA"))
    ap.add_argument("--body", default="KW", choices=list(E9.BODIES))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--zmiana", type=float, default=0.5)
    ap.add_argument("--zrodlo", default="main")
    ap.add_argument("--f", default=None, help="udział nowych danych we wsadzie: liczba albo „brak”; domyślnie z logs/R4/wybor.json")
    ap.add_argument("--K", type=float, default=None)
    ap.add_argument("--forma", default=None, choices=["stala", "prop"])
    ap.add_argument("--E", type=int, default=5)
    ap.add_argument("--tag", default="R4")
    a = ap.parse_args()
    if a.uczen == "CELE":
        print("koniec CELE", a.body, a.seed, cele(a.body, a.seed)[1])
    elif a.uczen == "BAZA":
        baza(a.zrodlo, a.body, a.seed, a.E)
        print("koniec BAZA", a.body, a.seed, "E", a.E)
    else:
        wyb = json.loads((OUT / "wybor.json").read_text())[a.body] if (OUT / "wybor.json").exists() else {}
        f = wyb.get("f_B" if a.uczen == "B_JEDEN" else "f_C") if a.f is None else (None if a.f == "brak" else float(a.f))
        kk = "_BK" if a.uczen == "BK_ZAMR" else ""  # korekta strojona osobno dla reguły i dla zamrożonego modelu
        K, forma = (wyb.get("K" + kk, 1.0) if a.K is None else a.K), (wyb.get("forma" + kk, "stala") if a.forma is None else a.forma)
        if a.uczen == "A0_HEUR":
            K = 0.0
        o = bieg(a.uczen, a.body, a.seed, a.zmiana, a.zrodlo, f, K, forma, a.E, a.tag)
        print("koniec", a.uczen, a.body, f"z{a.zmiana}", a.seed, "przed", o["przed"]["sukces"], "po", [v["sukces"] for v in o["po"].values()], "powrot", [v["sukces"] for v in o["powrot"].values()], "czas", round(o["czas_s"]))
