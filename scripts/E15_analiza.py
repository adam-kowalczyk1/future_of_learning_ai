"""E15 — analiza (napisana PRZED biegiem głównym). Wejście: logs/E15/<tag>/*.json (jednostki klocek × ziarno). Wyjście: logs/E15/<tag>_analiza.json + tabela.
Miary na składową (arm|reguła|N/L j): start (A), pole przyrostu (B, D), pole sukcesu (C), czas do progu (E), wynik końcowy (F), zapominanie (H).
Porównania parami po jednostkach (klocek, ziarno); test znaków przestawień (Monte Carlo 20000) jednostronny, przedział 95% = bootstrap po jednostkach (4000); Holm dla 3 porównań
szybkości (K3−K0, K1−K0, K3−K1). Werdykt wg plans/E15.json: POTWIERDZONE — K3 albo K1 szybsze niż K0 (Holm p < 0,05) ORAZ ta sama przewaga w zadaniu 3 serii (L2) (p < 0,05);
ODRZUCONE — przedziały K3−K0 i K1−K0 w ±0,02; inaczej NIEROZSTRZYGNIĘTE. Przy < 12 jednostkach na klocek wynik ma status PILOT/CZĘŚCIOWY (bez werdyktu).
  python scripts/E15_analiza.py main"""
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path("logs/E15")
T = np.array([0, 50, 100, 200, 300])
RDZEN = ("K0", "K1", "K3", "POM", "Z0")
PROG_ROWN = 0.02


def krzywa(r):
    return np.array([r["krzywa"][str(t)]["sukces"] for t in T])


def miary(r, zplus=None):
    s = krzywa(r)
    przyrost = np.trapezoid(s - s[0], T) / 300
    m = dict(start=float(s[0]), pole=float(np.trapezoid(s, T) / 300), przyrost=float(przyrost), koniec=float(s[-1]),
             zapominanie=float(r["stary"]["300"]["sukces"] - r["stary"]["0"]["sukces"]) if r.get("stary") else None,
             s_wall=r.get("s_wall"), kroki=r.get("kroki_uczenia"))
    if zplus is not None:
        sz = zplus["krzywa"]["2300"]["sukces"]
        m["sufit_zplus"] = float(sz)
        if sz > s[0]:
            prog = s[0] + 0.5 * (sz - s[0])
            hit = [t for t, v in zip(T, s) if v >= prog]
            m["czas_do_progu"] = float(hit[0]) if hit else 400.0
        else:
            m["czas_do_progu"] = None  # start nie niżej niż Z+: efekt sufitu
            m["efekt_sufitu"] = True
    return m


def wczytaj(tag):
    """tag może łączyć katalogi znakiem „+”, np. main+rep (wynik łączny)."""
    jed = {}
    for t in tag.split("+"):
        for p in sorted((OUT / t).glob("*_s*.json")):
            d = json.loads(p.read_text())
            jed[(d["body"], d["seed"])] = d
    return jed


def tabela(jed):
    """{(body, seed): {komponent: miary}} z uśrednieniem zadań niezależnych (N0–N2) i osobno zadań w łańcuchu (L1, L2)."""
    out = {}
    for u, d in jed.items():
        sk, o = d["skladowe"], {}
        for k, r in sk.items():
            if "krzywa" not in r or k.startswith("Zplus"):
                continue
            arm, reg, z = k.split("|")
            zp = sk.get(f"Zplus|cel|N{z[1:]}") if z.startswith("N") else None
            o[k] = miary(r, zp)
        out[u] = o
    return out


def srednia_zadan(o, arm, reg, pole, rodzaj="N"):
    v = [o[f"{arm}|{reg}|{rodzaj}{j}"][pole] for j in range(3) if f"{arm}|{reg}|{rodzaj}{j}" in o and o[f"{arm}|{reg}|{rodzaj}{j}"].get(pole) is not None]
    return float(np.mean(v)) if v else np.nan


