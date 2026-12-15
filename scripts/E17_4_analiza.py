"""E17-4: analiza wg PREREG Iteracja 115. python scripts/E17_4_analiza.py [--pilot] → logs/E17/analiza_e174.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

KAT, KS = Path("logs/E17/e174"), (0, 1, 2, 3, 5, 10, 20)
I5, ARMS = KS.index(5), ("MIX", "ORACLE", "EST", "ENC", "POM", "BAYES", "ODKRYTY")
NB = 10000


def idx(n):
    return np.random.default_rng(0).integers(n, size=(NB, n))


def ci(x, a=5.0):
    x = np.asarray(x, float)
    b = x[idx(len(x))].mean(1)
    return [float(x.mean()), float(np.percentile(b, a / 2)), float(np.percentile(b, 100 - a / 2))]


def wzgl(d, a=5.0):
    return [float(np.exp(v) - 1) for v in ci(d, a)]


def iloraz(l, m, a=5.0):
    """Średnia l / średnia m, wspólny bootstrap po jednostkach."""
    l, m, i = np.asarray(l), np.asarray(m), idx(len(l))
    b = l[i].mean(1) / m[i].mean(1)
    return [float(l.mean() / m.mean()), float(np.percentile(b, a / 2)), float(np.percentile(b, 100 - a / 2))]


def wczytaj(zestaw, body, kat=KAT):
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(kat / f"{zestaw}_{body}_s*.json")))]
    R = [r for r in R if r["czasy"].get("calosc")]
    O = [kat / "odkryty" / f"{zestaw}_{body}_s{r['seed']}.json" for r in R]
    if R and all(f.exists() for f in O):  # ramię dodane dopiskiem 2, liczone osobno na tych samych danych
        for r, f in zip(R, O):
            q = json.loads(f.read_text())
            r["blad"]["ODKRYTY"], r["odkryty"] = q["blad"], q
            for k in r.get("zmiana", {}):
                r["zmiana"][k]["ODKRYTY"] = q["zmiana"][k]
            for k, v in q.get("sukces", {}).items():
                r["sukces"]["ODKRYTY|" + k] = v
    return R


def werdykt(wst, R5, pom, szk):
    """wst: ORACLE/MIX − 1; R5; pom: ramię/POM − 1; szk: {świat: ramię/MIX − 1}; wszystkie [średnia, dół, góra] (97,5%)."""
    if not wst[2] < -0.10:
        return "NIEROZSTRZYGNIĘTE (warunek wstępny niespełniony)"
    if R5[1] > 0.5 and pom[2] < 0 and all(s[2] <= 0.05 for s in szk.values()):
        return "POTWIERDZONE"
    return "ODRZUCONE" if R5[2] < 0.5 else "NIEROZSTRZYGNIĘTE"


def zestaw(R, widz, inne=()):
    L = {a: {d: np.log([r["blad"][a][d] for r in R]) for d in (*widz, *inne)} for a in ARMS if a in R[0]["blad"]}  # [jednostka, k]
    sr = lambda a, dd: np.mean([L[a][d] for d in dd], 0)
    o = dict(n=len(R), blad={a: {d: [float(np.exp(v)) for v in L[a][d].mean(0)] for d in L[a]} for a in L}, odzyskane={}, wobec_MIX={}, wobec_POM={})
    prz = sr("MIX", widz) - sr("ORACLE", widz)
    o["ORACLE_wobec_MIX"] = {"razem": wzgl(-prz[:, 0]), **{d: wzgl((L["ORACLE"][d] - L["MIX"][d])[:, 0]) for d in L["MIX"]}}
    for a in L:
        if a in ("MIX", "ORACLE"):
            continue
        o["odzyskane"][a] = [iloraz((sr("MIX", widz) - sr(a, widz))[:, i], prz[:, i]) for i in range(len(KS))]
        o["wobec_MIX"][a] = {d: [wzgl((L[a][d] - L["MIX"][d])[:, i]) for i in range(len(KS))] for d in L[a]}
        if "POM" in L and a != "POM":
            o["wobec_POM"][a] = [wzgl((sr(a, widz) - sr("POM", widz))[:, i]) for i in range(len(KS))]
    o["najmniejsze_k_R_ponad_0.5"] = {a: next((k for k, v in zip(KS, o["odzyskane"][a]) if v[1] > 0.5), None) for a in o["odzyskane"]}
    if inne:
        interp = [d for d in inne if int(d) < 14]
        o["niewidziane"] = {nm: dict(ORACLE_wobec_MIX=wzgl(-(sr("MIX", dd) - sr("ORACLE", dd))[:, 0]), odzyskane={a: [iloraz((sr("MIX", dd) - sr(a, dd))[:, i], (sr("MIX", dd) - sr("ORACLE", dd))[:, i]) for i in range(len(KS))] for a in o["odzyskane"]},
                                     wobec_MIX={a: [wzgl((sr(a, dd) - sr("MIX", dd))[:, i]) for i in range(len(KS))] for a in o["odzyskane"]}) for nm, dd in (("interpolacja", interp), ("16", ["16"]))}
        o["odczyt"] = {a: dict(srednia={d: ci([r["odczyt"][a]["srednia"][d] for r in R]) for d in R[0]["odczyt"][a]["srednia"]}, mae_interp=ci([r["odczyt"][a]["mae_nowe_interp"] for r in R]), korelacja=ci([r["odczyt"][a]["korelacja_nowe"] for r in R])) for a in R[0]["odczyt"]}
    if "odkryty" in R[0]:
        q = [r["odkryty"] for r in R]
        zn = [np.sign(r["srednie_c"][widz[-1]] - r["srednie_c"][widz[0]]) for r in q]  # znak ukrytej liczby jest dowolny; tu ustawiony tylko do opisu
        o["ODKRYTY_c"] = dict(korelacja=ci([r["korelacja_c_z_pochyleniem"] for r in q]), korelacja_min=min(r["korelacja_c_z_pochyleniem"] for r in q), po_20={d: ci([t * r["c_po_20"][d] for t, r in zip(zn, q)]) for d in q[0]["c_po_20"]},
                              monotoniczne_widziane=sum(bool(np.all(np.diff([t * r["c_po_20"][d] for d in widz]) > 0)) for t, r in zip(zn, q)),
                              spearman_wszystkie=ci([np.corrcoef(np.argsort(np.argsort([t * r["c_po_20"][d] for d in sorted(r["c_po_20"], key=int)])), np.arange(len(r["c_po_20"])))[0, 1] for t, r in zip(zn, q)]), trening_s=float(np.mean([r["trening_s"] for r in q])))
    if "blad_ENC_bez_skutkow" in R[0]:
        bez = np.mean([np.log([r["blad_ENC_bez_skutkow"][d] for r in R]) for d in widz], 0)
        o["ENC_bez_skutkow_wobec_MIX"] = [wzgl((bez - sr("MIX", widz))[:, i]) for i in range(len(KS))]
    o["blad_test_do_treningu_MIX"] = [float(np.exp(np.mean([np.log(r["blad"]["MIX"][d][0] / r["blad_trening"][d]) for r in R]))) for d in widz]
    return o, L


def sukcesy(R, widz):
    s = lambda a, k, m, d: np.array([r["sukces"][f"{a}|{k}|{d}"][m] for r in R])
    sr = lambda a, k, m: np.mean([s(a, k, m, d) for d in widz], 0)
    kl = sorted({tuple(x.split("|")[:2]) for x in R[0]["sukces"]}, key=lambda t: (t[0], t[1] == "w_locie", int(t[1]) if t[1].isdigit() else 99))
    o = {}
    for a, k in kl:
        o[f"{a}|{k}"] = dict(sukces=ci(sr(a, k, "sukces")), sukces3=ci(sr(a, k, "sukces3")), pchniec=ci(sr(a, k, "pchniec")), po_swiatach={d: ci(s(a, k, "sukces", d)) for d in widz},
                             minus_MIX=ci(sr(a, k, "sukces") - sr("MIX", 0, "sukces")), minus_MIX_sukces3=ci(sr(a, k, "sukces3") - sr("MIX", 0, "sukces3")), minus_MIX_pchniec=ci(sr(a, k, "pchniec") - sr("MIX", 0, "pchniec")), minus_ORACLE=ci(sr(a, k, "sukces") - sr("ORACLE", 0, "sukces")))
    return o


def main(pilot=False):
    kat = KAT / "pilot" if pilot else KAT
    o = {}
    for body in ("PR", "KW"):
        R = wczytaj("A", body, kat)
        if not R:
            continue
        inne = [d for d in R[0]["blad"]["MIX"] if d not in ("0", "14")]
        a, L = zestaw(R, ("0", "14"), inne)
        sr = lambda x: (L[x]["0"] + L[x]["14"]) / 2
        a["kryteria"] = {}
        for arm in [x for x in ("EST", "ENC", "ODKRYTY") if x in L]:
            p = 5 / 3 if arm == "ODKRYTY" else 2.5  # trzeci test (dopisek 2): 98,3%
            wst, R5 = wzgl((sr("ORACLE") - sr("MIX"))[:, 0], p), iloraz((sr("MIX") - sr(arm))[:, I5], (sr("MIX") - sr("ORACLE"))[:, I5], p)
            pom, szk = wzgl((sr(arm) - sr("POM"))[:, I5], p), {d: wzgl((L[arm][d] - L["MIX"][d])[:, I5], p) for d in ("0", "14")}
            a["kryteria"][arm] = dict(wstepny=wst, R5=R5, wobec_POM=pom, wobec_MIX=szk, werdykt=werdykt(wst, R5, pom, szk) if body == "PR" else "bez werdyktu (kontrola)")
        a["sukces"] = sukcesy(R, ("0", "14"))
        zm = {}
        for arm in R[0]["zmiana"]["0->14"]:
            l = np.mean([np.log([r["zmiana"][x][arm] for r in R]) - np.log([r["blad"]["MIX"][x.split(">")[1]] for r in R]) for x in ("0->14", "14->0")], 0)
            prz = sr("MIX") - sr("ORACLE")
            zm[arm] = dict(wobec_MIX=[wzgl(l[:, i]) for i in range(len(KS))], odzyskane=[iloraz(-l[:, i], prz[:, i]) for i in range(len(KS))])
        a["zmiana"] = zm
        a["koszt"] = dict(interakcje_treningu=R[0]["koszt"]["interakcje_treningu"], proby_srednio=float(np.mean([r["koszt"]["proby_treningu"] for r in R])), maks_przesuniecie_m=max(r["koszt"]["maks_przesuniecie_m"] for r in R), parametry=R[0]["parametry_na_siec"],
                          trening_s={k[8:]: float(np.mean([r["czasy"][k] for r in R])) for k in R[0]["czasy"] if k.startswith("trening_")}, jednostka_min=float(np.mean([r["czasy"]["calosc"] for r in R])) / 60, rss_max_mb=max(r["rss_mb"] for r in R))
        o[f"A_{body}"] = a
        R = wczytaj("A1000", body, kat)
        if R:
            a, L1 = zestaw(R, ("0", "14"))
            a["sukces"] = sukcesy(R, ("0", "14"))
            if len(R) == o[f"A_{body}"]["n"]:
                a["wobec_4000"] = {x: wzgl(((L1[x]["0"] + L1[x]["14"]) / 2 - sr(x))[:, I5]) for x in ("MIX", "ORACLE", "EST", "ENC", "ODKRYTY") if x in L1 and x in L}
            o[f"A1000_{body}"] = a
    R = wczytaj("B", "PR", kat)
    if R:
        o["B_PR"] = zestaw(R, ("0", "4", "10", "14"), ("2", "7", "12", "16"))[0]
    Path("logs/E17/analiza_e174" + ("_pilot" if pilot else "") + ".json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    f = lambda v: f"{v[0]:+.2f} [{v[1]:+.2f}; {v[2]:+.2f}]"
    for nm, a in o.items():
        print(f"\n=== {nm} n={a['n']} ORACLE wobec MIX {f(a['ORACLE_wobec_MIX']['razem'])} test/trening MIX {np.round(a['blad_test_do_treningu_MIX'], 2)}")
        for x, v in a["odzyskane"].items():
            print(f"  R {x:5s}", " ".join(f"k{k}:{f(y)}" for k, y in zip(KS, v)), "| najmn. k", a["najmniejsze_k_R_ponad_0.5"][x])
        for x in a["wobec_MIX"]:
            print(f"  błąd wobec MIX {x:5s}", {d: f(v[I5]) for d, v in a["wobec_MIX"][x].items()})
        if "ODKRYTY_c" in a:
            print("  ODKRYTY c", {k: (np.round(v, 2).tolist() if not isinstance(v, dict) else {d: round(y[0], 2) for d, y in v.items()}) for k, v in a["ODKRYTY_c"].items()})
        if "ENC_bez_skutkow_wobec_MIX" in a:
            print("  ENC bez skutków wobec MIX", f(a["ENC_bez_skutkow_wobec_MIX"][I5]), f(a["ENC_bez_skutkow_wobec_MIX"][-1]))
        for x, v in a.get("kryteria", {}).items():
            print("  KRYTERIA", x, v["werdykt"], "R5", f(v["R5"]), "POM", f(v["wobec_POM"]), "MIX", {d: f(y) for d, y in v["wobec_MIX"].items()})
        for x, v in a.get("sukces", {}).items():
            print(f"  sukces {x:12s} {v['sukces'][0]:.3f} (≤3: {v['sukces3'][0]:.3f}, pchnięć {v['pchniec'][0]:.2f}) −MIX {v['minus_MIX'][0]:+.3f} [{v['minus_MIX'][1]:+.3f}; {v['minus_MIX'][2]:+.3f}] −ORACLE {v['minus_ORACLE'][0]:+.3f}")
        for x, v in a.get("zmiana", {}).items():
            print(f"  zmiana {x:6s} błąd wobec MIX", " ".join(f"{k}:{y[0]:+.2f}" for k, y in zip(KS, v["wobec_MIX"])))
        if "niewidziane" in a:
            for g, v in a["niewidziane"].items():
                print("  niewidziane", g, "ORACLE/MIX", f(v["ORACLE_wobec_MIX"]), {x: f(y[I5]) for x, y in v["odzyskane"].items()})
            print("  odczyt", {x: ({d: round(y[0], 1) for d, y in v["srednia"].items()}, "MAE", round(v["mae_interp"][0], 2), "r", round(v["korelacja"][0], 2)) for x, v in a["odczyt"].items()})
        if "koszt" in a:
            print("  koszt", a["koszt"])


def test():
    b = [-0.3, -0.35, -0.25]
    assert werdykt(b, [0.8, 0.6, 0.9], [-0.2, -0.3, -0.1], {"0": [0, -0.1, 0.04]}) == "POTWIERDZONE"
    assert werdykt(b, [0.8, 0.6, 0.9], [-0.2, -0.3, -0.1], {"0": [0, -0.1, 0.06]}) == "NIEROZSTRZYGNIĘTE" == werdykt(b, [0.6, 0.4, 0.9], [-0.2, -0.3, -0.1], {"0": [0, 0, 0]})
    assert werdykt(b, [0.2, 0.1, 0.4], [-0.2, -0.3, -0.1], {"0": [0, 0, 0]}) == "ODRZUCONE" and werdykt([0, -0.2, -0.05], [0.9, 0.8, 1], b, {}).startswith("NIEROZSTRZYGNIĘTE (")
    r = iloraz([1.0, 2.0, 3.0], [2.0, 4.0, 6.0])
    assert all(abs(v - 0.5) < 1e-9 for v in r)


if __name__ == "__main__":
    test()
    main("--pilot" in sys.argv)
