"""E17-3: analiza wg PREREG Iteracja 114. python scripts/E17_3_analiza.py [--surowe] [--czesc_b] [--pilot]  → logs/E17/analiza_e173[_surowe].json; kod wyjścia 10 = potrzebna kontrola ORACLE (etap b)."""
import glob
import json
import sys
from pathlib import Path

import numpy as np

KAT = Path("logs/E17/e173")
SW = ("stary", "stol")
M_S, M_B = 0.05, 0.25  # dopuszczalna strata: sukces, względny błąd predykcji


def boot(x, n=10000):
    x = np.asarray(x, float)
    i = np.random.default_rng(0).integers(len(x), size=(n, len(x)))
    return [float(x.mean()), *map(float, np.percentile(x[i].mean(1), [2.5, 97.5]))]


def stan(ds, re):
    if ds[1] >= -M_S and re[2] <= M_B:
        return "OK"
    if (ds[0] <= -M_S and ds[2] < 0) or (re[0] >= M_B and re[1] > 0):
        return "TRACI"
    return "NIEROZSTRZYGNIĘTE"


def decyzja(st, oracle_lepszy=None):
    """st[ramię][świat] → A / B / C (reguła z prerejestracji)."""
    ok = lambda r: r in st and all(st[r][w] == "OK" for w in SW)
    if ok("MIX") and any(st["SEQ"][w] == "TRACI" for w in SW):
        return "A"
    if not ok("MIX") and ok("ORACLE") and oracle_lepszy:
        return "B"
    return "C"


