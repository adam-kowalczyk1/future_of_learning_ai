"""R4: analiza. Użycie: R4_analyze.py wybor | pilot | main

wybor: z biegów strojenia (ziarna 90, 91) wybiera dla każdego ciała K i postać korekty (osobno A_KOREKTA i BK_ZAMR) oraz udział nowych danych
       we wsadzie f osobno dla B_JEDEN i C_PIEC — po polu pod krzywą sukcesu po zmianie; zapisuje logs/R4/wybor.json.
pilot | main: tabele, testy par po ziarnie (średnia z obu zmian), werdykt według planu → logs/R4/analysis_<etap>.json.
Główny prosty punkt odniesienia (decyzja użytkownika 2026-12-09): BK_ZAMR — korekta o ostatni błąd na zamrożonym modelu.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.trials import sign_flip_p  # noqa: E402

D = Path("logs/R4")
BODIES, ZMIANY = ("KW", "PR"), (0.5, 2.0)
UCZNIOWIE = ("A_KOREKTA", "A0_HEUR", "BK_ZAMR", "B_JEDEN", "C_PIEC", "C_LOS", "C_SZUM", "POMIESZANE")
ZIARNA = dict(stroj=(90, 91), pilot=(100, 101), main=tuple(range(12)))
KS, FORMY, FS = (0.0, 0.125, 0.25, 0.5, 0.75, 1.0), ("stala", "prop"), ("brak", "0.25", "0.5", "0.75", "1.0")  # 0,0 i 0,125 dołożone po pierwszej siatce (optimum na dolnym brzegu); K = 0 to koniec zakresu (brak korekty), nie brzeg
PROGI = dict(C_PROSTA=0.05, C_B=0.03, PROSTA_DOROWNUJE=0.02, P=0.01, ODZYSKANIE=0.9, SUSTAIN=2)
DUZY, NISKA, DUZY_MM, START = 0.90, 0.50, 10.0, 25


def wczytaj(tag, body, zm, uczen, seed):
    f = D / f"{tag}_{body}_z{zm}_{uczen}_s{seed}.json"
    return json.loads(f.read_text()) if f.exists() else None


def pole(o):
    """Pole pod krzywą sukcesu po zmianie (trapezy po pchnięciach), podzielone przez budżet."""
    t = np.array(o["oceny"], float)
    s = np.array([o["po"][str(int(x))]["sukces"] for x in t])
    return float(((s[1:] + s[:-1]) / 2 * np.diff(t)).sum() / (t[-1] - t[0]))


def odzyskanie(o):
    """Pierwsza ocena, od której sukces ≥ 0,9 × własny sukces sprzed zmiany w 2 kolejnych ocenach; None, gdy nigdy."""
    prog = PROGI["ODZYSKANIE"] * o["przed"]["sukces"]
    s = [o["po"][str(t)]["sukces"] for t in o["oceny"]]
    for i in range(len(s) - PROGI["SUSTAIN"] + 1):
        if all(v >= prog for v in s[i:i + PROGI["SUSTAIN"]]):
            return o["oceny"][i]
    return None


def mediana_cenz(v):
    """Mediana prób do kryterium; None, gdy nie odzyskała ponad połowa (wartości cenzurowane liczone jako nieskończone)."""
    a = np.sort([np.inf if x is None else x for x in v])
    m = float(np.median(a)) if len(a) else np.inf
    return None if not np.isfinite(m) else m


def spearman(a, b):
    if len(a) < 8:
        return None
    r = lambda x: np.argsort(np.argsort(x)).astype(float)
    c = np.corrcoef(r(a), r(b))[0, 1]
    return None if not np.isfinite(c) else float(c)


def zgodnosc(o):
    """Dla ucznia z zespołem: czy duże błędy przewidywania pchnięć po zmianie były poprzedzone niską rozbieżnością modeli."""
    r = np.array([[np.nan if v is None else v for v in w] for w in o["pchniecia"]], float)
    r = r[r[:, 0] == 1] if len(r) else r
    if len(r) < 40 or np.isnan(r[:, 2]).all():
        return None
    out = {}
    for n, m in (("caly", np.ones(len(r), bool)), ("start", r[:, 1] < START), ("reszta", r[:, 1] >= START)):
        U, V, e2, mm = r[m, 2], r[m, 3], r[m, 4], r[m, 5]
        if len(U) < 8:
            continue
        niska = U <= np.quantile(U, NISKA)
        duze, duze_mm = e2 >= np.quantile(e2, DUZY), mm > DUZY_MM
        out[n] = dict(n=int(m.sum()), zgodna_pomylka_10proc=float(niska[duze].mean()), zgodna_pomylka_10mm=float(niska[duze_mm].mean()) if duze_mm.sum() >= 3 else None,
                      odsetek_ponad_10mm=float(duze_mm.mean()), spearman_U=spearman(U, e2), spearman_V=spearman(V, e2), blad_mm=float(mm.mean()), blad_deg=float(r[m, 6].mean()))
    return out


def sr(v):
    v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else None


def wybor():
    out = {}
    for b in BODIES:
        def tab(tag, uczen):
            v = [pole(o) for zm in ZMIANY for s in ZIARNA["stroj"] if (o := wczytaj(tag, b, zm, uczen, s)) is not None]
            return (float(np.mean(v)), len(v)) if v else (None, 0)
        A = {f"{K}|{fo}": tab(f"stroj-K{K}{fo}", "A_KOREKTA") for K in KS for fo in FORMY}
        BK = {f"{K}|{fo}": tab(f"stroj-K{K}{fo}", "BK_ZAMR") for K in KS for fo in FORMY}
        B = {f: tab(f"stroj-f{f}", "B_JEDEN") for f in FS}
        C = {f: tab(f"stroj-f{f}", "C_PIEC") for f in FS}
        naj = lambda t: max((k for k in t if t[k][0] is not None), key=lambda k: t[k][0])
        a, bk, fb, fc = naj(A), naj(BK), naj(B), naj(C)
        K, forma = a.split("|")
        K_BK, forma_BK = bk.split("|")
        f = lambda x: None if x == "brak" else float(x)
        out[b] = dict(K=float(K), forma=forma, K_BK=float(K_BK), forma_BK=forma_BK, f_B=f(fb), f_C=f(fc), pole_A={k: v[0] for k, v in A.items()}, pole_BK={k: v[0] for k, v in BK.items()}, pole_B={k: v[0] for k, v in B.items()}, pole_C={k: v[0] for k, v in C.items()},
                      n_biegow=dict(A=[v[1] for v in A.values()], BK=[v[1] for v in BK.values()], B=[v[1] for v in B.values()], C=[v[1] for v in C.values()]),
                      K_na_brzegu=float(K) == KS[-1], K_BK_na_brzegu=float(K_BK) == KS[-1], f_B_na_brzegu=fb in (FS[0], FS[-1]), f_C_na_brzegu=fc in (FS[0], FS[-1]))
        print(b, "A:", a, {k: round(v[0], 3) for k, v in A.items() if v[0] is not None}, "| BK:", bk, {k: round(v[0], 3) for k, v in BK.items() if v[0] is not None}, "| B f:", fb, {k: round(v[0], 3) for k, v in B.items() if v[0] is not None},
              "| C f:", fc, {k: round(v[0], 3) for k, v in C.items() if v[0] is not None})
    (D / "wybor.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


def analiza(etap):
    seeds, out = ZIARNA[etap], dict(etap=etap, progi=PROGI)
    for b in BODIES:
        R = {u: {zm: [wczytaj(etap, b, zm, u, s) for s in seeds] for zm in ZMIANY} for u in UCZNIOWIE}
        ob, tab = {}, {}
        for u in UCZNIOWIE:
            tab[u] = {}
            for zm in ZMIANY:
                v = [o for o in R[u][zm] if o is not None]
                if not v:
                    continue
                odz = [odzyskanie(o) for o in v]
                tab[u][str(zm)] = dict(n=len(v), przed=sr([o["przed"]["sukces"] for o in v]), zaraz_po=sr([o["po"]["0"]["sukces"] for o in v]), po_300=sr([o["po"][str(o["oceny"][-1])]["sukces"] for o in v]),
                                       pole=sr([pole(o) for o in v]), odzyskanie_mediana=mediana_cenz(odz), odzyskalo=int(sum(x is not None for x in odz)), odzyskanie=odz,
                                       blad_mm_zaraz_po=sr([o["po"]["0"]["blad_mm"] for o in v]), blad_deg_zaraz_po=sr([o["po"]["0"]["blad_deg"] for o in v]),
                                       blad_mm_po_300=sr([o["po"][str(o["oceny"][-1])]["blad_mm"] for o in v]), blad_deg_po_300=sr([o["po"][str(o["oceny"][-1])]["blad_deg"] for o in v]),
                                       powrot_od_razu=sr([o["powrot"]["0"]["sukces"] for o in v]), powrot_po_50=sr([o["powrot"][str(o["n_powrot"])]["sukces"] for o in v]),
                                       krzywa=[sr([o["po"][str(t)]["sukces"] for o in v]) for t in v[0]["oceny"]], oceny=v[0]["oceny"], czas_s=sr([o["czas_s"] for o in v]),
                                       koszt_z_gory=v[0]["koszt_z_gory"], pchniecia_cwiczebne=sr([o["pchniecia_cwiczebne"] for o in v]))
                if u in ("C_PIEC", "C_LOS", "C_SZUM", "POMIESZANE", "B_JEDEN"):
                    z = [x for x in (zgodnosc(o) for o in v) if x]
                    okna = ("caly", "start", "reszta")
                    tab[u][str(zm)]["zgodnosc"] = {n: {k: sr([x[n][k] for x in z if n in x]) for k in z[0][n]} for n in okna if z and n in z[0]} if z else None
                    bl = [np.array([[np.nan if c is None else c for c in w] for w in o["pchniecia"]], float) for o in v]
                    tab[u][str(zm)]["blad_modelu_mm"] = {n: sr([float(r[(r[:, 0] == 1) & (r[:, 1] >= a) & (r[:, 1] < z_), 5].mean()) for r in bl if ((r[:, 0] == 1) & (r[:, 1] >= a) & (r[:, 1] < z_)).any()])
                                                         for n, a, z_ in (("0-25", 0, 25), ("25-100", 25, 100), ("100-300", 100, 300))}
        # miary na ziarno: średnia z obu zmian (tylko ziarna, w których są obie)
        def na_ziarno(u, fun):
            return [np.mean([fun(R[u][zm][i]) for zm in ZMIANY]) if all(R[u][zm][i] is not None for zm in ZMIANY) else None for i in range(len(seeds))]
        P = {u: na_ziarno(u, pole) for u in UCZNIOWIE}
        testy = {}
        for a_, b_ in (("C_PIEC", "A_KOREKTA"), ("C_PIEC", "B_JEDEN"), ("C_PIEC", "BK_ZAMR"), ("C_PIEC", "C_LOS"), ("C_PIEC", "POMIESZANE"), ("C_PIEC", "A0_HEUR"), ("A_KOREKTA", "A0_HEUR"), ("C_LOS", "B_JEDEN"), ("B_JEDEN", "BK_ZAMR"),
                       ("C_SZUM", "C_PIEC"), ("C_SZUM", "C_LOS"), ("C_SZUM", "BK_ZAMR"), ("BK_ZAMR", "A_KOREKTA")):
            d = [x - y for x, y in zip(P[a_], P[b_]) if x is not None and y is not None]
            if len(d) >= 2:
                testy[f"pole {a_} - {b_}"] = dict(sign_flip_p(d), dodatnie=int(sum(v > 0 for v in d)))
        for u in ("C_PIEC", "C_LOS", "C_SZUM", "B_JEDEN", "POMIESZANE", "A_KOREKTA", "BK_ZAMR"):  # spadek zaraz po zmianie i strata po powrocie wobec własnego sprzed zmiany
            for n, fun in (("spadek_zaraz_po", lambda o: o["przed"]["sukces"] - o["po"]["0"]["sukces"]), ("strata_po_powrocie", lambda o: o["przed"]["sukces"] - o["powrot"]["0"]["sukces"]),
                           ("zysk_300_wobec_0", lambda o: o["po"][str(o["oceny"][-1])]["sukces"] - o["po"]["0"]["sukces"])):
                d = [x for x in na_ziarno(u, fun) if x is not None]
                if len(d) >= 2:
                    testy[f"{n} {u}"] = dict(sign_flip_p(d), dodatnie=int(sum(v > 0 for v in d)))
        g = lambda n: testy.get(n, {})
        ca, cb, ck = g("pole C_PIEC - A_KOREKTA"), g("pole C_PIEC - B_JEDEN"), g("pole C_PIEC - BK_ZAMR")
        ok = lambda t, prog: bool(t) and t["srednia"] >= prog and t["p_jednostronne"] < PROGI["P"]
        ob = dict(tabela=tab, pole_na_ziarno=P, testy=testy,
                  regula=dict(potwierdza=ok(ck, PROGI["C_PROSTA"]) and ok(cb, PROGI["C_B"]), prosta_dorownuje=bool(ck) and ck["srednia"] <= PROGI["PROSTA_DOROWNUJE"], C_nie_lepszy_od_B=bool(cb) and cb["srednia"] <= 0,
                              wobec_reguly_A_potwierdza=ok(ca, PROGI["C_PROSTA"]) and ok(cb, PROGI["C_B"])))
        out[b] = ob
        print(f"--- {b}")
        for u in UCZNIOWIE:
            for zm in ZMIANY:
                t = tab[u].get(str(zm))
                if t:
                    print(f"{u:11s} ×{zm}: przed {t['przed']:.2f} zaraz po {t['zaraz_po']:.2f} po 300 {t['po_300']:.2f} pole {t['pole']:.3f} odzyskanie {t['odzyskanie_mediana']} ({t['odzyskalo']}/{t['n']}) "
                          f"powrót {t['powrot_od_razu']:.2f}/{t['powrot_po_50']:.2f} błąd po 300 {t['blad_mm_po_300']:.1f} mm {t['blad_deg_po_300']:.1f}° czas {t['czas_s']:.0f} s")
        for n, t in testy.items():
            print(f"   {n}: {t['srednia']:+.3f} p = {t['p_jednostronne']:.4f} ({t['dodatnie']}/{t['n_par']})")
        print("   reguła:", ob["regula"])
    r = [out[b]["regula"] for b in BODIES]
    out["werdykt"] = "POTWIERDZONE" if all(x["potwierdza"] for x in r) else "ODRZUCONE" if (all(x["prosta_dorownuje"] for x in r) or all(x["C_nie_lepszy_od_B"] for x in r)) else "NIEROZSTRZYGNIĘTE"
    out["obok_wobec_reguly_A_KOREKTA"] = "potwierdza" if all(x["wobec_reguly_A_potwierdza"] for x in r) else "nie potwierdza"
    dod = {}
    for e in (3, 10):  # dodatkowy test na jednym ziarnie: C_PIEC z 3 i 10 sieciami
        for b in BODIES:
            for zm in ZMIANY:
                o = wczytaj(f"dod-E{e}", b, zm, "C_PIEC", 0)
                if o is not None:
                    dod[f"E{e}_{b}_z{zm}"] = dict(przed=o["przed"]["sukces"], zaraz_po=o["po"]["0"]["sukces"], po_300=o["po"][str(o["oceny"][-1])]["sukces"], pole=pole(o), odzyskanie=odzyskanie(o), zgodnosc=zgodnosc(o))
    if dod:
        out["dodatek_3_i_10_sieci_jedno_ziarno"] = dod
    print(out["werdykt"], "(C wobec BK_ZAMR i B_JEDEN) | obok, C wobec reguły A_KOREKTA:", out["obok_wobec_reguly_A_KOREKTA"])
    (D / f"analysis_{etap}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    wybor() if sys.argv[1] == "wybor" else analiza(sys.argv[1])
