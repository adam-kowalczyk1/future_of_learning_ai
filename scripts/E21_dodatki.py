"""E21: analizy EKSPLORACYJNE (poza prerejestracją, bez wpływu na werdykty) i pomiar kosztu.
  python scripts/E21_dodatki.py analiza → logs/E21/bieg/dodatki.json
  python scripts/E21_dodatki.py koszt   → logs/E21/bieg/koszt.json (jeden proces, 3 życia ziarna 480)"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
KAT = Path("logs/E21/bieg")


def analiza():
    import E21_analiza as A
    A.KAT = KAT
    R, o = A.wczytaj(1000), {}
    ci = lambda x: A.pr(A.ci(np.array(x)))
    z, T = A.tabela(R, 1000)
    sr = {a: np.mean(list(q.values()), 0) for a, q in T.items()}
    o["WYBOR_minus"] = {a: ci(sr["WYBÓR"] - sr[a]) for a in ("K0", "K1", "K2", "K3", "K4")}
    o["WYBOR_minus_K2_scen"] = {s: ci(T["WYBÓR"][s] - T["K2"][s]) for s in A.SZ}
    o["CREATE_minus_K2_scen"] = {s: ci(T["CREATE"][s] - T["K2"][s]) for s in A.SZ}
    o["CREATE_minus_WYBOR_scen"] = {s: ci(T["CREATE"][s] - T["WYBÓR"][s]) for s in A.SZ}
    # gdyby S1 (świat bez ukrytych właściwości) był rzadszy albo częstszy: CREATE wobec K2 przy udziale S1 = w
    o["CREATE_minus_K2_udzial_S1"] = {str(w): ci(w * (T["CREATE"]["S1"] - T["K2"]["S1"]) + (1 - w) * np.mean([T["CREATE"][s] - T["K2"][s] for s in A.SZ[1:]], 0)) for w in (0, .1, .25, .5)}
    # przez całe życie: średni błąd przewidywania na bieżąco od 100. pchnięcia
    b = lambda r, a: np.log(np.mean(r["bledy"][a][100:]) / np.mean(r["bledy"]["K0"][100:]))
    o["na_biezaco"] = {a: {**{s: ci([b(R[s][q], a) for q in z]) for s in A.SZ}, "średnia": ci(np.mean([[b(R[s][q], a) for q in z] for s in A.SZ], 0))} for a in ("K1", "K2", "K3", "K4", "K6", "CREATE", "G", "H", "F średnia", "F regresja")}
    o["S5"] = {s: {a: ci([A.lb(r, a, 1000) for r in R[s].values()]) for a in ("K1", "K2", "K4", "CREATE")} for s in ("S5a", "S5b")}
    o["S7"] = {a: ci([A.lb(r, a, 1000) for r in R["S7"].values()]) for a in ("K1", "K2", "K4", "CREATE", "H")}
    o["S8_z_osia_przed_350"] = [int(sum(t < 350 for t in r["zdarzenia"])) for r in R["S8"].values()]
    o["S8_po_1000"] = {a: ci([A.lb(r, a, 1000) for r in R["S8"].values()]) for a in ("K1", "K2", "K4", "CREATE", "H")}
    ch = {s: [r["zdarzenia"][0] for r in R[s].values() if r["zdarzenia"]] for s in R}
    o["pierwsza_os"] = {s: dict(n=len(v), mediana=float(np.median(v)), min=min(v), maks=max(v)) for s, v in ch.items() if v}
    # S3+S4: życia, w których powstała oś, i te bez osi
    for s in ("S3", "S4"):
        d = np.array([[r["K_koncowe"] > 0, A.lb(r, "CREATE", 1000), A.lb(r, "K2", 1000)] for r in R[s].values()], float)
        o[f"{s}_z_osia"] = dict(n=int(d[:, 0].sum()), CREATE=ci(d[d[:, 0] == 1, 1]), K2=ci(d[d[:, 0] == 1, 2]))
        o[f"{s}_bez_osi"] = dict(n=int((1 - d[:, 0]).sum()), K2=ci(d[d[:, 0] == 0, 2]))
    # znaczenie osi: do której właściwości oś jest najbardziej podobna (wpływ na skutki) i która właściwość, zmieniona sama, najbardziej ją przesuwa
    WL = ["nachylenie x", "nachylenie y", "tarcie", "masa", "długość", "napęd"]
    for s in ("S3", "S4"):
        for nm in ("CREATE", "K2", "K4"):
            q, prz = [], []
            for r in R[s].values():
                if nm in r["interwencje"]:
                    c, cos = np.array(r["interwencje"][nm]["c"]), np.abs(np.array(r["interwencje"][nm]["cos"]))
                    d = np.array([np.abs(c[2 + 2 * i] - c[1 + 2 * i]) for i in range(len(r["zm"]))])
                    prz.append(d.max(1))
                    q += [(WL[r["zm"][int(cos[k].argmax())]], WL[r["zm"][int(d[:, k].argmax())]], float(np.sort(cos[k])[-2])) for k in range(len(cos))]
            o[f"znaczenie_{s}_{nm}"] = dict(zyc=len(prz), osi=len(q), podobna_do={w: sum(v[0] == w for v in q) for w in WL}, przesuwana_przez={w: sum(v[1] == w for v in q) for w in WL}, zgodne=float(np.mean([v[0] == v[1] for v in q])), czyste=float(np.mean([v[2] < 0.3 for v in q])), przesuniecie=dict(zip([WL[i] for i in next(iter(R[s].values()))["zm"]], np.median(prz, 0).round(2).tolist())))
    (KAT / "dodatki.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    f = lambda v: "%+.1f [%+.1f; %+.1f]" % tuple(v) if isinstance(v, list) and len(v) == 3 and isinstance(v[0], float) else {k: f(q) for k, q in v.items()} if isinstance(v, dict) else v
    for k, v in o.items():
        print(k, f(v))


def koszt():
    import E21 as G
    o = {}
    for sc in ("S1", "S3", "S4"):
        pelna = next(k for k in G.SCEN if k.startswith(sc))
        X, Y, *_ = G.zycie(pelna, 480, 1000)
        M = {**{f"K{k}": G.Osie(k) for k in (0, 1, 2, 3, 4, 6)}, "CREATE": G.Tworca()}
        t_u, wspolny, sk = {a: 0.0 for a in M}, 0.0, 1.0
        for t in range(G.T0, 1001, G.KROK_T):
            t0 = time.perf_counter(); P = G.Przeszlosc(X[:t], Y[:t]); wspolny += time.perf_counter() - t0
            for a, m in M.items():
                t0 = time.perf_counter()
                m.ucz(P)
                if t < 1000:
                    x, y = X[t:t + G.KROK_T], Y[t:t + G.KROK_T]
                    if a == "CREATE":
                        m.przezyj(t, x, y, float(G.blad(P.e0).mean()))
                    else:
                        m.na_biezaco(x, y)
                t_u[a] += time.perf_counter() - t0
        q = {}
        for a, m in M.items():
            u = m.mod if a == "CREATE" else m
            t0 = time.perf_counter()
            for _ in range(20):
                b, h = u.baza(X[:500]), u.wplywy(X[:500]) if u.K else 0
            p500 = (time.perf_counter() - t0) / 20 * 1000
            t0 = time.perf_counter()
            for _ in range(20):
                if u.K:
                    u.c(u.wplywy(X[:20]) / u.P.sk[:, None], u.reszta(X[:20], Y[:20]))
            c20 = (time.perf_counter() - t0) / 20 * 1000
            q[a] = dict(nauka_s=t_u[a], przewidywanie_500_ms=p500, rozpoznanie_20_ms=c20, osie=u.K, liczb_w_modelu=1000 * (8 + 3 + u.K), modeli_w_nauce=1 + len(m.kand) if a == "CREATE" else 1)
        o[sc] = dict(wspolne_jadro_s=wspolny, uczniowie=q)
        print(sc, "jądro %.1f s" % wspolny, {a: {k: round(v, 2) for k, v in w.items()} for a, w in q.items()}, flush=True)
    (KAT / "koszt.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"analiza": analiza, "koszt": koszt}[sys.argv[1]]()
