"""E17-2 — analiza zgodna z PREREG Iteracja 113 (C1–C5 dla bramki G = bram4, wartość dodana V względem ×¼, analiza pierwszych 50 pchnięć eksploracyjnie).
Częściowe wyniki: werdykt tylko gdy gotowe wszystkie 24 jednostki główne. python scripts/E17_2_analiza.py [katalog] [wyjscie.json]"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

DIR = Path("logs/E17/e172")
T9 = ["0", "1", "5", "10", "25", "50", "100", "200", "300"]
W = ["e171_stol14", "e171_stol7", "e171_naped07", "e171_tarcie3", "e171_rozmiar07", "klocek"]
STOLE = ["e171_stol14", "e171_stol7"]
MARG, MARG_BL, PROG_POPR, FRAC, PROG_V = 0.05, 0.25, 0.10, 0.75, 0.03
RNG = np.random.default_rng(172)
G = "bram4"


def wczytaj(d=DIR):
    out = {}
    for f in glob.glob(str(Path(d) / "*.json")):
        r = json.loads(Path(f).read_text())
        out[(r["body"], r["seed"], r["klucz"])] = r
    return out


def ci(v, n=4000):
    v = np.asarray([x for x in v if np.isfinite(x)], float)
    if len(v) < 2:
        return [float(v.mean()) if len(v) else np.nan, np.nan, np.nan]
    b = [v[RNG.integers(len(v), size=len(v))].mean() for _ in range(n)]
    return [float(v.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 5:
        return np.nan
    ra = np.argsort(np.argsort(a[ok])); rb = np.argsort(np.argsort(b[ok]))
    return float(np.corrcoef(ra, rb)[0, 1])


def kompletne(D):
    wym = ["zam_stary"] + [f"{p}__{w}" for p in ("zam", "std", "kand", G) for w in W]
    U = sorted({(b, s) for b, s, _ in D})
    ok = []
    for u in U:
        ch = [k for (b, s, k) in D if (b, s) == u and k.startswith("lan__") and not k.startswith("lan__bram1")]
        if all((*u, k) in D for k in wym) and len([c for c in ch if c.startswith(f"lan__{G}")]) == 3 and len([c for c in ch if c.startswith("lan__std")]) == 3 and len([c for c in ch if c.startswith("lan__kand")]) == 3:
            ok.append(u)
    return U, ok


def main(d=DIR, wyj="logs/E17/analiza_e172.json"):
    D = wczytaj(d)
    Uall, U = kompletne(D)
    g = lambda b, s, k: D.get((b, s, k))
    surv = lambda r, t: r["krzywa"][t]["sukces"]
    out = dict(jednostki_wszystkie_rozpoczete=len(Uall), jednostki_kompletne=len(U), lista_kompletnych=[f"{b}_s{s}" for b, s in U], swiaty={}, kryteria={}, lancuchy={})
    out["czesciowy"] = len(U) < 24
    if len(U) < 2:
        Path(wyj).write_text(json.dumps(out, indent=1)); print("za mało kompletnych jednostek:", len(U)); return out
    S = out["swiaty"]
    for w in W:
        o = {}
        for arm in ("std", "kand", G):
            o[arm] = dict(delta={t: ci([surv(g(*u, f"{arm}__{w}"), t) - surv(g(*u, f"zam__{w}"), t) for u in U]) for t in T9},
                          stary_300=ci([g(*u, f"{arm}__{w}")["stary"]["300"]["sukces"] - g(*u, "zam_stary")["stary"]["300"]["sukces"] for u in U]),
                          blad_wzgl={k: {t: ci([g(*u, f"{arm}__{w}")["bl"][t][k] / (g(*u, f"{arm}__{w}")["bl"]["0"][k] + 1e-9) - 1 for u in U]) for t in T9[1:]} for k in ("nowy", "zad", "stary")},
                          dw300=float(np.mean([g(*u, f"{arm}__{w}")["dw"]["300"] for u in U])))
        r = [g(*u, f"{G}__{w}") for u in U]
        o[G]["aktualizacje"] = dict(podjete=ci([x["aktualizacje_podjete"] for x in r]), zaakceptowane=ci([x["aktualizacje_zaakceptowane"] for x in r]),
                                    odsetek_akceptacji=ci([x["aktualizacje_zaakceptowane"] / max(1, x["aktualizacje_podjete"]) for x in r]),
                                    odsetek_niejednoznacznych=ci([np.mean([b["niejednoznaczne"] for b in x["bloki"]]) for x in r]),
                                    akceptacja_w_blokach_do_50=ci([np.mean([b["akceptacja"] for b in x["bloki"] if b["t"] <= 50]) for x in r]),
                                    kroki_zaakceptowane=float(np.mean([x["kroki_uczenia"] for x in r])), kroki_zaproponowane=float(np.mean([x["kroki_zaproponowane"] for x in r])))
        o["kroki_kand"] = float(np.mean([g(*u, f"kand__{w}")["kroki_uczenia"] for u in U]))
        o["G_minus_kand_300"] = ci([surv(g(*u, f"{G}__{w}"), "300") - surv(g(*u, f"kand__{w}"), "300") for u in U])
        o["G_minus_kand_stary_300"] = ci([g(*u, f"{G}__{w}")["stary"]["300"]["sukces"] - g(*u, f"kand__{w}")["stary"]["300"]["sukces"] for u in U])
        o["G_minus_std_300"] = ci([surv(g(*u, f"{G}__{w}"), "300") - surv(g(*u, f"std__{w}"), "300") for u in U])
        d_std = o["std"]["delta"]["300"]
        o["klasa"] = "szkodliwy" if d_std[2] < -MARG else ("korzystny" if d_std[1] > MARG else "obojetny")
        S[w] = o
    # ---- C1–C5 dla G
    K = out["kryteria"]
    szk = [w for w in STOLE if S[w]["klasa"] == "szkodliwy"]
    if szk:
        popr = ci([np.mean([surv(g(*u, f"{G}__{w}"), "300") - surv(g(*u, f"std__{w}"), "300") for w in szk]) for u in U])
        K["C1"] = dict(swiaty=szk, poprawa=popr, delta_G={w: S[w][G]["delta"]["300"] for w in szk}, spelnione=bool(popr[0] >= PROG_POPR and popr[1] > 0 and all(S[w][G]["delta"]["300"][1] >= -MARG for w in szk)))
    else:
        K["C1"] = dict(swiaty=[], spelnione=None, uwaga="żaden stół nie jest szkodliwy dla standardu")
    kor = [w for w in W if S[w]["klasa"] == "korzystny"]
    if kor:
        ds = [np.mean([surv(g(*u, f"std__{w}"), "300") - surv(g(*u, f"zam__{w}"), "300") for w in kor]) for u in U]
        dg = [np.mean([surv(g(*u, f"{G}__{w}"), "300") - surv(g(*u, f"zam__{w}"), "300") for w in kor]) for u in U]
        roz = ci(np.array(dg) - np.array(ds))
        K["C2"] = dict(swiaty=kor, delta_std=ci(ds), delta_G=ci(dg), roznica=roz, spelnione=bool(np.mean(dg) >= FRAC * np.mean(ds) and roz[1] >= -MARG))
    else:
        K["C2"] = dict(swiaty=[], spelnione=None)
    K["C3"] = dict(po_swiatach={w: dict(delta_G=S[w][G]["delta"]["300"], ok=bool(S[w][G]["delta"]["300"][1] >= -MARG)) for w in W})
    K["C3"]["spelnione"] = bool(all(v["ok"] for v in K["C3"]["po_swiatach"].values()))
    K["C4"] = dict(po_swiatach={w: dict(stary_300=S[w][G]["stary_300"], blad_stary=S[w][G]["blad_wzgl"]["stary"]["300"], ok=bool(S[w][G]["stary_300"][1] >= -MARG and S[w][G]["blad_wzgl"]["stary"]["300"][2] <= MARG_BL)) for w in W})
    K["C4"]["spelnione"] = bool(all(v["ok"] for v in K["C4"]["po_swiatach"].values()))
    # ---- łańcuchy
    ch = {}
    for arm in ("std", "kand", G, "bram1"):
        for (b, s, k), r in D.items():
            if (b, s) in U and k.startswith(f"lan__{arm}__"):
                A, B = r["A"], r["B"]
                ch.setdefault(arm, []).append(dict(u=(b, s), A=A, B=B, start=r["krzywa"]["0"]["sukces"] - surv(g(b, s, f"zam__{B}"), "0"), koniec=r["krzywa"]["300"]["sukces"] - surv(g(b, s, f"zam__{B}"), "300")))
    def agg(arm, wh, pole):
        per = {}
        for c in ch.get(arm, []):
            if wh(c):
                per.setdefault(c["u"], []).append(c[pole])
        return per
    grupy = dict(A_stol=lambda c: c["A"] in STOLE, B_stol=lambda c: c["B"] in STOLE and c["A"] not in STOLE)
    for gn, wh in grupy.items():
        out["lancuchy"][gn] = {}
        for arm in ("std", "kand", G, "bram1"):
            for pole in ("start", "koniec"):
                per = agg(arm, wh, pole)
                out["lancuchy"][gn][f"{arm}|{pole}"] = ci([np.mean(v) for v in per.values()]) + [len(per)]
        for pole in ("start", "koniec"):
            for ref in ("std", "kand"):
                a, b_ = agg(G, wh, pole), agg(ref, wh, pole)
                us = sorted(set(a) & set(b_))
                out["lancuchy"][gn][f"{G}_minus_{ref}|{pole}"] = ci([np.mean(a[u]) - np.mean(b_[u]) for u in us]) + [len(us)]
    r5 = out["lancuchy"]["A_stol"][f"{G}_minus_std|start"]; dk = out["lancuchy"]["A_stol"][f"{G}|start"]
    K["C5"] = dict(poprawa_deficytu=r5, deficyt_G=dk, liczba_lancuchow_A_stol=int(sum(1 for c in ch.get(G, []) if c["A"] in STOLE)), spelnione=bool(r5[0] >= PROG_POPR and r5[1] > 0 and dk[1] >= -MARG))
    # ---- wartość dodana V względem ×¼
    v1 = ci([np.mean([surv(g(*u, f"{G}__{w}"), "300") - surv(g(*u, f"kand__{w}"), "300") for w in STOLE]) for u in U])
    kor2 = kor
    v2 = ci([np.mean([surv(g(*u, f"{G}__{w}"), "300") - surv(g(*u, f"kand__{w}"), "300") for w in kor2]) for u in U]) if kor2 else None
    v3 = {w: S[w]["G_minus_kand_stary_300"] for w in W}
    V1 = bool(v1[0] >= PROG_V and v1[1] > 0); V2 = bool(v2 is not None and v2[1] >= -MARG); V3 = bool(all(x[1] >= -MARG for x in v3.values()))
    K["V"] = dict(V1_stol=v1, V2_korzystne=v2, V3_stary=v3, V1=V1, V2=V2, V3=V3, wartosc_dodana=("TAK" if (V1 and V2 and V3) else ("NIE" if v1[2] < PROG_V else "NIEROZSTRZYGNIĘTE")))
    ocen = [K["C1"]["spelnione"], K["C2"]["spelnione"], K["C3"]["spelnione"], K["C4"]["spelnione"], K["C5"]["spelnione"]]
    out["C_spelnione"] = dict(zip(["C1", "C2", "C3", "C4", "C5"], ocen))
    popr_stoly = ci([np.mean([surv(g(*u, f"{G}__{w}"), "300") - surv(g(*u, f"std__{w}"), "300") for w in STOLE]) for u in U])
    out["stol_poprawa_G_vs_std"] = popr_stoly
    viol = [w for w in W if S[w][G]["delta"]["300"][2] < -MARG]
    out["werdykt"] = None if out["czesciowy"] else ("POTWIERDZONE" if all(x is True for x in ocen) else ("ODRZUCONE" if (popr_stoly[2] < MARG or len(viol) >= 2) else "NIEROZSTRZYGNIĘTE"))
    # ---- analiza pierwszych 50 pchnięć i jakości bramki (EKSPLORACYJNIE)
    ex = dict(po_swiatach={})
    allb = []
    for w in W:
        rows = []
        for u in U:
            for b in g(*u, f"{G}__{w}")["bloki"]:
                rel = {k: (b["sondy_C"][k] - b["sondy_M"][k]) / (b["sondy_M"][k] + 1e-9) for k in ("nowy", "zad", "stary")}
                stat = -(b["e_C"] - b["e_M"]) / (b["e_M"] + 1e-9) if b["e_M"] is not None else np.nan
                rows.append(dict(t=b["t"], akc=b["akceptacja"], rel=rel, stat=stat))
        allb += [(w, r_) for r_ in rows]
        pre = lambda r_: r_["t"] <= 50
        def konf(rs):
            harm = [r_ for r_ in rs if r_["rel"]["zad"] > 0.05]; good = [r_ for r_ in rs if r_["rel"]["zad"] < 0.0]
            return dict(n=len(rs), odsetek_akceptacji=float(np.mean([r_["akc"] for r_ in rs])) if rs else np.nan,
                        szkodliwych=len(harm), odrzucono_szkodliwych=float(np.mean([not r_["akc"] for r_ in harm])) if harm else np.nan,
                        dobrych=len(good), zablokowano_dobrych=float(np.mean([not r_["akc"] for r_ in good])) if good else np.nan,
                        spearman_stat_vs_poprawa_zad=spearman([r_["stat"] for r_ in rs], [-r_["rel"]["zad"] for r_ in rs]),
                        spearman_stat_vs_poprawa_stary=spearman([r_["stat"] for r_ in rs], [-r_["rel"]["stary"] for r_ in rs]))
        ex["po_swiatach"][w] = dict(do_50=konf([r_ for r_ in rows if pre(r_)]), calosc=konf(rows))
    # korelacja błąd sondy zadaniowej ↔ sukces (po jednostkach i światach, ramiona std/kand/G; t ≤ 50 i wszystkie)
    kor_rows = []
    for w in W:
        for arm in ("std", "kand", G):
            for u in U:
                a, z = g(*u, f"{arm}__{w}"), g(*u, f"zam__{w}")
                for t in T9[2:]:
                    kor_rows.append((w, arm, int(t), a["bl"][t]["zad"] / (a["bl"]["0"]["zad"] + 1e-9) - 1, a["bl"][t]["nowy"] / (a["bl"]["0"]["nowy"] + 1e-9) - 1, surv(a, t) - surv(z, t)))
    kr = np.array([(r_[2], r_[3], r_[4], r_[5]) for r_ in kor_rows])
    ex["korelacja_blad_sukces"] = dict(wszystkie_zad=spearman(kr[:, 1], kr[:, 3]), wszystkie_nowy=spearman(kr[:, 2], kr[:, 3]),
                                       do_50_zad=spearman(kr[kr[:, 0] <= 50, 1], kr[kr[:, 0] <= 50, 3]), po_swiatach_zad={w: spearman([r_[3] for r_ in kor_rows if r_[0] == w], [r_[5] for r_ in kor_rows if r_[0] == w]) for w in W})
    out["eksploracyjnie"] = ex
    # ---- eksploracyjnie: G1 (bramka ×1) i kontrola „losowe przerzedzenie” (bram4los)
    ex2 = {}
    for w in W:
        o = {}
        U1 = [u for u in U if g(*u, f"bram1__{w}")]
        if U1:
            o["bram1_delta300"] = ci([surv(g(*u, f"bram1__{w}"), "300") - surv(g(*u, f"zam__{w}"), "300") for u in U1])
            o["bram1_minus_std"] = ci([surv(g(*u, f"bram1__{w}"), "300") - surv(g(*u, f"std__{w}"), "300") for u in U1])
            o["bram1_stary_300"] = ci([g(*u, f"bram1__{w}")["stary"]["300"]["sukces"] - g(*u, "zam_stary")["stary"]["300"]["sukces"] for u in U1])
            o["bram1_akceptacja"] = ci([x["aktualizacje_zaakceptowane"] / max(1, x["aktualizacje_podjete"]) for x in (g(*u, f"bram1__{w}") for u in U1)])
            o["n_bram1"] = len(U1)
        U2 = [u for u in U if g(*u, f"bram4los__{w}")]
        if U2:
            o["los_delta300"] = ci([surv(g(*u, f"bram4los__{w}"), "300") - surv(g(*u, f"zam__{w}"), "300") for u in U2])
            o["los_minus_G"] = ci([surv(g(*u, f"bram4los__{w}"), "300") - surv(g(*u, f"{G}__{w}"), "300") for u in U2])
            o["los_stary_300"] = ci([g(*u, f"bram4los__{w}")["stary"]["300"]["sukces"] - g(*u, "zam_stary")["stary"]["300"]["sukces"] for u in U2])
            o["los_akceptacja"] = ci([x["aktualizacje_zaakceptowane"] / max(1, x["aktualizacje_podjete"]) for x in (g(*u, f"bram4los__{w}") for u in U2)])
            o["n_los"] = len(U2)
        ex2[w] = o
    out["eksploracyjnie_G1_i_los"] = ex2
    # zasoby
    fs = [json.loads(Path(f).read_text()) for f in glob.glob(str(Path(d) / "*.json"))]
    out["zasoby"] = dict(skladowych=len(fs), wall_suma_h=float(sum(f["wall_s"] for f in fs) / 3600), rss_max_mb=float(max(f["rss_mb"] for f in fs)), pchniecia=int(sum(f.get("pchniecia", 0) for f in fs)),
                         kroki_uczenia_zaakceptowane=int(sum(f.get("kroki_uczenia", 0) for f in fs)), kroki_zaproponowane_bramki=int(sum(f.get("kroki_zaproponowane", 0) for f in fs)))
    Path(wyj).write_text(json.dumps(out, indent=1, default=float))
    f3 = lambda x: f"{x[0]:+.3f} [{x[1]:+.3f};{x[2]:+.3f}]"
    print("kompletnych jednostek", len(U), "/ rozpoczętych", len(Uall), "| werdykt:", out["werdykt"], "| C:", out["C_spelnione"], "| V:", K["V"]["wartosc_dodana"], "| stół G−std", f3(popr_stoly))
    for w in W:
        o = S[w]; a = o[G]["aktualizacje"]
        print(w.ljust(15), o["klasa"].ljust(10), "std", f3(o["std"]["delta"]["300"]), "×¼", f3(o["kand"]["delta"]["300"]), "G", f3(o[G]["delta"]["300"]), "| G−×¼", f3(o["G_minus_kand_300"]), "| akc", round(a["odsetek_akceptacji"][0], 2), "niejedn", round(a["odsetek_niejednoznacznych"][0], 2), "| stary G", f3(o[G]["stary_300"]))
    return out


if __name__ == "__main__":
    main(*(sys.argv[1:3]))
