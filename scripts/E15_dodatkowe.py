"""E15 — analizy eksploracyjne (rejestracja: PREREG, Iteracja 108, dopiski 2 i 4): E15-D ciekawość, E15-E odzyskiwanie A→B→A, E15-F obrót, podział na rodzaje zmian, koszt J, oraz E15-B/C z logs/E15/bc.
Bez korekty wielokrotnych porównań; przedziały 95% bootstrap po jednostkach. Wyjście logs/E15/<tag>_dodatkowe.json."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15_analiza as A  # noqa: E402

OUT = Path("logs/E15")


def bs(v, rng, n=4000):
    v = np.array([x for x in v if x is not None and np.isfinite(x)])
    if len(v) < 2:
        return dict(n=len(v), srednia=float(v.mean()) if len(v) else None)
    b = np.array([v[rng.integers(len(v), size=len(v))].mean() for _ in range(n)])
    return dict(n=len(v), srednia=float(v.mean()), przedzial95=[float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))])


def kr(r):
    return np.array([r["krzywa"][str(t)]["sukces"] for t in A.T])


def main(tag="main"):
    jed, rng, wyn = A.wczytaj(tag), np.random.default_rng(1), {}
    jed = {u: d for u, d in jed.items() if d.get("koniec")}
    sk = lambda d, k: d["skladowe"].get(k)
    przyr = lambda r: float(np.trapezoid(kr(r) - kr(r)[0], A.T) / 300)
    # E15-D
    def sr3(d, arm, f):
        v = [f(sk(d, f"{arm}|cel|N{j}")) for j in range(3) if sk(d, f"{arm}|cel|N{j}")]
        return float(np.mean(v)) if v else np.nan
    D = {}
    for a in ("D0", "D", "K1", "K3", "K0"):
        D[a] = {m: bs([sr3(d, a, f) for d in jed.values()], rng) for m, f in (("start", lambda r: kr(r)[0]), ("przyrost", przyr), ("koniec", lambda r: kr(r)[-1]))}
    for a, b in (("D0", "K1"), ("D", "K1"), ("K3", "D0"), ("K3", "D")):
        D[f"{a}-{b}"] = {m: bs([sr3(d, a, f) - sr3(d, b, f) for d in jed.values()], rng) for m, f in (("start", lambda r: kr(r)[0]), ("przyrost", przyr))}
    wyn["E15-D_ciekawosc"] = D
    # E15-E
    E = {}
    for a in ("K0", "K1", "K3", "POM", "Z0"):
        v = [(sk(d, f"{a}|cel|ABA"), sk(d, f"{a}|cel|N0")) for d in jed.values() if sk(d, f"{a}|cel|ABA") and sk(d, f"{a}|cel|N0")]
        E[a] = dict(start_ABA_minus_N0=bs([kr(x)[0] - kr(y)[0] for x, y in v], rng), przyrost_ABA_minus_N0=bs([przyr(x) - przyr(y) for x, y in v], rng),
                    koniec_ABA_minus_N0=bs([kr(x)[-1] - kr(y)[-1] for x, y in v], rng))
        # świat ten sam, ale model różny — kontrola startu: przyrost przy podobnym starcie (różnica przyrostu po odjęciu regresji na różnicy startu)
        dz = np.array([kr(x)[0] - kr(y)[0] for x, y in v]); dp = np.array([przyr(x) - przyr(y) for x, y in v])
        if len(v) > 3 and dz.std() > 0:
            b1 = np.polyfit(dz, dp, 1)
            E[a]["przyrost_przy_rownym_starcie"] = float(b1[1])
    wyn["E15-E_ABA"] = E
    # E15-F
    F = {a: bs([sk(d, f"obrot|{a}")["sukces"] for d in jed.values() if sk(d, f"obrot|{a}")], rng) for a in ("K0", "K1", "K3", "POM", "Z0")}
    for a, b in (("K3", "K1"), ("K1", "Z0"), ("K0", "Z0"), ("K3", "K0")):
        F[f"{a}-{b}"] = bs([sk(d, f"obrot|{a}")["sukces"] - sk(d, f"obrot|{b}")["sukces"] for d in jed.values() if sk(d, f"obrot|{a}") and sk(d, f"obrot|{b}")], rng)
    wyn["E15-F_obrot"] = F
    # podział na rodzaje zmian (zadania niezależne)
    P = {}
    for a in ("K0", "K1", "K3", "POM", "Z0"):
        for d in jed.values():
            for j in range(3):
                r = sk(d, f"{a}|cel|N{j}")
                if r:
                    P.setdefault(r["zmiana"], {}).setdefault(a, []).append((kr(r)[0], przyr(r), kr(r)[-1]))
    wyn["wg_zmiany"] = {z: {a: dict(n=len(v), start=float(np.mean([x[0] for x in v])), przyrost=float(np.mean([x[1] for x in v])), koniec=float(np.mean([x[2] for x in v]))) for a, v in m.items()} for z, m in P.items()}
    zp = {}
    for d in jed.values():
        for j in range(3):
            r = sk(d, f"Zplus|cel|N{j}")
            if r:
                zp.setdefault(r["zmiana"], []).append(r["krzywa"]["2300"]["sukces"])
    wyn["Zplus_wg_zmiany_2300"] = {z: float(np.mean(v)) for z, v in zp.items()}
    # koszt J
    J = {}
    for d in jed.values():
        for k, r in d["skladowe"].items():
            if isinstance(r, dict) and "s_wall" in r:
                J.setdefault(k.split("|")[0] if not k.startswith("f1_") else k, []).append(r["s_wall"])
    wyn["koszt_s_na_skladowa"] = {k: float(np.mean(v)) for k, v in J.items()}
    wyn["jednostek"] = len(jed)
    # POST HOC (po obejrzeniu danych pośrednich; nie zmienia werdyktu): efekt „miejsca do poprawy” — ramię z niższym startem ma większy przyrost samym faktem niższego startu.
    # ANCOVA na poziomie (jednostka, zadanie): przyrost ~ 1 + start + K1 + K3 (odniesienie K0); bootstrap po jednostkach. Oraz różnice końca i pola bez kontroli startu.
    wiersze = []
    for ui, (u, d) in enumerate(jed.items()):
        for a in ("K0", "K1", "K3"):
            for j in range(3):
                r = sk(d, f"{a}|cel|N{j}")
                if r:
                    c = kr(r)
                    wiersze.append((ui, a, j, c[0], przyr(r), c[-1], float(np.trapezoid(c, A.T) / 300)))
    if wiersze:
        ids = sorted({w[0] for w in wiersze})
        def ols(rows, y):
            X = np.array([[1, w[3], w[1] == "K1", w[1] == "K3"] for w in rows], float)
            Y = np.array([w[y] for w in rows], float)
            return np.linalg.lstsq(X, Y, rcond=None)[0]
        por = {}
        for nazwa, y in (("przyrost_kontrola_startu", 4), ("koniec_kontrola_startu", 5), ("pole_kontrola_startu", 6)):
            b0 = ols(wiersze, y)
            bsb = []
            for _ in range(2000):
                pick = rng.choice(ids, len(ids))
                rows = [w for q in pick for w in wiersze if w[0] == q]
                bsb.append(ols(rows, y))
            bsb = np.array(bsb)
            por[nazwa] = {k: dict(wsp=float(b0[i]), przedzial95=[float(np.percentile(bsb[:, i], 2.5)), float(np.percentile(bsb[:, i], 97.5))]) for i, k in ((1, "start"), (2, "K1-K0"), (3, "K3-K0"))}
        for nazwa, y in (("koniec_bez_kontroli", 5), ("pole_bez_kontroli", 6)):
            for a in ("K1", "K3"):
                v = []
                for u in ids:
                    x = [w[y] for w in wiersze if w[0] == u and w[1] == a]
                    z = [w[y] for w in wiersze if w[0] == u and w[1] == "K0"]
                    if x and z:
                        v.append(np.mean(x) - np.mean(z))
                por[f"{nazwa}_{a}-K0"] = bs(v, rng)
        wyn["POSTHOC_start"] = por
    # E15-B i E15-C
    bc = A.wczytaj("bc") if (OUT / "bc").exists() else {}
    bc = {u: d for u, d in bc.items() if d.get("koniec")}
    if bc:
        B = {}
        for p in (0, 10, 25, 50, 75):
            vs = []
            for d in bc.values():
                ks = [d["skladowe"].get(f"B{p}|cel|N{j}") for j in range(3)]
                if all(ks):
                    vs.append((np.mean([kr0(r) for r in ks]), np.mean([r["krzywa"][max(r["krzywa"], key=int)]["sukces"] for r in ks]), np.mean([np.trapezoid(np.array([r["krzywa"][str(t)]["sukces"] for t in A.T]) - r["krzywa"]["0"]["sukces"], A.T) / 300 for r in ks])))
            B[f"c={p}%"] = dict(n=len(vs), start=bs([x[0] for x in vs], rng), koniec_rowny_budzet=bs([x[1] for x in vs], rng), przyrost300=bs([x[2] for x in vs], rng))
        wyn["E15-B_dlugosc"] = B
        C = {}
        for w in ("rozne", "trudnosc"):
            vs = [(np.mean([kr(d["skladowe"][f"C{w}|cel|N{j}"])[0] for j in range(3)]), np.mean([przyr(d["skladowe"][f"C{w}|cel|N{j}"]) for j in range(3)])) for d in bc.values() if all(f"C{w}|cel|N{j}" in d["skladowe"] for j in range(3))]
            C[w] = dict(start=bs([x[0] for x in vs], rng), przyrost=bs([x[1] for x in vs], rng))
        vs = [(np.mean([kr(jed[u]["skladowe"][f"K3|cel|N{j}"])[0] for j in range(3)]), np.mean([przyr(jed[u]["skladowe"][f"K3|cel|N{j}"]) for j in range(3)])) for u in bc if u in jed]
        C["stabilny(K3)"] = dict(start=bs([x[0] for x in vs], rng), przyrost=bs([x[1] for x in vs], rng))
        wyn["E15-C_roznorodnosc"] = C
    (OUT / f"{tag}_dodatkowe.json").write_text(json.dumps(wyn, indent=1, ensure_ascii=False, default=float))
    fm = lambda x: "-" if x.get("srednia") is None else f"{x['srednia']:+.3f}" + (f" [{x['przedzial95'][0]:+.3f}; {x['przedzial95'][1]:+.3f}]" if "przedzial95" in x else "")
    print("jednostek:", len(jed))
    if "POSTHOC_start" in wyn:
        print("POSTHOC:", json.dumps({k: (v if "srednia" in v else {q: (round(w["wsp"], 3), [round(x, 3) for x in w["przedzial95"]]) for q, w in v.items()}) for k, v in wyn["POSTHOC_start"].items()}, ensure_ascii=False)[:1500])
    print("E15-D:", {k: {m: fm(v) for m, v in x.items()} for k, x in D.items()})
    print("E15-E:", {a: {m: (fm(v) if isinstance(v, dict) else round(v, 3)) for m, v in x.items()} for a, x in E.items()})
    print("E15-F:", {k: fm(v) for k, v in F.items()})
    if "E15-B_dlugosc" in wyn:
        print("E15-B:", {k: {m: (fm(v) if isinstance(v, dict) else v) for m, v in x.items()} for k, x in wyn["E15-B_dlugosc"].items()})
        print("E15-C:", {k: {m: fm(v) for m, v in x.items()} for k, x in wyn["E15-C_roznorodnosc"].items()})
    return wyn


def kr0(r):
    return r["krzywa"]["0"]["sukces"]


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")


def transfer_lancuch(tag="main"):
    """Czy doświadczenie z poprzednimi zmianami podnosi wynik na KOLEJNEJ, nieznanej zmianie? Start i koniec zadania j w łańcuchu (po adaptacji do zadań 0..j−1) minus to samo zadanie niezależnie (od modelu po fazie 1).
    Różnica startów = transfer wiedzy między zmianami; różnica przyrostów = szybkość. Eksploracyjne (post hoc)."""
    jed = {u: d for u, d in A.wczytaj(tag).items() if d.get("koniec")}
    rng, out = np.random.default_rng(2), {}
    for a in ("K0", "K1", "K3", "POM", "Z0"):
        for j in (1, 2):
            v = [(d["skladowe"][f"{a}|cel|L{j}"], d["skladowe"][f"{a}|cel|N{j}"]) for d in jed.values() if f"{a}|cel|L{j}" in d["skladowe"]]
            kr_ = lambda r: np.array([r["krzywa"][str(t)]["sukces"] for t in A.T])
            out[f"{a} zadanie {j + 1}"] = dict(start_lancuch_minus_niezalezne=bs([kr_(x)[0] - kr_(y)[0] for x, y in v], rng), koniec_lancuch_minus_niezalezne=bs([kr_(x)[-1] - kr_(y)[-1] for x, y in v], rng),
                                               przyrost_lancuch_minus_niezalezne=bs([np.trapezoid(kr_(x) - kr_(x)[0], A.T) / 300 - np.trapezoid(kr_(y) - kr_(y)[0], A.T) / 300 for x, y in v], rng))
    (OUT / f"{tag}_transfer_lancuch.json").write_text(json.dumps(out, indent=1, default=float))
    fm = lambda x: f"{x['srednia']:+.3f} [{x['przedzial95'][0]:+.3f};{x['przedzial95'][1]:+.3f}]"
    for k, v in out.items():
        print(k, {m: fm(w) for m, w in v.items()})
    return out
