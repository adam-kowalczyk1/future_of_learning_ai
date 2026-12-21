"""E28.5 analizy. cz1: 4 ramiona (W5c / MLP × z filtrem lampy / bez) na zapisanych danych 212–223 — EKSPLORACYJNIE (roboty już oglądane, bez werdyktu).
cz3 KATALOG: wybór A/B i sięganie (kryteria: dopisek 6 w E28_PREREGISTRATION.md).
  python e285_analiza.py cz1 | cz3 KATALOG [ROBOTY]"""
import json
import pickle
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]; O = R / "logs/E28/e285"


def boot(d, n=10000, a=2.5):
    r = np.random.default_rng(0); d = np.asarray(d, float); m = np.median(d[r.integers(len(d), size=(n, len(d)))], 1); return [float(np.percentile(m, a)), float(np.percentile(m, 100 - a))]


def ms(d, a=2.5):
    return dict(mediana=float(np.median(d)), ci=boot(d, a=a), roboty=[round(float(x), 3) for x in d])


def cz1():
    ROB = range(212, 224); UCZ = ("W5c", "W5c_bez", "W1_f", "W1_bez", "W5c_pom", "BEZ_OBRAZU", "BEZ_KOMEND", "W5c_300"); bl = {u: {t: [] for t in ("T0", "T1", "T2", "T3")} for u in UCZ}
    for s in ROB:
        P = np.load(O / "modele" / f"s{s}_przewidywania.npz")
        for u in UCZ:
            for t in bl[u]:
                bl[u][t].append(float(np.linalg.norm(P[f"{u}_{t}"] - P[f"prawda_{t}"], axis=1).mean()))
    a = {u: {t: ms(v) for t, v in d.items()} for u, d in bl.items()}; T3 = {u: np.array(bl[u]["T3"]) for u in UCZ}; T0 = {u: np.array(bl[u]["T0"]) for u in UCZ}
    roz = {"struktura_przy_filtrze: W5c − W1_f (T3)": T3["W5c"] - T3["W1_f"], "struktura_bez_filtra: W5c_bez − W1_bez (T3)": T3["W5c_bez"] - T3["W1_bez"],
           "filtr_dla_MLP: W1_f − W1_bez (T3)": T3["W1_f"] - T3["W1_bez"], "filtr_dla_W5c: W5c − W5c_bez (T3)": T3["W5c"] - T3["W5c_bez"],
           "luka_etapu_5: W5c − W1_bez (T3)": T3["W5c"] - T3["W1_bez"], "struktura_przy_filtrze: W5c − W1_f (T0)": T0["W5c"] - T0["W1_f"]}
    wyn = dict(charakter="EKSPLORACYJNY: roboty 212–223 oglądane w etapie 5; bez werdyktu", N=1000, bledy_srednie_px=a,
               roznice={k: dict(**ms(v), lepszy_pierwszy_u=int((v < 0).sum())) for k, v in roz.items()})
    json.dump(wyn, open(O / "cz1.json", "w"), ensure_ascii=False, indent=1); return wyn


