"""E9 — analiza DODATKOWA, NIEZAREJESTROWANA (nie zmienia werdyktu E9): czy 5 modeli zgodnie się myli?

Dzienniki E9 nie zawierają przewidywań 5 modeli przy każdym pchnięciu — zawierają wszystkie pchnięcia w kolejności (cechy, skutek,
numer pchnięcia). Uczenie zespołu jest deterministyczne (stałe ziarna, jeden wątek), więc model, który uczeń miał PRZED każdym
pchnięciem, odtwarzam dokładnie, powtarzając samo uczenie na zapisanych danych (bez symulatora i bez nowych pchnięć); zgodność
sprawdzam z wagami zapisanymi w biegu (po 250, 500 i 2000 pchnięciach; największa różnica wag trafia do pliku wynikowego). Dla każdego pchnięcia: rozbieżność 5 modeli (U — ta sama
wielkość, której używają uczniowie D0 i D), przewidziany szum (V) i rzeczywisty błąd przewidywania średniej zespołu.

Użycie: E9_zgodnosc.py [P]   →  logs/E9/zgodnosc/<bieg>.npz (na pchnięcie) i logs/E9/zgodnosc_modeli.json
"""
import importlib.util
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

spec = importlib.util.spec_from_file_location("E9", Path(__file__).with_name("E9.py"))
E9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E9)

D, OUT = Path("logs/E9"), Path("logs/E9/zgodnosc")
UCZ, BODIES, SEEDS, LATA = ("D0", "D"), ("KW", "PR"), tuple(range(12)), 1
DUZY, NISKA = 0.90, 0.50  # „duży błąd” = górne 10% błędu; „niska rozbieżność” = dolne 50% rozbieżności
DUZY_MM = (10.0, 20.0)  # drugi sposób: „duży błąd” = błąd położenia większy niż tyle milimetrów (stały próg)
KOSZE = 5  # krzywa kalibracji: 5 równolicznych przedziałów rozbieżności
POCZ, KON = (25, 250), (1750, 2000)  # początek (od pierwszego uczenia do 250. pchnięcia) i koniec uczenia


def odtworz(nazwa):
    """Powtarza uczenie biegu na zapisanych danych; zwraca wiersze (t, w_lacie, poza, U, V, błąd², błąd mm, błąd °) i różnicę wag."""
    o = json.loads((D / f"{nazwa}.json").read_text())
    z = np.load(D / f"dane_{nazwa}.npz")
    dane, X, Y = z["dane"], z["X"], z["Y"] * E9.SK
    torch.manual_seed(o["seed"]); torch.set_num_threads(1)
    M, i, rows, roznica = E9.Model(o["seed"], o["lr"]), 0, [], {}
    for t in range(o["n_push"]):
        while i < len(dane) and dane[i, 0] == t:
            if len(M.X) >= 8 and t >= 25:  # przewidywanie modelu, który uczeń miał przed tym pchnięciem
                mu, lv = (v.detach().numpy() for v in M.Z(torch.tensor(X[i:i + 1], dtype=torch.float32)))  # (5, 1, 3)
                e = mu.mean(0)[0] * E9.SK - Y[i]
                rows.append((t, dane[i, -1], dane[i, -2], mu.var(0).sum(), np.exp(lv).mean(0).sum(), ((e / E9.SK) ** 2).sum(), 1e3 * np.hypot(e[0], e[1]), np.degrees(abs(e[2]))))
            M.dodaj(X[i], Y[i]); i += 1
        if (t + 1) % 25 == 0 and len(M.X) >= 8:
            M.ucz(o["kroki"])
        for k, f in ((250, f"{nazwa}_t250.pt"), (500, f"{nazwa}_t500.pt"), (o["n_push"], f"{nazwa}.pt")):
            if t + 1 == k and (D / f).exists():
                zap = torch.load(D / f)
                roznica[str(k)] = float(max((zap[n] - p).abs().max() for n, p in M.Z.state_dict().items()))
    assert i == len(dane), f"{nazwa}: do uczenia weszło {i} z {len(dane)} zapisanych pchnięć"
    return np.array(rows, float), roznica


