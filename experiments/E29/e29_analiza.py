"""E29 etap 1: analiza według E29_PREREGISTRATION.md (zamrożona przed egzaminem). Jednostka: robot. Miara główna: G = liczba celów naprawdę
osiągniętych (≤ 10 px według prawdy) w 40 interakcjach okresu. Pięć tez głównych: przedział 99% (Bonferroni na 5), bootstrap mediany różnic par, rng(0), 10 000.
Trzy wyniki każdej tezy: POTWIERDZONE, ODRZUCONE (przedział wyklucza efekt ≥ najmniejszego ważnego), NIEROZSTRZYGNIĘTE.
  python e29_analiza.py [KATALOG] [ROBOTY a-b]"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
DELTA_ZM, DELTA_G, DELTA_PX, ZM, WSZ = 0.5, 1.0, 5.0, (1, 2, 3, 4), ("A", "B", "C", "D", "E", "E0", "Eaug", "Ebliz")


def boot(d, a):
    r = np.random.default_rng(0); d = np.asarray(d, float); m = np.median(d[r.integers(len(d), size=(10000, len(d)))], 1); return [float(np.percentile(m, a)), float(np.percentile(m, 100 - a))]


def ms(d, a=2.5):
    return dict(mediana=float(np.median(d)), ci=boot(d, a), roboty=[round(float(x), 2) for x in d], dodatnie=int((np.asarray(d) > 0).sum()))


def werdykt(ci, prog=0.0, delta=DELTA_G):
    """Przewaga: POTWIERDZONE, gdy cały przedział > prog; ODRZUCONE, gdy cały przedział < prog + delta (wykluczony efekt ≥ delta); inaczej NIEROZSTRZYGNIĘTE."""
    return "POTWIERDZONE" if ci[0] > prog else "ODRZUCONE" if ci[1] < prog + delta else "NIEROZSTRZYGNIĘTE"


def wczytaj(K, roboty):
    D = {}
    for s in roboty:
        for f in K.glob(f"s{s}_*.pkl"):
            Z = pickle.load(open(f, "rb")); D.setdefault(Z["wariant"], {})[s] = Z
    return D


def G(Z, oi):
    return float(sum(c["trafiony"] for c in Z["okresy"][oi]["cele"])) if oi < len(Z["okresy"]) else np.nan


def analiza(kat="logs/E29/etap1", roboty=range(212, 236)):
    K = R / kat; D = wczytaj(K, roboty); S = [s for s in roboty if all(s in D.get(v, {}) and len(D[v][s]["okresy"]) == 9 for v in WSZ)]; n = len(S)
    g = lambda v, o: np.array([np.mean([G(D[v][s], i) for i in (o if isinstance(o, tuple) else (o,))]) for s in S]); wyn = dict(roboty=S, n=n)
    if n == 0:
        return wyn
    wyn["G_mediana"] = {v: {nm: float(np.median(g(v, o))) for nm, o in (("P0", 0), ("zmiany", ZM), ("R0", 5), ("R1", 6), ("X1", 7), ("X2", 8))} for v in WSZ}
    wyn["G_okresy"] = {v: [float(np.median(g(v, o))) for o in range(9)] for v in WSZ}
    # sondy historii (E): skuteczność decyzji ze zgodną i podmienioną pamięcią
    def sonda(v):
        e, dd, pp = [], [], []
        for s in S:
            so = D[v][s]["sonda"]; e.append(np.mean([(x["zgodna"]["d0"] - x["zgodna"]["d1"]) - (x["podmieniona"]["d0"] - x["podmieniona"]["d1"]) for x in so]))
            dd.append(np.mean([x["roznica_decyzji"] for x in so])); pp.append(np.mean([x["podmieniona"]["przew"] - x["zgodna"]["przew"] for x in so]))
        return np.array(e), np.array(dd), np.array(pp)
    T = {}; a99 = 0.5
    d = g("E", ZM) - g("A", ZM); T["P1: E − A (zmiany)"] = dict(**ms(d, a99), werdykt=werdykt(boot(d, a99), 0.0, DELTA_ZM))
    d = g("C", ZM) - g("B", ZM); T["P2: C − B (zmiany)"] = dict(**ms(d, a99), werdykt=werdykt(boot(d, a99), 0.0, DELTA_ZM))
    es, ds, ps = sonda("E"); T["P3: podmiana historii, skuteczność decyzji E (px)"] = dict(**ms(es, a99), werdykt=werdykt(boot(es, a99), 0.0, DELTA_PX), roznica_decyzji=float(np.median(ds)), przewidywanie_gorsze_o_px=ms(ps))
    d = g("E", 8) - g("Ebliz", 8); T["P4: E − bliźniak bez zmian (X2: uczenie się uczenia)"] = dict(**ms(d, a99), werdykt=werdykt(boot(d, a99)))
    d = g("E", 5) - g("E", 0); ci = boot(d, a99); T["P5: E po powrocie do bazy (R0 − P0)"] = dict(**ms(d, a99), werdykt="POTWIERDZONE" if ci[0] > -DELTA_G else "ODRZUCONE" if ci[1] < -DELTA_G else "NIEROZSTRZYGNIĘTE")
    if n < 24:
        for t in T.values():
            t["werdykt"] = f"NIEROZSTRZYGNIĘTE (bieg niepełny: {n}/24)"
    wyn["tezy_glowne"] = T
    # opisowo (95%)
    O = {f"{a} − {b} ({nm})": ms(g(a, o) - g(b, o)) for nm, o in (("zmiany", ZM), ("X2", 8), ("X1", 7), ("R1", 6), ("R0", 5), ("P0", 0))
         for a, b in (("E", "A"), ("E", "B"), ("E", "C"), ("C", "A"), ("C", "B"), ("B", "A"), ("D", "A"), ("E0", "A"), ("Eaug", "A"), ("Eaug", "E"), ("E", "Ebliz"), ("Eaug", "C"))}
    O["pamięć sytuacji: (E − bliźniak na R1) − (E − bliźniak na X2)"] = ms((g("E", 6) - g("Ebliz", 6)) - (g("E", 8) - g("Ebliz", 8)))
    O["oszczędność: E na R1 − E przy pierwszym spotkaniu tej zmiany (Z1)"] = ms(g("E", 6) - g("E", 1))
    for v in ("B", "C", "D", "E0", "Eaug"):
        if all(D[v][s]["sonda"] for s in S):
            e_, d_, p_ = sonda(v); O[f"sonda {v}: skuteczność zgodna − podmieniona (px)"] = dict(**ms(e_), roznica_decyzji=float(np.median(d_)))
    pol = lambda v: np.array([np.mean([sum(c["trafiony"] for c in D[v][s]["okresy"][o]["cele"] if c["n_po"] > 20) - sum(c["trafiony"] for c in D[v][s]["okresy"][o]["cele"] if c["n_po"] <= 20) for o in ZM]) for s in S])
    for v in WSZ:  # szybka adaptacja w obrębie okresu po zmianie: druga połowa budżetu minus pierwsza
        O[f"adaptacja w okresie zmiany, {v}: G(21–40) − G(1–20)"] = ms(pol(v))
    wyn["opisowo"] = O
    # rozkład błędu: widzenie, przewidywanie, sterowanie (mediany po ruchach, potem mediana po robotach)
    def rozklad(v, okr):
        w = []
        for s in S:
            kr = [k for o in okr if o < len(D[v][s]["okresy"]) for c in D[v][s]["okresy"][o]["cele"] for k in c["kroki"]]; ce = [c for o in okr if o < len(D[v][s]["okresy"]) for c in D[v][s]["okresy"][o]["cele"]]
            w.append([np.median([k["sled"] for k in kr]), np.median([k["przew"] for k in kr]), np.median([k["plan"] for k in kr]), np.median([c["d"] for c in ce]),
                      np.mean([c["zadekl"] and not c["trafiony"] for c in ce]), np.mean([c["ruchy"] for c in ce])])
        m = np.median(np.array(w), 0); return dict(widzenie_px=float(m[0]), przewidywanie_px=float(m[1]), sterowanie_px=float(m[2]), blad_koncowy_px=float(m[3]), falszywe_u_celu=float(m[4]), ruchow_na_cel=float(m[5]))
    wyn["rozklad_bledu"] = {v: dict(P0=rozklad(v, (0,)), zmiany=rozklad(v, ZM), X2=rozklad(v, (8,))) for v in WSZ}
    # własne śledzenie punktu z obrazu (podzbiór: A, B, C, E; okresy 0–2: baza i dwie pierwsze zmiany) wobec uprzywilejowanego pomiaru punktu
    wl = {}; Sw = [s for s in S if all(s in D.get(v + "_w", {}) and len(D[v + "_w"][s]["okresy"]) >= 3 for v in ("A", "B", "C", "E"))]
    if Sw:
        gw = lambda vv, o: np.array([np.mean([G(D[vv][s], i) for i in o]) for s in Sw]); med = lambda vv, klucz, cel=False: float(np.median([np.median([(c[klucz] if cel else k[klucz]) for o in D[vv][s]["okresy"][:3] for c in o["cele"] for k in ([c] if cel else c["kroki"])]) for s in Sw]))
        for v in ("A", "B", "C", "E"):
            wl[v] = dict(G_wlasne=float(np.median(gw(v + "_w", (0, 1, 2)))), G_idealne=float(np.median(gw(v, (0, 1, 2)))), strata_przez_widzenie=ms(gw(v, (0, 1, 2)) - gw(v + "_w", (0, 1, 2))),
                         widzenie_px=med(v + "_w", "sled"), przewidywanie_px_wlasne=med(v + "_w", "przew"), przewidywanie_px_idealne=med(v, "przew"), sterowanie_px_wlasne=med(v + "_w", "plan"),
                         blad_koncowy_wlasne=med(v + "_w", "d", True), blad_koncowy_idealne=med(v, "d", True), falszywe_u_celu=float(np.median([np.mean([c["zadekl"] and not c["trafiony"] for o in D[v + "_w"][s]["okresy"] for c in o["cele"]]) for s in Sw])))
        wl["roznice_na_zmianach"] = {f"{a}_w − {b}_w": ms(gw(a + "_w", (1, 2)) - gw(b + "_w", (1, 2))) for a, b in (("E", "A"), ("C", "B"), ("B", "A"), ("C", "A"), ("E", "B"))}; wl["roboty"] = Sw
    wyn["wlasne_sledzenie"] = wl
    # cele znane (pudełko dzieciństwa) i nowe (poza nim): odsetek osiągniętych wśród podjętych, wszystkie okresy
    wyn["cele_znane_nowe"] = {v: {nm: float(np.median([np.mean([c["trafiony"] for o in D[v][s]["okresy"] for c in o["cele"] if c["nowe"] == kl]) for s in S])) for nm, kl in (("znane", 0), ("nowe", 1))} for v in WSZ}
    # koszt
    wyn["koszt"] = {v: {k: float(np.median([D[v][s]["koszt"][k] for s in S])) for k in ("t_decyzje_s", "t_uczenie_w_ruchu_s", "t_sen_s", "kroki_sen", "t_dane_s", "zegar_s")} for v in WSZ}
    wyn["bramka_1"] = bool(T["P1: E − A (zmiany)"]["werdykt"] == "POTWIERDZONE" or O["Eaug − A (zmiany)"]["ci"][0] > 0)
    json.dump(wyn, open(K / "analiza.json", "w"), ensure_ascii=False, indent=1); return wyn


if __name__ == "__main__":
    kat = sys.argv[1] if len(sys.argv) > 1 else "logs/E29/etap1"; a, b = map(int, sys.argv[2].split("-")) if len(sys.argv) > 2 else (212, 235); w = analiza(kat, range(a, b + 1))
    print(json.dumps({k: w.get(k) for k in ("roboty", "G_okresy")}, ensure_ascii=False))
    for k, v in w.get("tezy_glowne", {}).items():
        print(k, "| mediana", round(v["mediana"], 2), "ci99", [round(x, 2) for x in v["ci"]], "|", v["werdykt"])
