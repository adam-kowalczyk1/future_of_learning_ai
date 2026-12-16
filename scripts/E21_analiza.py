"""E21: analiza według PREREG Iteracja 122. python scripts/E21_analiza.py [kat] → <kat>/analiza.json"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else Path("logs/E21/bieg")
STALE, KI, P = ("K0", "K1", "K2", "K3", "K4", "K6"), (3, 4, 5), 5 / 3  # miara główna: błąd w niewidzianych światach po 5, 10 i 20 pchnięciach
SZ = ("S1", "S2", "S3", "S4")


def wczytaj(n):
    R = {}
    for f in sorted(glob.glob(str(KAT / f"S*_{n}_s*.json"))):
        r = json.loads(Path(f).read_text())
        dod = KAT / "ocena_4000" / f"{Path(f).name.split('_')[0]}_s{r['seed']}.json"
        if n == 4000 and dod.exists():  # pomiar końcowy z scripts/E21_4000.py
            r["ocena"]["4000"] = json.loads(dod.read_text())["ocena"]
        R.setdefault(Path(f).name.split("_")[0], {})[r["seed"]] = r
    return R


def lb(r, a, t, ki=KI):
    """log(błąd ucznia / błąd K0) na niewidzianych światach po t pchnięciach życia."""
    o = r["ocena"][str(t)]
    return float(np.log(np.mean([o[a][k] for k in ki]) / o["K0"][0]))


def wyb(r):
    return f"K{r['wybor_K']}"


def pr(x):
    """log-iloraz → zmiana błędu w %"""
    return [100 * (np.exp(v) - 1) for v in x]


def tabela(R, t, ki=KI):
    """Uczeń × ziarno: średnia log-ilorazu z S1–S4 i osobno dla scenariuszy."""
    z = sorted(set.intersection(*[set(R[s]) for s in SZ if s in R]))
    arms = list(R["S1"][z[0]]["ocena"][str(t)])
    T = {a: {s: np.array([lb(R[s][q], a, t, ki) for q in z]) for s in SZ if s in R} for a in arms}
    if t == R["S1"][z[0]]["n"]:
        T["WYBÓR"] = {s: np.array([lb(R[s][q], wyb(R[s][q]), t, ki) for q in z]) for s in SZ if s in R}
    return z, T


def glowne(R, t):
    z, T = tabela(R, t)
    sr = {a: np.mean([v for v in q.values()], 0) for a, q in T.items()}
    dwa = {a: (q["S3"] + q["S4"]) / 2 for a, q in T.items()}
    najl = min(STALE, key=lambda a: sr[a].mean())
    o = dict(n=len(z), t=t, sredni_blad={a: pr(ci(v)) for a, v in sr.items()}, po_scenariuszach={a: {s: pr(ci(v)) for s, v in q.items()} for a, q in T.items()}, najlepsza_stala=najl)
    o["T1"] = dict(zmiana_bledu=pr(ci(dwa["CREATE"], P)))
    o["T1"]["spelniony"] = o["T1"]["zmiana_bledu"][2] < 0 and o["T1"]["zmiana_bledu"][0] <= -5
    o["T3"] = dict(wobec=najl, zmiana_bledu=pr(ci(sr["CREATE"] - sr[najl], P)))
    d = o["T3"]["zmiana_bledu"]
    o["T3"]["odczyt"] = "lepszy" if d[2] < 0 and d[0] <= -2 else "gorszy" if d[1] > 0 else "równoważny" if d[1] > -3 and d[2] < 3 else "nierozstrzygnięte"
    o["CREATE_minus"] = {a: pr(ci(sr["CREATE"] - v)) for a, v in sr.items() if a != "CREATE"}
    o["CREATE_minus_S3S4"] = {a: pr(ci(dwa["CREATE"] - v)) for a, v in dwa.items() if a != "CREATE"}
    return o


def osie(R):
    o = {}
    for s, q in R.items():
        K = np.array([r["K_koncowe"] for r in q.values()])
        o[s] = dict(n=len(K), K=K.tolist(), srednia=float(K.mean()), udzial_z_osia=float((K > 0).mean()), zdarzenia=[r["zdarzenia"] for r in q.values()], wybor=[r["wybor_K"] for r in q.values()], granice=[len(r["granice_robota"]) for r in q.values()], granice_prawdziwe=[len(r["granice_prawdziwe"]) for r in q.values()])
    return o


def main(n):
    R = wczytaj(n)
    o = dict(n_zycia=n, osie=osie(R), kontrola=sorted({x for q in R.values() for r in q.values() for x in r["kontrola"]}), maks_m=max(r["maks_m"] for q in R.values() for r in q.values()))
    if all(s in R for s in SZ) or n == 4000:  # przy 4000 (drugorzędnie) średnia z dostępnych S1, S3, S4
        o["budzety"] = {str(t): glowne(R, t) for t in ((200, 500, 1000) if n == 1000 else (n,))}
        g = o["glowne"] = o["budzety"][str(n)]
        zle = [int(r["K_koncowe"] > 0) for s in ("S1", "S5a") if s in R for r in R[s].values()]
        o["T2"] = dict(zbedne=sum(zle), z=len(zle), udzial=float(np.mean(zle)), spelniony=float(np.mean(zle)) <= 0.1)
        o["werdykt_CREATE"] = "POTWIERDZONE" if g["T1"]["spelniony"] and o["T2"]["spelniony"] else "ODRZUCONE" if g["T1"]["zmiana_bledu"][1] > -5 or o["T2"]["udzial"] > 0.2 else "NIEROZSTRZYGNIĘTE"
        o["po_k"] = {s: {a: [pr(ci([lb(r, a, n, (k,)) for r in R[s].values()])) for k in range(6)] for a in ("K1", "K2", "K4", "K6", "CREATE", "G", "H", "F średnia", "F regresja") if all(a in r["ocena"][str(n)] for r in R[s].values())} for s in SZ if s in R}
    if "S6" in R:  # związek dwóch właściwości zerwany w połowie
        q = R["S6"].values()
        o["S6"] = {a: dict(przed=pr(ci([lb(r, a, n // 2) for r in q])), po=pr(ci([lb(r, a, n) for r in q]))) for a in ("K1", "K2", "K4", "CREATE", "H")}
    if "S7" in R:  # nowy czynnik w drugiej połowie; kontrola: S2 (nic nowego)
        f = lambda s: np.array([sum(t >= n // 2 for t in r["zdarzenia"]) > 0 for r in R[s].values()], float)
        o["S7"] = dict(nowa_os_po_polowie=float(f("S7").mean()), kontrola_S2=float(f("S2").mean()), roznica=ci(f("S7") - f("S2")) if len(f("S7")) == len(f("S2")) else None)
    if "S8" in R and n == 1000:  # środkowa część życia bez nachyleń: czy wiedza o nachyleniu przetrwała
        q = R["S8"].values()
        o["S8"] = {a: pr(ci([np.log(np.mean([r["ocena"]["650"][a][k] for k in KI]) / np.mean([r["ocena"]["350"][a][k] for k in KI])) for r in q])) for a in ("K0", "K1", "K2", "K4", "CREATE")}
    if n == 1000 and "S2" in R and "stary" in next(iter(R["S2"].values())):
        o["stary_odkryty"] = {s: {w: pr(ci([np.log(np.mean([r["stary"][w][k] for k in KI]) / r["ocena"]["1000"]["K0"][0]) for r in R[s].values()])) for w in ("siec", "odkryty")} for s in SZ[1:]}
    u = [(s, r["K_koncowe"], r["kontrole"], r["ocena"][str(n)]) for s, q in R.items() for r in q.values() if "kontrole" in r]
    o["usuniecie_osi"] = [dict(scen=s, K=K, os=i + 1, zmiana=pr([np.log(np.mean([c[f"bez {i + 1}"][k] for k in KI]) / np.mean([z["CREATE"][k] for k in KI]))])[0]) for s, K, c, z in u for i in range(K)]
    o["losowe_osie"] = pr(ci([np.log(np.mean([c["LOSOWE"][k] for k in KI]) / np.mean([z["CREATE"][k] for k in KI])) for *_, c, z in u])) if u else None
    for s in ("S3", "S4"):
        if s in R and "interwencje" in next(iter(R[s].values())):
            C = {}
            for nm in ("K1", "K2", "K4", "CREATE"):
                v = [np.max(np.abs(r["interwencje"][nm]["cos"]), 0) for r in R[s].values() if nm in r["interwencje"]]
                if v:
                    C[nm] = dict(n=len(v), najlepsze_podobienstwo=np.mean(v, 0).tolist())
            o.setdefault("znaczenie_osi", {})[s] = C
    Path(KAT / f"analiza_{n}.json").write_text(json.dumps(o, indent=1, ensure_ascii=False, default=lambda v: v.item()))
    f = lambda v: "%+.1f [%+.1f; %+.1f]" % tuple(v)
    for s, q in o["osie"].items():
        print(s, "osie", q["K"], "śr. %.2f" % q["srednia"], "wybór po życiu", q["wybor"])
    for t, g in o.get("budzety", {}).items():
        print(f"--- po {t}: zmiana błędu wobec K0 [%], średnia S1–S4 | S1 S2 S3 S4")
        for a, v in sorted(g["sredni_blad"].items(), key=lambda q: q[1][0]):
            print(f"  {a:12s} {f(v):28s}", " ".join("%+6.1f" % g["po_scenariuszach"][a][s][0] for s in SZ if s in R))
        print("  T1", f(g["T1"]["zmiana_bledu"]), g["T1"]["spelniony"], "| T3 wobec", g["T3"]["wobec"], f(g["T3"]["zmiana_bledu"]), g["T3"]["odczyt"])
    for k in ("T2", "werdykt_CREATE", "S6", "S7", "S8", "stary_odkryty", "losowe_osie", "znaczenie_osi", "kontrola", "maks_m"):
        if k in o:
            print(k, json.dumps(o[k], ensure_ascii=False, default=float)[:700])


if __name__ == "__main__":
    main(int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
