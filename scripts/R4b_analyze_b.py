"""R4b, wersja (b): stół pochylony o 10° (przyczyna SPOZA listy), bez łaty szumu, bez par. Świat inny niż w biegu głównym — liczb nie porównywać wprost.
Użycie: R4b_analyze_b.py wybor            → logs/R4b/wybor_b.json (próg „żadna z listy” BAYES i IDENT: najwyższe średnie pole w strojeniu, ziarna 90, 91)
        R4b_analyze_b.py pilotb | mainb   → logs/R4b/analysis_<etap>.json
Miara główna: pole w epizodach z pochylonym stołem (średnia z 2 epizodów ziarna), pary po ziarnie. Obok: pole w epizodach z przyczyną z listy, trafność deklaracji „żadna”."""
import json
import sys

import numpy as np

import R4b_analyze as A
from src.analysis.trials import sign_flip_p

PROGI = dict(V=0.05, V_ODRZ=0.02, P=0.01)
PARY = [("H", "BAYES"), ("H", "IDENT"), ("H", "C_PIEC"), ("BAYES", "IDENT"), ("BAYES", "C_PIEC"), ("IDENT", "C_PIEC")]


def zbierz(etap):
    R = A.zbierz(etap)
    for biegi in R.values():
        for d in biegi.values():
            pp = d["pole_po_przyczynie"]
            d["pole_zadna"], d["pole_lista"] = pp["zadna"], float(np.mean([v for p, v in pp.items() if p != "zadna"]))
    return R


if __name__ == "__main__":
    etap = sys.argv[1]
    if etap == "wybor":
        siatka = sorted({f.name.split("_")[0][len("strojb"):] for f in A.OUT.glob("strojb*_*.json")}, key=float)
        T = {c: zbierz(f"strojb{c}") for c in siatka}
        wyb = {}
        for b in ("KW", "PR"):
            for u in ("BAYES", "IDENT"):
                tab = {c: A.tabela(T[c][(b, u)]) for c in siatka if (b, u) in T[c]}
                naj = max(tab, key=lambda c: tab[c]["pole"])
                wyb.setdefault(b, {})[u] = float(naj)
                wyb[b][f"_{u}"] = dict(na_brzegu=naj in (siatka[0], siatka[-1]), tabela={c: dict(pole=t["pole"], pole_stol=float(np.mean([d["pole_zadna"] for d in T[c][(b, u)].values()])), trafne=t["trafne_n"], trafne_po_przyczynie=t["trafne_po_przyczynie"], n_biegow=t["n_ziaren"]) for c, t in tab.items()})
                print(b, u, "→", naj, {c: (round(v["pole"], 3), round(v["pole_stol"], 3), v["trafne"]) for c, v in wyb[b][f"_{u}"]["tabela"].items()})
        (A.OUT / "wybor_b.json").write_text(json.dumps(wyb, ensure_ascii=False, indent=1))
        sys.exit(0)
    R = zbierz(etap)
    wyn, v = dict(etap=etap, progi=PROGI), {}
    for b in sorted({b for b, _ in R}):
        T = {u: A.tabela(biegi) for (bb, u), biegi in R.items() if bb == b}
        for u, t in T.items():
            t["pole_stol"], t["pole_lista"] = (float(np.mean([d[k] for d in R[(b, u)].values()])) for k in ("pole_zadna", "pole_lista"))
        testy = {k: {f"{x} - {y}": A.roznica(R, b, x, y, k) for x, y in PARY if A.roznica(R, b, x, y, k)} for k in ("pole_zadna", "pole_lista", "pole")}
        kd = max((u for u in A.KLASYCZNE_DIAGNOZY if u in T), key=lambda u: T[u]["pole_stol"], default=None)
        r = A.roznica(R, b, "H", kd, "pole_zadna") if kd else None
        if r:
            v[b] = dict(wobec=kd, roznica=r["srednia"], p=r["p"], potwierdza=bool(r["srednia"] >= PROGI["V"] and r["p"] < PROGI["P"]), odrzuca=bool(r["srednia"] <= PROGI["V_ODRZ"]))
        # reguły odczytu R1–R3 z prerejestracji 104b
        reg = {}
        if "C_PIEC" in T:
            c = R[(b, "C_PIEC")]
            f = sign_flip_p(np.array([d["przed"] - d["pole_zadna"] for d in c.values()]))
            reg["R1_stol_szkodzi"] = dict(spadek=f["srednia"], p=f["p_jednostronne"], zachodzi=bool(f["srednia"] >= 0.05 and f["p_jednostronne"] < 0.01))
            dg = max((u for u in ("H",) + tuple(A.KLASYCZNE_DIAGNOZY) if u in T), key=lambda u: T[u]["pole_stol"], default=None)
            if dg:
                f = sign_flip_p(np.array([c[s]["pole_zadna"] - R[(b, dg)][s]["pole_zadna"] for s in c if s in R[(b, dg)]]))
                reg["R2_diagnoza_szkodzi"] = dict(wobec=dg, roznica=f["srednia"], p=f["p_jednostronne"], zachodzi=bool(f["srednia"] >= 0.03 and f["p_jednostronne"] < 0.01))
        wyn[b] = dict(tabela=T, testy=testy, reguly=reg)
        print("   REGUŁY", reg)
        print(f"\n== {b} ==")
        for u, t in sorted(T.items(), key=lambda kv: -kv[1]["pole_stol"]):
            print(f"{u:8s} przed {t['przed']:.3f} | pole stół {t['pole_stol']:.3f} lista {t['pole_lista']:.3f} razem {t['pole']:.3f} końc. {t['koncowy']:.3f} | trafne {t['trafne_n']} {t['trafne_po_przyczynie']} | zbędna napr. {t['epizody_ze_zbedna_naprawa']:.2f} ep."
                  f" | pytań {t['pytania']:.1f} | {t['czas_biegu_s']:.0f} s" + (f" | LLM {t['llm']['wywolan_na_epizod']:.1f} wyw., {t['llm']['usd_na_epizod']:.3f} USD, {t['llm']['sekund_na_epizod']:.0f} s na epizod, razem {t['llm']['usd_razem']:.2f} USD" if "llm" in t else ""))
        for k, tt in testy.items():
            for n, x in tt.items():
                print(f"   {k} {n}: {x['srednia']:+.3f} (p = {x['p']:.4f}, {x['dodatnie']} z {x['n']})")
    wyn["werdykt_b"] = dict(wynik="brak danych" if len(v) < 2 else "POTWIERDZONE" if all(x["potwierdza"] for x in v.values()) else "ODRZUCONE" if all(x["odrzuca"] for x in v.values()) else "NIEROZSTRZYGNIĘTE", ciala=v)
    print("\nWERDYKT (b):", wyn["werdykt_b"]["wynik"], v)
    (A.OUT / f"analysis_{etap}.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