def phi(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


def auroc(p, y):
    p, y = np.asarray(p), np.asarray(y, bool)
    if y.all() or (~y).all():
        return None
    r = np.argsort(np.argsort(p)) + 1.0; return float((r[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum()))


def ece(p, y, nb=5):
    p, y = np.asarray(p), np.asarray(y, float); b = np.minimum((p - 0.5) / 0.5 * nb, nb - 1).astype(int); return float(sum(abs(p[b == i].mean() - y[b == i].mean()) * (b == i).mean() for i in range(nb) if (b == i).any()))


UCZ3 = ["W5c", "W1_f", "VS", "LOS", "BEZ_OBRAZU", "BEZ_KOMEND", "W5c_pom", "ZAMIANA", "W1_bez", "W5c_bez", "W5c_300", "ORAKEL", "LIN_PRAWDA"]
UCZCIWE = ["W1_f", "VS", "LOS", "BEZ_OBRAZU", "BEZ_KOMEND"]  # uczciwe kontrole (dopisek 6)
REMIS_PX = 5.0


def miary(pary, u):
    """Na robota: trafność (pary bez remisu), redukcja odległości, strata wobec lepszej komendy (2D, px) i to samo w 3D (mm)."""
    t, red, st, t3, st3 = [], [], [], [], []
    for p in pary:
        w, q = p["uczniowie"][u]["wybor"], p["prawda"]; d = (q["dA"], q["dB"]); D = (q["DA"], q["DB"])
        red.append(q["d0"] - d[w]); st.append(d[w] - min(d)); st3.append(1000 * (D[w] - min(D)))
        if abs(d[0] - d[1]) >= REMIS_PX:
            t.append(d[w] == min(d))
        if abs(D[0] - D[1]) >= 0.005:
            t3.append(D[w] == min(D))
    f = lambda x: float(np.mean(x)) if len(x) else float("nan")
    return dict(trafnosc=f(t), redukcja_px=f(red), strata_px=f(st), trafnosc_3D=f(t3), strata_3D_mm=f(st3), n=len(t))


def cz3(kat, roboty):
    K = R / kat; D = {s: json.load(open(K / f"s{s}_decyzje.json")) for s in roboty if (K / f"s{s}_decyzje.json").exists()}; S = sorted(D)
    kom = {"wszystkie": lambda p: True, "znane_latwe": lambda p: not p["nowe"] and not p["trudne"], "znane_trudne": lambda p: not p["nowe"] and p["trudne"],
           "nowe_latwe": lambda p: p["nowe"] and not p["trudne"], "nowe_trudne": lambda p: p["nowe"] and p["trudne"], "trudne": lambda p: p["trudne"], "nowe": lambda p: p["nowe"]}
    tab = {k: {u: {m: [miary([p for p in D[s]["pary"] if f(p)], u)[m] for s in S] for m in ("trafnosc", "redukcja_px", "strata_px", "trafnosc_3D", "strata_3D_mm")} for u in UCZ3} for k, f in kom.items()}
    med = {k: {u: {m: float(np.nanmedian(v)) for m, v in d.items()} for u, d in t.items()} for k, t in tab.items()}
    W = lambda k, m, u: np.array(tab[k]["W5c"][m]) - np.array(tab[k][u][m])
    roz = {f"{k}: W5c − {u} ({m})": dict(**ms(W(k, m, u), a=0.625), lepszy_u=int((W(k, m, u) > 0).sum()) if m != "strata_px" else int((W(k, m, u) < 0).sum()))
           for k in ("wszystkie", "trudne", "nowe") for u in UCZCIWE + ["W5c_300", "W5c_bez", "W1_bez"] for m in ("trafnosc", "redukcja_px")}
    kal = {}
    for u in ("W5c", "W1_f"):
        p, y = [], []
        for s in S:
            sg = D[s]["sigma_wlasna"][u]
            for q in D[s]["pary"]:
                pr = q["prawda"]
                if abs(pr["dA"] - pr["dB"]) >= REMIS_PX:
                    p.append(phi(abs(q["uczniowie"][u]["margines"]) / (sqrt(2) * sg))); y.append(q["uczniowie"][u]["wybor"] == int(pr["dB"] < pr["dA"]))
        kal[u] = dict(auroc=auroc(p, y), ece=ece(p, y), srednia_pewnosc=float(np.mean(p)), trafnosc=float(np.mean(y)), n=len(y))
    jak = {}
    if all((R / "logs/E28/w5c" / f"s{s}_n1000.json").exists() for s in S):
        e = [json.load(open(R / "logs/E28/w5c" / f"s{s}_n1000.json"))["wyniki"]["W5c"]["T3"]["srednia"] for s in S]; a = tab["wszystkie"]["W5c"]["trafnosc"]
        rk = lambda x: np.argsort(np.argsort(x)); jak = dict(spearman_blad_T3_vs_trafnosc=float(np.corrcoef(rk(e), rk(a))[0, 1]), blad_T3=e, trafnosc=a)
    pocz = {s: dict(start_dq_max=max(p["prawda"]["start_dq"] for p in D[s]["pary"]), start_dI_max=max(p["prawda"]["start_dI"] for p in D[s]["pary"]),
                    remisy=sum(abs(p["prawda"]["dA"] - p["prawda"]["dB"]) < REMIS_PX for p in D[s]["pary"]), pary=len(D[s]["pary"])) for s in S}
    gen = {}
    for s in S:
        f = K / f"s{s}_cele.pkl"
        if f.exists():
            for c in pickle.load(open(f, "rb")):
                for u, sl in c["ocena"]["ramiona"].items():
                    g = gen.setdefault(u, dict(po1=[], koniec=[], kroki_do_10=[], koniec_3D_mm=[], interakcje=[], nowe=[]))
                    g["po1"].append(sl[0]["d2"]); g["koniec"].append(sl[-1]["d2"]); g["koniec_3D_mm"].append(1000 * sl[-1]["d3"]); g["interakcje"].append(sl[-1]["interakcje"]); g["nowe"].append(c["ocena"]["nowe"])
                    g["kroki_do_10"].append(next((i + 1 for i, x in enumerate(sl) if x["d2"] <= 10), None))
    gen_m = {u: dict(po1_mediana=float(np.median(g["po1"])), koniec_mediana=float(np.median(g["koniec"])), koniec_3D_mm_mediana=float(np.median(g["koniec_3D_mm"])),
                     osiagniete_10px=float(np.mean([k is not None for k in g["kroki_do_10"]])), n=len(g["po1"])) for u, g in gen.items()}
    gr = {}  # na robota: mediana końcowego błędu 2D po ≤ 4 własnych krokach
    for s in S:
        f = K / f"s{s}_cele.pkl"
        if f.exists():
            C = pickle.load(open(f, "rb"))
            for u in C[0]["ocena"]["ramiona"]:
                gr.setdefault(u, []).append(float(np.median([c["ocena"]["ramiona"][u][-1]["d2"] for c in C])))
    gen_r = {f"W5c − {u} (koniec 2D, px)": ms(np.array(gr["W5c"]) - np.array(gr[u]), a=0.625) for u in ("W1_f", "VS")} if "W5c" in gr else {}
    wyn = dict(roboty=S, mediany_po_robotach=med, tabela_na_robota=tab, roznice_W5c=roz, kalibracja=kal, jakosc_modelu=jak, stan_poczatkowy=pocz, generowanie=gen_m,
               generowanie_na_robota=gr, generowanie_roznice=gen_r)
    wyn["werdykty"] = werdykty3(wyn)
    json.dump(wyn, open(K / "analiza.json", "w"), ensure_ascii=False, indent=1); return wyn



def werdykty3(w):
    """Dopisek 6 (zamrożone przed egzaminem). Jednostka: robot. Przedziały różnic: bootstrap mediany, 98,75% (Bonferroni na 4 tezy porównawcze)."""
    if len(w["roboty"]) < 12:
        return {d: f"NIEROZSTRZYGNIĘTE (bieg niepełny: {len(w['roboty'])}/12)" for d in ("D1", "D2", "D3", "D4", "D5")}
    T, R_ = w["tabela_na_robota"], w["roznice_W5c"]; c = lambda k, u, m: R_[f"{k}: W5c − {u} ({m})"]["ci"]; W = {}
    waz = float(np.median(T["wszystkie"]["ORAKEL"]["trafnosc"])) >= 0.9 and all(v["start_dI_max"] == 0 and v["start_dq_max"] == 0 for v in w["stan_poczatkowy"].values())
    ci = [c("wszystkie", u, "trafnosc") for u in UCZCIWE]
    W["D1"] = "POTWIERDZONE" if all(x[0] > 0 for x in ci) else "ODRZUCONE" if any(x[1] < 0.05 for x in ci) else "NIEROZSTRZYGNIĘTE"
    ci = [c("wszystkie", u, "redukcja_px") for u in UCZCIWE]
    W["D2"] = "POTWIERDZONE" if all(x[0] > 0 for x in ci) else "ODRZUCONE" if any(x[1] < 2.0 for x in ci) else "NIEROZSTRZYGNIĘTE"
    t = np.array(T["trudne"]["W5c"]["trafnosc"]); ct = boot(t)
    W["D3"] = "POTWIERDZONE" if ct[0] > 0.5 and np.median(t) >= 0.65 else "ODRZUCONE" if ct[1] < 0.55 else "NIEROZSTRZYGNIĘTE"
    n = np.array(T["nowe"]["W5c"]["trafnosc"]); cn = c("nowe", "W1_f", "trafnosc")
    W["D4"] = "POTWIERDZONE" if cn[0] > 0 and np.median(n) >= 0.75 else "ODRZUCONE" if cn[1] < 0 or np.median(n) < 0.6 else "NIEROZSTRZYGNIĘTE"
    g = w.get("generowanie_roznice", {}); cg = [g[f"W5c − {u} (koniec 2D, px)"]["ci"] for u in ("W1_f", "VS")] if g else None
    W["D5"] = "NIEROZSTRZYGNIĘTE (brak danych)" if not cg else "POTWIERDZONE" if all(x[1] < 0 for x in cg) else "ODRZUCONE" if any(x[0] > 0 for x in cg) else "NIEROZSTRZYGNIĘTE"
    W["D3_przedzial_trafnosci_trudnych"] = ct
    if not waz:
        W = {d: "NIEROZSTRZYGNIĘTE (warunek ważności niespełniony)" for d in W}
    W["waznosc"] = waz; return W


def rysunek(kat, roboty, plik, ile=6):
    """Wiersz = jedna para: obraz ucznia przed decyzją (punkt, cel, przewidywane przyszłości A/B W5c i MLP, wybór W5c) | prawdziwy obraz po A | po B."""
    import cv2
    sys.path.insert(0, str(R / "experiments/E28")); from e285_wybor import z_jpg  # noqa: E402
    K = R / kat; wiersze = []; kol = dict(W5c=(40, 110, 230), W1_f=(240, 120, 30), prawda=(20, 170, 90))
    wyb = []
    for s in roboty:
        D = json.load(open(K / f"s{s}_decyzje.json")); P = {p["ocena"]["idx"]: p for p in pickle.load(open(K / f"s{s}_pary.pkl", "rb")) if p["uczen"] is not None}
        for q in D["pary"]:
            if P[q["idx"]]["ocena"]["wynik"]["A"]["obraz"] is not None and abs(q["prawda"]["dA"] - q["prawda"]["dB"]) >= REMIS_PX:
                wyb.append((q, P[q["idx"]]))
    r = np.random.default_rng(5); por = sorted(wyb, key=lambda x: (x[0]["trudne"], x[0]["nowe"])); kom = {}
    for q, p in por:
        kom.setdefault((q["nowe"], q["trudne"]), []).append((q, p))
    for k_ in sorted(kom):
        for i in r.permutation(len(kom[k_]))[: max(1, ile // 4)]:
            wiersze.append(kom[k_][i])
    pt = lambda x: (int(round(x[0])), int(round(x[1])))
    def napis(I, t, y=26, c=(0, 0, 0)):
        cv2.putText(I, t, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 4, cv2.LINE_AA); cv2.putText(I, t, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, c, 1, cv2.LINE_AA)
    def krzyz(I, x, c):
        x = pt(x); cv2.drawMarker(I, x, (255, 255, 255), cv2.MARKER_CROSS, 22, 5); cv2.drawMarker(I, x, c, cv2.MARKER_CROSS, 20, 2)
    rows = []
    for q, p in wiersze:
        U = p["uczen"]; Wn = p["ocena"]["wynik"]; I0 = np.ascontiguousarray(z_jpg(U["I0"])); u0, g = U["u0"], U["g"]; w5 = q["uczniowie"]["W5c"]; w1 = q["uczniowie"]["W1_f"]
        for nm, d in (("W1_f", w1), ("W5c", w5)):
            for j, lab in enumerate("AB"):
                x = d["pred"][j]; cv2.line(I0, pt(u0), pt(x), kol[nm], 3 if (nm == "W5c" and d["wybor"] == j) else 1, cv2.LINE_AA); cv2.circle(I0, pt(x), 6, kol[nm], -1); cv2.putText(I0, lab, (pt(x)[0] + 7, pt(x)[1] - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, kol[nm], 2, cv2.LINE_AA)
        cv2.circle(I0, pt(u0), 7, (255, 255, 255), -1); cv2.circle(I0, pt(u0), 7, (0, 0, 0), 1); krzyz(I0, g, (220, 30, 30))
        lepsze = "AB"[int(q["prawda"]["dB"] < q["prawda"]["dA"])]
        napis(I0, f"robot {q['robot']} {'nowe' if q['nowe'] else 'znane'}, {'trudne' if q['trudne'] else 'latwe'}: W5c wybiera {'AB'[w5['wybor']]}, MLP {'AB'[w1['wybor']]}, lepsze {lepsze}")
        out = [I0]
        for lab in "AB":
            I = np.ascontiguousarray(z_jpg(Wn[lab]["obraz"])); krzyz(I, g, (220, 30, 30)); cv2.circle(I, pt(Wn[lab]["u"]), 7, kol["prawda"], -1); cv2.line(I, pt(u0), pt(Wn[lab]["u"]), kol["prawda"], 2, cv2.LINE_AA)
            napis(I, f"po {lab}: odleglosc od celu {q['prawda']['d' + lab]:.0f} px (3D {1000 * q['prawda']['D' + lab]:.0f} mm)"); out.append(I)
        rows.append(np.concatenate(out, 1))
    L = np.full((40, rows[0].shape[1], 3), 255, np.uint8)
    cv2.putText(L, "bialy: punkt chwytaka teraz   czerwony krzyz: cel   niebieski: przewidywanie W5c (gruba linia = wybor)   pomaranczowy: MLP   zielony: prawdziwy skutek", (10, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
    A = np.concatenate(rows + [L], 0); A = cv2.resize(A, (A.shape[1] * 3 // 5, A.shape[0] * 3 // 5), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(R / plik), A[..., ::-1]); return len(rows)




def pakietA(kat="logs/E28/e285/pakietA", roboty=range(224, 236), geom="logs/E28/e285/geometria"):
    """Dopisek 7: H1, H4a, H4b, H5a, H5b (12 świeżych robotów 224–235, N = 1000), H2a, H2b (geometria tych robotów). Różnice: bootstrap mediany, 98,75%."""
    K = R / kat; O_ = [json.load(open(f)) for s in roboty if (f := K / f"s{s}_n1000.json").exists()]; S = [o["seed"] for o in O_]
    sr = lambda o, u, t: o["wyniki"][u][t]["srednia"]; UCZ = list(O_[0]["wyniki"]) if O_ else []
    tab = {u: {t: ms([sr(o, u, t) for o in O_]) for t in ("T0", "T1", "T2", "T3")} for u in UCZ}
    d = lambda a, b, t: np.array([sr(o, a, t) - sr(o, b, t) for o in O_]); A = 0.625
    roz = {"H1: W5c_wyr − W1_f (T3)": ms(d("W5c_wyr", "W1_f", "T3"), a=A), "W5c_bez − W1_bez (T3)": ms(d("W5c_bez", "W1_bez", "T3"), a=A), "W1_f − W1_bez (T3)": ms(d("W1_f", "W1_bez", "T3"), a=A),
           "W5c_wyr − W5c_bez (T3)": ms(d("W5c_wyr", "W5c_bez", "T3"), a=A), "H4b: W5c_auto − W5c_wyr (T3)": ms(d("W5c_auto", "W5c_wyr", "T3"), a=A),
           "H5b: W5c_S − W5c_wyr (T0)": ms(d("W5c_S", "W5c_wyr", "T0"), a=A), "H5b: W5c_S − W5c_wyr (T3)": ms(d("W5c_S", "W5c_wyr", "T3"), a=A),
           "W5c_R − W5c_wyr (T0)": ms(d("W5c_R", "W5c_wyr", "T0"), a=A), "W5c_R − W5c_wyr (T3)": ms(d("W5c_R", "W5c_wyr", "T3"), a=A)} if O_ else {}
    baza = {u: ms([np.nanmean([o["baza_srednia_px"][u]["T0"], o["baza_srednia_px"][u]["T3"]]) for o in O_]) for u in ("W0", "W5c_wyr", "W5c_S", "W5c_R", "W1_f")} if O_ else {}
    det = {k: ms([o["wykrywanie"][k] for o in O_]) for k in ("czulosc", "precyzja", "prog_px", "pary_stoje", "pary_oflagowane")} if O_ else {}
    G = [json.load(open(f)) for s in S if (f := R / geom / f"s{s}.json").exists()]
    geo = dict(abs_log_f=ms([abs(g["log_f"]) for g in G]), abs_log_f_do_Z=ms([abs(g["log_f_do_Z"]) for g in G]), abs_log_stosunek=ms([abs(g["log_blad_stosunku"]) for g in G]),
               blad_katow_sredni=ms([float(np.mean(g["blad_katow"])) for g in G]), kierunek_osi_blad=ms([float(np.mean(g["kierunek_osi_blad"][:4])) for g in G]),
               ogniskowe=[g["ogniskowa"] for g in G]) if G else {}
    W = {}
    if len(O_) < 12:
        W = {h: f"NIEROZSTRZYGNIĘTE (bieg niepełny: {len(O_)}/12)" for h in ("H1", "H4a", "H4b", "H5a", "H5b", "H2a", "H2b")}
    else:
        c = roz["H1: W5c_wyr − W1_f (T3)"]["ci"]; W["H1"] = "POTWIERDZONE" if c[1] < 0 else "ODRZUCONE" if c[0] > -3 else "NIEROZSTRZYGNIĘTE"
        cz, pr = det["czulosc"]["mediana"], det["precyzja"]["mediana"]; W["H4a"] = "POTWIERDZONE" if cz >= 0.95 and pr >= 0.95 else "ODRZUCONE" if cz < 0.8 or pr < 0.8 else "NIEROZSTRZYGNIĘTE"
        c = roz["H4b: W5c_auto − W5c_wyr (T3)"]["ci"]; W["H4b"] = "POTWIERDZONE" if c[1] < 2 else "ODRZUCONE" if c[0] > 2 else "NIEROZSTRZYGNIĘTE"
        b = baza["W5c_S"]["mediana"]; W["H5a"] = "POTWIERDZONE" if b <= 2 else "ODRZUCONE" if b > 5 else "NIEROZSTRZYGNIĘTE"
        c0, c3 = roz["H5b: W5c_S − W5c_wyr (T0)"]["ci"], roz["H5b: W5c_S − W5c_wyr (T3)"]["ci"]
        W["H5b"] = "POTWIERDZONE" if c0[1] < 1 and c3[1] < 1 else "ODRZUCONE" if c0[0] > 1 or c3[0] > 1 else "NIEROZSTRZYGNIĘTE"
        if len(G) < 12:
            W["H2a"] = W["H2b"] = f"NIEROZSTRZYGNIĘTE (geometria {len(G)}/12)"
        else:
            lf, lz = geo["abs_log_f"]["mediana"], geo["abs_log_f_do_Z"]["mediana"]; W["H2a"] = "POTWIERDZONE" if lf >= 0.2 and lz <= 0.1 else "ODRZUCONE" if lz > 0.2 else "NIEROZSTRZYGNIĘTE"
            ls, ka = geo["abs_log_stosunek"]["mediana"], geo["blad_katow_sredni"]["mediana"]
            W["H2b"] = "POTWIERDZONE" if ls <= np.log(1.25) and ka <= 15 else "ODRZUCONE" if ls > np.log(1.5) or ka > 30 else "NIEROZSTRZYGNIĘTE"
    wyn = dict(roboty=S, bledy_srednie_px=tab, roznice=roz, podstawa_srednia_px=baza, wykrywanie=det, geometria=geo, werdykty=W)
    json.dump(wyn, open(K / "analiza.json", "w"), ensure_ascii=False, indent=1); return wyn


def perspektywa(kat="logs/E28/e285/perspektywa", stare="logs/E28/e285/pakietA", roboty=range(224, 236)):
    """Dopisek 8 (H2d): nowa kamera, ile interakcji do T0 ≤ 1,25 × T0 W5c_wyr sprzed zmiany; W5c_poza_K20 − W1_dostrojony_K20 na T3 (przedział 98,75%)."""
    K = R / kat; O_ = [(json.load(open(f)), json.load(open(R / stare / f"s{s}_n1000.json"))) for s in roboty if (f := K / f"s{s}.json").exists() and (R / stare / f"s{s}_n1000.json").exists()]
    sr = lambda o, u, t: o["wyniki"][u][t]["srednia"]; KI = (5, 10, 20); krok, tab = [], {}
    for n, a in O_:
        prog = 1.25 * a["wyniki"]["W5c_wyr"]["T0"]["srednia"]; krok.append(next((k for k in KI if sr(n, f"W5c_poza_K{k}", "T0") <= prog), None))
    for u in (O_[0][0]["wyniki"] if O_ else []):
        tab[u] = {t: ms([sr(n, u, t) for n, _ in O_]) for t in ("T0", "T3")}
    d = ms([sr(n, "W5c_poza_K20", "T3") - sr(n, "W1_dostrojony_K20", "T3") for n, _ in O_], a=0.625) if O_ else None
    W = f"NIEROZSTRZYGNIĘTE (bieg niepełny: {len(O_)}/12)" if len(O_) < 12 else \
        "POTWIERDZONE" if sum(k is not None and k <= 10 for k in krok) >= 9 and d["ci"][1] < 0 else "ODRZUCONE" if sum(k is None for k in krok) >= 6 else "NIEROZSTRZYGNIĘTE"
    wyn = dict(roboty=[n["robot"] for n, _ in O_], T0_przed_zmiana=[sr(a, "W5c_wyr", "T0") for _, a in O_], interakcje_do_kryterium=krok, bledy_srednie_px=tab, roznica_T3_K20=d,
               obrot_oszacowany=[n["info"]["poza_K20"].get("obrot_st") for n, _ in O_], werdykt_H2d=W)
    json.dump(wyn, open(K / "analiza.json", "w"), ensure_ascii=False, indent=1); return wyn


def geometria_eksploracyjna(roboty=range(212, 224), geom="logs/E28/e285/geometria"):
    G = [json.load(open(f)) for s in roboty if (f := R / geom / f"s{s}.json").exists()]
    return dict(charakter="EKSPLORACYJNY (212–223)", n=len(G), abs_log_f=ms([abs(g["log_f"]) for g in G]), abs_log_f_do_Z=ms([abs(g["log_f_do_Z"]) for g in G]),
                abs_log_stosunek=ms([abs(g["log_blad_stosunku"]) for g in G]), blad_katow_sredni=ms([float(np.mean(g["blad_katow"])) for g in G]),
                blad_katow_kazdy=[g["blad_katow"] for g in G], kierunek_osi_blad=[g["kierunek_osi_blad"] for g in G],
                starty=[dict(robot=g["robot"], prawie_najlepsze=g.get("prawie_najlepsze"), f=[round(x["ogniskowa"]) for x in g.get("starty", []) if x["strata"] <= 1.1 * min(y["strata"] for y in g["starty"])],
                             rozn_px=[round(x["rozn_przewidywan_px"], 2) for x in g.get("starty", []) if x["strata"] <= 1.1 * min(y["strata"] for y in g["starty"])]) for g in G])

if __name__ == "__main__":
    if sys.argv[1] == "rysunek":
        print(rysunek(sys.argv[2], [int(x) for x in sys.argv[3].split(",")], sys.argv[4])); sys.exit()
    if sys.argv[1] == "pakietA":
        w = pakietA(); print(json.dumps(dict(W=w["werdykty"], roz={k: (round(v["mediana"], 2), [round(x, 2) for x in v["ci"]]) for k, v in w["roznice"].items()}, baza=w["podstawa_srednia_px"], det=w["wykrywanie"]), ensure_ascii=False)); sys.exit()
    if sys.argv[1] == "perspektywa":
        w = perspektywa(); print(json.dumps({k: v for k, v in w.items() if k != "bledy_srednie_px"}, ensure_ascii=False)); print({u: (round(v["T0"]["mediana"], 1), round(v["T3"]["mediana"], 1)) for u, v in w["bledy_srednie_px"].items()}); sys.exit()
    if sys.argv[1] == "geom":
        w = geometria_eksploracyjna(); json.dump(w, open(O / "geometria_212_223.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(w, ensure_ascii=False)[:3000]); sys.exit()
    if sys.argv[1] == "cz1":
        w = cz1(); print(json.dumps(w["roznice"], ensure_ascii=False, indent=1)); print({u: {t: round(v["mediana"], 1) for t, v in d.items()} for u, d in w["bledy_srednie_px"].items()})
    else:
        rob = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(212, 224)); w = cz3(sys.argv[2], rob)
        print(json.dumps({k: {u: {m: round(x, 3) for m, x in d.items()} for u, d in w["mediany_po_robotach"][k].items()} for k in ("wszystkie", "trudne", "nowe")}, ensure_ascii=False))
        print(json.dumps(dict(kal=w["kalibracja"], start=w["stan_poczatkowy"], gen=w["generowanie"]), ensure_ascii=False))