def main(pilot=False, surowe=False, czesc_b=False):
    kat = KAT / "surowe" if surowe else KAT
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str((kat / "pilot" if pilot else kat) / "*.json")))]
    R = [r for r in R if r["czasy"].get("etap_a")]
    if czesc_b:  # bieg zatrzymany w trakcie etapu b: tylko jednostki z ORACLE, opisowo, bez decyzji
        R = [r for r in R if r["czasy"].get("etap_b")]
    jest_b = all(r["czasy"].get("etap_b") for r in R)
    s = lambda a, w: np.array([r["ramiona"][a][w]["sukces"] for r in R])
    gl, dr = ("blad", "blad_bez_zjazdow") if surowe else ("blad_bez_zjazdow", "blad")  # dopisek 1: w wersji głównej o decyzji rozstrzyga błąd bez zjazdów klocka
    lb, lbd = (lambda a, w, m=m: np.log([r["ramiona"][a][w][m] for r in R]) for m in (gl, dr))
    wz = lambda d: [float(np.exp(v) - 1) for v in boot(d)]  # względna zmiana błędu, średnia geometryczna

    def wobec(a, b, w):
        ds, re = boot(s(a, w) - s(b, w)), wz(lb(a, w) - lb(b, w))
        return dict(sukces=ds, blad=re, blad_drugi=wz(lbd(a, w) - lbd(b, w)))
    ramiona = ["stary", "stol", "SEQ", "MIX", "stol300", "SEQ300", "MIX300"] + (["ORACLE", "KTRL9"] if jest_b else [])
    o = dict(n=len(R), wersja="pierwotna" if surowe else "główna", miara_bledu=gl, zjazdy_trening={w: [r["zjazdy_w_treningu"][w] for r in R] for w in SW}, zjazdy_test={w: float(np.mean([r["ramiona"]["stary"][w]["n_zjazdow"] for r in R])) for w in SW}, przejscia={k: [min(v), float(np.mean(v)), max(v)] for k in ("stary", "stol", "stol300") for v in [[r["przejscia"][k] for r in R]]}, n_test=R[0]["n_test"],
             kroki={a: R[0]["ramiona"][a]["kroki"] for a in R[0]["ramiona"]}, parametry={a: R[0]["ramiona"][a]["parametry_na_siec"] for a in R[0]["ramiona"]}, poziomy={}, wobec_specjalisty={}, stany={})
    for a in ramiona:
        o["poziomy"][a] = {w: dict(sukces=boot(s(a, w)), blad=[float(np.exp(v)) for v in boot(lb(a, w))], mm=boot([r["ramiona"][a][w]["mm"] for r in R]), deg=boot([r["ramiona"][a][w]["deg"] for r in R])) for w in SW}
        o["wobec_specjalisty"][a] = {w: wobec(a, w, w) for w in SW}
        o["stany"][a] = {w: stan(*(o["wobec_specjalisty"][a][w][m] for m in ("sukces", "blad"))) for w in SW}
    o["MIX_minus_SEQ"] = {w: wobec("MIX", "SEQ", w) for w in SW}
    o["MIX300_minus_SEQ300"] = {w: wobec("MIX300", "SEQ300", w) for w in SW}
    kl = np.array([r["body"] for r in R])
    o["po_klockach"] = {b: {a: {w: dict(sukces=boot((s(a, w) - s(w, w))[kl == b]), blad=wz((lb(a, w) - lb(w, w))[kl == b])) for w in SW} for a in ramiona} for b in ("KW", "PR")}  # post hoc, opisowo
    o["stol_wobec_S_stary"] = {a: wobec(a, "stary", "stol") for a in ("SEQ300", "MIX300", "stol300", "stol", "MIX")}  # czy nauka na stole pomaga wobec modelu, który stołu nie widział
    o["specjalista_48000_blad_wobec_24000"] = {w: wz(lb(w + "48", w) - lb(w, w)) for w in SW}
    o["MIX_blad_wobec_specjalisty_48000"] = {w: wz(lb("MIX", w) - lb(w + "48", w)) for w in SW}
    lep = None
    if jest_b:
        o["ORACLE_minus_MIX"] = {w: wobec("ORACLE", "MIX", w) for w in SW}
        o["ORACLE_minus_KTRL9"] = {w: wobec("ORACLE", "KTRL9", w) for w in SW}
        o["KTRL9_minus_MIX"] = {w: wobec("KTRL9", "MIX", w) for w in SW}
        niesp = [(w, m) for w in SW for m in ("sukces", "blad") if (o["wobec_specjalisty"]["MIX"][w][m][1] < -M_S if m == "sukces" else o["wobec_specjalisty"]["MIX"][w][m][2] > M_B)]
        lepszy = lambda d, m: d[m][1] > 0 if m == "sukces" else d[m][2] < 0
        o["warunki_niespelnione_MIX"] = niesp
        o["oracle_lepszy_w"] = [(w, m) for w, m in niesp if lepszy(o["ORACLE_minus_MIX"][w], m) and lepszy(o["ORACLE_minus_KTRL9"][w], m)]
        lep = bool(o["oracle_lepszy_w"])
    o["potrzebny_etap_b"] = not all(o["stany"]["MIX"][w] == "OK" for w in SW)
    o["decyzja"] = "czeka na etap b" if o["potrzebny_etap_b"] and not jest_b else decyzja(o["stany"], lep)
    if czesc_b:
        o["decyzja"] = "brak — kontrola ORACLE częściowa"
        o["jednostki"] = [f"{r['body']}_s{r['seed']}" for r in R]
    o["krzywe"] = {a: {t: {w: [float(np.exp(v)) for v in boot(np.log([r["krzywe"][a][t][w] for r in R]), 2000)] for w in SW} for t in R[0]["krzywe"][a]} for a in R[0]["krzywe"] if a in ramiona}
    o["zasoby"] = dict(godziny_procesow=sum(r["czasy"].get("etap_a", 0) + r["czasy"].get("etap_b", 0) for r in R) / 3600, min_na_jednostke_a=float(np.mean([r["czasy"]["etap_a"] for r in R])) / 60, rss_max_mb=max(r["rss_mb"] for r in R), pchniecia_treningowe=2 * 2000 * len(R))
    Path("logs/E17/analiza_e173" + ("_surowe" if surowe else "") + ("_czesc_b" if czesc_b else "") + ("_pilot" if pilot else "") + ".json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    f3 = lambda v: f"{v[0]:+.3f} [{v[1]:+.3f}; {v[2]:+.3f}]"
    print("n =", o["n"], "przejścia", o["przejscia"], "zjazdy test", o["zjazdy_test"], "trening śr.", {w: float(np.mean(v)) for w, v in o["zjazdy_trening"].items()})
    for a in ramiona:
        for w in SW:
            p, d = o["poziomy"][a][w], o["wobec_specjalisty"][a][w]
            print(f"{a:8s} {w:6s} sukces {p['sukces'][0]:.3f} błąd {p['blad'][0]:.3f} ({p['mm'][0]:.1f} mm, {p['deg'][0]:.1f}°) | Δsukces {f3(d['sukces'])} Δbłąd {f3(d['blad'])} ({dr}: {f3(d['blad_drugi'])}) {o['stany'][a][w]}")
    for k in ("MIX_minus_SEQ", "MIX300_minus_SEQ300", "ORACLE_minus_MIX", "ORACLE_minus_KTRL9", "KTRL9_minus_MIX"):
        if k in o:
            print(k, {w: {m: f3(v) for m, v in o[k][w].items()} for w in SW})
    print("48k:", o["specjalista_48000_blad_wobec_24000"], o["MIX_blad_wobec_specjalisty_48000"])
    print("DECYZJA:", o["decyzja"], "| etap b:", o["potrzebny_etap_b"], "| ORACLE lepszy w:", o.get("oracle_lepszy_w"), "|", o["zasoby"])
    return 10 if o["potrzebny_etap_b"] and not jest_b else 0


def test():
    ok, tr, nr = "OK", "TRACI", "NIEROZSTRZYGNIĘTE"
    d = lambda a, b: dict(stary=a, stol=b)
    assert stan([-.01, -.03, .01], [.1, .05, .2]) == ok and stan([-.08, -.12, -.04], [0, -.1, .1]) == tr and stan([-.02, -.06, .02], [0, -.1, .1]) == nr
    assert stan([0, -.02, .02], [.4, .3, .5]) == tr and stan([0, -.02, .02], [.2, .1, .3]) == nr
    assert decyzja(dict(MIX=d(ok, ok), SEQ=d(tr, ok))) == "A" and decyzja(dict(MIX=d(ok, ok), SEQ=d(nr, ok))) == "C"
    assert decyzja(dict(MIX=d(tr, ok), SEQ=d(tr, ok), ORACLE=d(ok, ok)), True) == "B" and decyzja(dict(MIX=d(tr, ok), SEQ=d(tr, ok), ORACLE=d(ok, ok)), False) == "C"
    assert decyzja(dict(MIX=d(nr, ok), SEQ=d(tr, ok), ORACLE=d(nr, ok)), True) == "C"


if __name__ == "__main__":
    test()
    sys.exit(main("--pilot" in sys.argv, "--surowe" in sys.argv, "--czesc_b" in sys.argv))