def test(d, rng, n_mc=20000, n_bs=4000):
    """Różnice parami d (po jednostkach): średnia, p jednostronne (test znaków przestawień), przedział 95% bootstrap."""
    d = np.array([x for x in d if np.isfinite(x)])
    if len(d) < 2:
        return dict(n=len(d), srednia=float(d.mean()) if len(d) else None)
    obs = d.mean()
    sg = rng.choice([-1, 1], size=(n_mc, len(d)))
    p = float((((sg * d).mean(1) >= obs - 1e-12).sum() + 1) / (n_mc + 1))
    bs = np.array([d[rng.integers(len(d), size=len(d))].mean() for _ in range(n_bs)])
    return dict(n=len(d), srednia=float(obs), p_jednostronne=p, przedzial95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])


def holm(ps):
    idx = np.argsort(ps)
    out, m, mx = [None] * len(ps), len(ps), 0.0
    for r, i in enumerate(idx):
        mx = max(mx, min(1.0, (m - r) * ps[i]))
        out[i] = mx
    return out


def main(tag):
    jed, rng = wczytaj(tag), np.random.default_rng(0)
    tab = tabela(jed)
    ciala = sorted({b for b, _ in jed})
    n_jed = {b: sum(1 for (bb, _), d in jed.items() if bb == b and d.get("koniec")) for b in ciala}
    kompletne = all(n >= 12 for n in n_jed.values()) and len(n_jed) == 2

    def rozn(a, b, pole, reg="cel", rodzaj="N", j=None):
        out = []
        for u, o in tab.items():
            if j is None:
                x, y = srednia_zadan(o, a, reg, pole, rodzaj), srednia_zadan(o, b, reg, pole, rodzaj)
            else:
                ka, kb = f"{a}|{reg}|{rodzaj}{j}", f"{b}|{reg}|{rodzaj}{j}"
                x, y = o.get(ka, {}).get(pole, np.nan), o.get(kb, {}).get(pole, np.nan)
            out.append(np.nan if (x is None or y is None) else x - y)
        return out
    wyn = dict(tag=tag, jednostek=n_jed, kompletne=kompletne)
    # średnie po ramionach
    wyn["ramiona"] = {a: {p: float(np.nanmean([srednia_zadan(o, a, "cel", p) for o in tab.values()])) for p in ("start", "pole", "przyrost", "koniec", "zapominanie")} for a in RDZEN}
    wyn["ramiona_lancuch"] = {a: {f"L{j}": float(np.nanmean([o.get(f"{a}|cel|L{j}", {}).get("przyrost", np.nan) for o in tab.values()])) for j in (1, 2)} for a in RDZEN}
    zp = [d["skladowe"].get(f"Zplus|cel|N{j}", {}).get("krzywa", {}).get("2300", {}).get("sukces") for d in jed.values() for j in range(3)]
    wyn["Zplus_koniec_2300"] = float(np.nanmean([x for x in zp if x is not None])) if any(x is not None for x in zp) else None
    porownania = [("K3", "K0"), ("K1", "K0"), ("K3", "K1")]
    res = {}
    for a, b in porownania:
        res[f"{a}-{b}"] = dict(przyrost=test(rozn(a, b, "przyrost"), rng), start=test(rozn(a, b, "start"), rng), pole=test(rozn(a, b, "pole"), rng),
                               czas_do_progu=test(rozn(a, b, "czas_do_progu"), rng), koniec=test(rozn(a, b, "koniec"), rng), zapominanie=test(rozn(a, b, "zapominanie"), rng),
                               lancuch_L2=test(rozn(a, b, "przyrost", rodzaj="L", j=2), rng), lancuch_L1=test(rozn(a, b, "przyrost", rodzaj="L", j=1), rng))
    pp = [res[k]["przyrost"].get("p_jednostronne", 1.0) for k in res]
    for k, h in zip(res, holm(pp)):
        res[k]["przyrost"]["p_holm"] = h
    wyn["porownania"] = res
    wyn["wzgledem_Z0"] = {a: test(rozn(a, "Z0", "przyrost"), rng) for a in ("K0", "K1", "K3", "POM")}
    wyn["POM_wzgledem_Z0_start"] = test(rozn("POM", "Z0", "start"), rng)
    # przeszczep
    T_ = lambda a, b, p="przyrost": test(rozn(a, b, p, reg="lp"), rng)
    wyn["przeszczep"] = {"T0": {p: float(np.nanmean([srednia_zadan(o, "T0", "los", p) for o in tab.values()])) for p in ("start", "przyrost", "koniec")},
                         **{a: {p: float(np.nanmean([srednia_zadan(o, a, "lp", p) for o in tab.values()])) for p in ("start", "przyrost", "koniec")} for a in ("T1", "T2", "T3", "T4")},
                         "wagi_T3-T1": T_("T3", "T1"), "statystyki_T2-T1": T_("T2", "T1"), "wagi_i_statystyki_T4-T3": T_("T4", "T3")}
    wyn["przeszczep"]["wzmacnianie_(T4-T3)-(T2-T1)"] = test([x - y for x, y in zip(rozn("T4", "T3", "przyrost", reg="lp"), rozn("T2", "T1", "przyrost", reg="lp"))], rng)
    # uczenie się uczenia w łańcuchu: nachylenie przyrostu od numeru zadania
    def nach(a):
        v = []
        for o in tab.values():
            y = [o.get(f"{a}|cel|N0", {}).get("przyrost", np.nan), o.get(f"{a}|cel|L1", {}).get("przyrost", np.nan), o.get(f"{a}|cel|L2", {}).get("przyrost", np.nan)]
            v.append(np.polyfit([0, 1, 2], y, 1)[0] if np.isfinite(y).all() else np.nan)
        return v
    wyn["nachylenie_lancucha"] = {a: test(nach(a), rng) for a in RDZEN}
    # werdykt
    if not kompletne:
        wyn["werdykt"] = "PILOT/CZĘŚCIOWY — brak werdyktu (mniej niż 12 jednostek na klocek)"
    else:
        ok = lambda k: res[k]["przyrost"].get("p_holm", 1) < 0.05 and res[k]["lancuch_L2"].get("p_jednostronne", 1) < 0.05
        rown = all(res[k]["przyrost"].get("przedzial95", [9, 9])[0] > -PROG_ROWN and res[k]["przyrost"].get("przedzial95", [9, 9])[1] < PROG_ROWN for k in ("K3-K0", "K1-K0"))
        wyn["werdykt"] = "POTWIERDZONE" if (ok("K3-K0") or ok("K1-K0")) else ("ODRZUCONE" if rown else "NIEROZSTRZYGNIĘTE")
    # krzywe średnie
    wyn["krzywe_srednie"] = {a: {int(t): float(np.nanmean([jed[u]["skladowe"][k]["krzywa"][str(t)]["sukces"] for u, d in jed.items() for k in d["skladowe"] if k.startswith(f"{a}|cel|N")])) for t in T} for a in RDZEN}
    (OUT / f"{tag}_analiza.json").write_text(json.dumps(wyn, indent=1, ensure_ascii=False, default=float))
    print("jednostek:", n_jed, "| werdykt:", wyn["werdykt"])
    print("ramię   start  pole  przyrost  koniec  zapom | łańcuch L1 L2 (przyrost)")
    for a in RDZEN:
        r, l = wyn["ramiona"][a], wyn["ramiona_lancuch"][a]
        print(f"{a:6s} {r['start']:6.3f} {r['pole']:6.3f} {r['przyrost']:8.3f} {r['koniec']:7.3f} {r['zapominanie']:6.3f} | {l['L1']:.3f} {l['L2']:.3f}")
    print("Z+ koniec (2300):", wyn["Zplus_koniec_2300"])
    for k, v in res.items():
        print(k, "przyrost", {q: (round(w, 4) if isinstance(w, float) else w) for q, w in v["przyrost"].items()}, "| start", round(v["start"].get("srednia") or 0, 3))
    print("przeszczep:", {k: (v if "srednia" not in v else (round(v["srednia"], 4), v.get("przedzial95"))) for k, v in wyn["przeszczep"].items() if k.startswith(("wagi", "stat", "wzm"))})
    return wyn


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