def blokada(pelne=("main_KW_lata1_D0_s0", "main_PR_lata1_D_s5")):
    """Sprawdzenie „do uczenia weszły wszystkie zapisane pchnięcia” (dopisane po błędzie znalezionym w strojeniu R4).
    Dla każdego biegu: (1) ten sam warunek co w odtworz(), liczony na numerach pchnięć bez uczenia; (2) czy zapisane wcześniej odtworzenie
    ma wiersz dla każdego zapisanego pchnięcia od 25. i te same numery pchnięć. Dla biegów `pelne`: całe odtworzenie od nowa z blokadą."""
    out = dict(biegi={}, pelne_powtorzenie={})
    for f in sorted(OUT.glob("main_*.npz")):
        nazwa = f.stem
        o, t = json.loads((D / f"{nazwa}.json").read_text()), np.load(D / f"dane_{nazwa}.npz")["dane"][:, 0]
        i = 0
        for tt in range(o["n_push"]):
            while i < len(t) and t[i] == tt:
                i += 1
        rows = np.load(f)["rows"]
        out["biegi"][nazwa] = dict(zapisanych=len(t), weszlo=i, wszystkie=bool(i == len(t)), wierszy_odtworzenia=len(rows), oczekiwanych=int((t >= 25).sum()),
                                   te_same_pchniecia=bool(len(rows) == (t >= 25).sum() and (rows[:, 0] == t[t >= 25]).all()))
    for nazwa in pelne:
        rows, roznica = odtworz(nazwa)
        stare = np.load(OUT / f"{nazwa}.npz")["rows"]
        out["pelne_powtorzenie"][nazwa] = dict(blokada_przeszla=True, roznica_wag=roznica, max_roznica_wobec_zapisanego_odtworzenia=float(np.abs(rows - stare).max()))
    b = out["biegi"].values()
    out["podsumowanie"] = dict(biegow=len(b), wszystkie_pchniecia_weszly=sum(x["wszystkie"] for x in b), odtworzenie_kompletne=sum(x["te_same_pchniecia"] for x in b),
                               zapisanych_pchniec_razem=sum(x["zapisanych"] for x in b))
    (D / "zgodnosc_blokada.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(out["podsumowanie"], out["pelne_powtorzenie"])


def jeden(nazwa):
    f = OUT / f"{nazwa}.npz"
    if not f.exists():
        rows, roznica = odtworz(nazwa)
        np.savez_compressed(f, rows=rows, roznica=json.dumps(roznica))
    return nazwa


def spearman(a, b):
    if len(a) < 10:
        return None
    r = lambda x: np.argsort(np.argsort(x)).astype(float)
    return float(np.corrcoef(r(a), r(b))[0, 1])


def miary(r):
    """Miary jednego biegu. Kolumny r: t, w_lacie, poza, U, V, błąd², mm, °."""
    t, lat, U, V, err = r[:, 0], r[:, 1] > 0, r[:, 3], r[:, 4], r[:, 5]
    out = dict(n=len(r), U_kwantyle=np.quantile(U, [.1, .5, .9]).tolist(), blad_kwantyle=np.quantile(err, [.1, .5, .9]).tolist(),
               blad_mm_mediana=float(np.median(r[:, 6])), blad_deg_mediana=float(np.median(r[:, 7])))

    def zgodna(m):  # wśród dużych błędów (górne 10% w podzbiorze m): odsetek poprzedzonych niską rozbieżnością (dolne 50% w m)
        if m.sum() < 40:
            return None
        duze = err[m] >= np.quantile(err[m], DUZY)
        return float((U[m][duze] <= np.quantile(U[m], NISKA)).mean())
    def zgodna_mm(m, prog):  # to samo przy stałym progu błędu położenia [mm]; obok odsetek pchnięć z takim błędem
        duze = r[m, 6] > prog
        if m.sum() < 40 or duze.sum() < 5:
            return None, float(duze.mean()) if m.any() else None
        return float((U[m][duze] <= np.quantile(U[m], NISKA)).mean()), float(duze.mean())

    def kalibracja(m):  # średni rzeczywisty błąd w 5 równolicznych przedziałach rozbieżności (od najmniejszej do największej)
        if m.sum() < 50:
            return None
        kosz = np.searchsorted(np.quantile(U[m], np.linspace(0, 1, KOSZE + 1)[1:-1]), U[m], side="right")
        return dict(blad_mm=[float(r[m, 6][kosz == k].mean()) for k in range(KOSZE)], blad_deg=[float(r[m, 7][kosz == k].mean()) for k in range(KOSZE)],
                    blad_modelu=[float(err[m][kosz == k].mean()) for k in range(KOSZE)], rozbieznosc=[float(U[m][kosz == k].mean()) for k in range(KOSZE)])
    okna = dict(caly=t >= 0, poczatek=(t >= POCZ[0]) & (t < POCZ[1]), koniec=(t >= KON[0]) & (t < KON[1]))
    for n, m in okna.items():
        out[f"zgodna_pomylka_{n}"] = zgodna(m)
        out[f"zgodna_pomylka_{n}_poza_lata"] = zgodna(m & ~lat)
        for prog in DUZY_MM:
            out[f"zgodna_pomylka_{n}_ponad_{prog:.0f}mm"], out[f"odsetek_{n}_ponad_{prog:.0f}mm"] = zgodna_mm(m, prog)
            out[f"zgodna_pomylka_{n}_poza_lata_ponad_{prog:.0f}mm"] = zgodna_mm(m & ~lat, prog)[0]
        out[f"kalibracja_{n}"], out[f"kalibracja_{n}_poza_lata"] = kalibracja(m), kalibracja(m & ~lat)
        for gdzie, mm in (("lata", m & lat), ("poza_lata", m & ~lat), ("razem", m)):
            out[f"spearman_U_{n}_{gdzie}"] = spearman(U[mm], err[mm])
            out[f"spearman_V_{n}_{gdzie}"] = spearman(V[mm], err[mm])
            out[f"n_{n}_{gdzie}"] = int(mm.sum())
    # to samo bez trendu uczenia: progi liczone osobno w oknach po 250 pchnięć, potem złożone
    du, ni = np.zeros(len(r), bool), np.zeros(len(r), bool)
    for a in range(0, 2000, 250):
        m = (t >= a) & (t < a + 250)
        if m.sum() >= 40:
            du[m], ni[m] = err[m] >= np.quantile(err[m], DUZY), U[m] <= np.quantile(U[m], NISKA)
    out["zgodna_pomylka_w_oknach_250"] = float(ni[du].mean()) if du.any() else None
    out["udzial_laty_w_duzych_bledach"] = float(lat[err >= np.quantile(err, DUZY)].mean())
    out["udzial_laty_w_pchnieciach"] = float(lat.mean())
    return out


def zbierz():
    out = dict(opis="ANALIZA DODATKOWA, NIEZAREJESTROWANA; nie zmienia werdyktu E9. Rozbieżność U = wariancja średnich 5 modeli (suma po 3 składowych skutku, jednostki modelu); "
                    "błąd = kwadrat błędu średniej zespołu w tych samych jednostkach. „Zgodna pomyłka” = odsetek dużych błędów (górne 10%) poprzedzonych niską rozbieżnością (dolne 50%); "
                    "przy braku związku 0,50, przy idealnym ostrzeganiu 0. Duży błąd liczony na dwa sposoby: górne 10% błędu modelu oraz błąd położenia > 10 mm (i > 20 mm). "
                    "Krzywa kalibracji: średni rzeczywisty błąd w 5 równolicznych przedziałach rozbieżności. Przewidywań 5 modeli nie było w dziennikach: modele sprzed każdego pchnięcia odtworzone przez powtórzenie uczenia na zapisanych danych.",
               definicje=dict(duzy_blad_kwantyl=DUZY, niska_rozbieznosc_kwantyl=NISKA, poczatek=POCZ, koniec=KON, lata=LATA), biegi={}, srednie={}, odtworzenie={})
    for b in BODIES:
        for u in UCZ:
            R, roz = [], []
            for s in SEEDS:
                f = OUT / f"main_{b}_lata{LATA}_{u}_s{s}.npz"
                if f.exists():
                    z = np.load(f)
                    R.append(miary(z["rows"])); roz.append(max(json.loads(str(z["roznica"])).values()))
            if not R:
                continue
            out["biegi"][f"{b}_{u}"] = R
            out["odtworzenie"][f"{b}_{u}"] = dict(n_biegow=len(R), najwieksza_roznica_wag=float(max(roz)))
            sr = {}
            for k in R[0]:
                v = [x[k] for x in R if x[k] is not None]
                if k.endswith("kwantyle"):
                    sr[k] = np.mean(v, 0).round(5).tolist()
                elif k.startswith("kalibracja"):
                    sr[k] = {kk: np.mean([x[kk] for x in v], 0).round(4).tolist() for kk in v[0]} if v else None
                    if v:  # w ilu biegach błąd [mm] w najwyższym przedziale rozbieżności jest większy niż w najniższym
                        sr[k]["biegi_z_bledem_mm_rosnacym_od_1_do_5"] = f"{sum(x['blad_mm'][-1] > x['blad_mm'][0] for x in v)}/{len(v)}"
                elif v:
                    sr[k] = dict(srednia=float(np.mean(v)), odch=float(np.std(v, ddof=1)) if len(v) > 1 else None, n=len(v),
                                 **(dict(dodatnie=int(sum(x > 0 for x in v))) if k.startswith("spearman") else {}))
            out["srednie"][f"{b}_{u}"] = sr
    (D / "zgodnosc_modeli.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for k, sr in out["srednie"].items():
        g = lambda n: "brak" if n not in sr else f"{sr[n]['srednia']:.2f}"
        print(k, "| odtworzenie:", out["odtworzenie"][k], "| zgodna pomyłka: cały", g("zgodna_pomylka_caly"), "w oknach", g("zgodna_pomylka_w_oknach_250"), "początek", g("zgodna_pomylka_poczatek"), "koniec", g("zgodna_pomylka_koniec"),
              "| Spearman U: początek poza łatą", g("spearman_U_poczatek_poza_lata"), "w łacie", g("spearman_U_poczatek_lata"), "koniec poza łatą", g("spearman_U_koniec_poza_lata"), "w łacie", g("spearman_U_koniec_lata"),
              "| > 10 mm: zgodna pomyłka", g("zgodna_pomylka_caly_ponad_10mm"), "przy odsetku pchnięć", g("odsetek_caly_ponad_10mm"), "| > 20 mm:", g("zgodna_pomylka_caly_ponad_20mm"), "przy", g("odsetek_caly_ponad_20mm"),
              "| kalibracja mm (cały bieg, poza łatą):", (sr.get("kalibracja_caly_poza_lata") or {}).get("blad_mm"), "° :", (sr.get("kalibracja_caly_poza_lata") or {}).get("blad_deg"), (sr.get("kalibracja_caly_poza_lata") or {}).get("biegi_z_bledem_mm_rosnacym_od_1_do_5"),
              "| łata w dużych błędach", g("udzial_laty_w_duzych_bledach"), "wobec", g("udzial_laty_w_pchnieciach"))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["blokada"]:
        sys.exit(blokada())
    nazwy = [f"main_{b}_lata{LATA}_{u}_s{s}" for b in BODIES for u in UCZ for s in SEEDS]
    nazwy = [n for n in nazwy if (D / f"{n}.json").exists() and (D / f"dane_{n}.npz").exists()]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        for n in p.imap_unordered(jeden, nazwy):
            pass
    zbierz()
