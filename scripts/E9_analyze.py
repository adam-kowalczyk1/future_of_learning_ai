"""E9: wybór ustawień po strojeniu i analiza pilota / biegu głównego (napisane przed pomiarem).

Użycie: E9_analyze.py wybor | pilot | main   →  logs/E9/wybor.json, logs/E9/analysis_<etap>.json
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.trials import sign_flip_p, trials_to_criterion  # noqa: E402

D = Path("logs/E9")
BODIES, UCZ = ("KW", "PR"), ("L", "D0", "D", "LP", "POMIESZANE")
GLOWNY = "5"  # próg główny (mm = °): ustalany w prerejestracji przed biegiem głównym
PROG, SUSTAIN = 0.60, 2


def load(tag, body, lata, uczen, seed):
    f = D / f"{tag}_{body}_lata{lata}_{uczen}_s{seed}.json"
    return json.loads(f.read_text()) if f.exists() else None


def med(v):
    """Mediana z cenzurą: None liczy się jako „gorzej niż budżet”; jeśli mediana wypada na cenzurze — None."""
    m = float(np.median([np.inf if x is None else x for x in v]))
    return None if not np.isfinite(m) else m


def do_kryterium(o, kr):
    i = trials_to_criterion(o["ocena"][kr]["sukces"], PROG, True, SUSTAIN)
    return None if i is None else o["pchniecia"][i - 1]


def pole(o, kr):
    """Średni sukces po ocenach od 100 pchnięć (pole pod krzywą uczenia)."""
    return float(np.mean([s for p, s in zip(o["pchniecia"], o["ocena"][kr]["sukces"]) if p >= 100]))


def wybor():
    out = {}
    for b in BODIES:
        tab = {}
        for lr in ("0.0003", "0.001", "0.003", "0.01"):
            for k in (100, 300):
                v = []
                for s in (90, 91):
                    o = load(f"lr{lr}k{k}", b, 1, "L", s)
                    if o:
                        v.append(np.mean([m["mm"] / 15 + m["deg"] / 15 for p, m in zip(o["pchniecia"], o["model"]) if p in (500, 1000, 2000)]))
                if len(v) == 2:
                    tab[f"{lr}|{k}"] = float(np.mean(v))
        heur = {}
        for ko in (125, 250, 500, 1000, 2000):
            v = [np.mean([o["ocena"][kr]["sukces"] for kr in ("15", "5")]) for s in (90, 91) if (o := load(f"heur{ko}", b, 1, "HEUR", s))]
            if len(v) == 2:
                heur[str(ko)] = float(np.mean(v))
        best, bh = min(tab, key=tab.get), max(heur, key=heur.get)
        out[b] = dict(lr=float(best.split("|")[0]), kroki=int(best.split("|")[1]), k_obr=float(bh), blad_modelu=tab, sukces_heur=heur,
                      lr_na_brzegu=best.split("|")[0] in ("0.0003", "0.01"), k_obr_na_brzegu=bh in ("125", "2000"))
        print(b, "model:", {k: round(v, 3) for k, v in tab.items()}, "→", best, "| HEUR:", heur, "→", bh)
    (D / "wybor.json").write_text(json.dumps(out, indent=1))


def analiza(etap):
    seeds = (100, 101) if etap == "pilot" else tuple(range(12))
    pmax = 1.01 if etap == "pilot" else 0.01  # w pilocie (2 ziarna) p < 0,01 jest nieosiągalne — tylko stosunki
    out = {"etap": etap, "ziarna": list(seeds), "prog_glowny": GLOWNY}
    for b in BODIES:
        ob = out[b] = {}
        for lata in (1, 0):
            R = {u: [load(etap, b, lata, u, s) for s in seeds] for u in UCZ + ("HEUR", "LOS0")}
            R = {u: v for u, v in R.items() if all(x is not None for x in v)}
            if "L" not in R:
                continue
            ol = ob[f"lata{lata}"] = {}
            for kr in ("15", "5"):
                t = ol[f"prog{kr}"] = {}
                for u in R:
                    if u in ("HEUR", "LOS0"):
                        t[u] = dict(sukces=float(np.mean([o["ocena"][kr]["sukces"] for o in R[u]])), po_ziarnach=[o["ocena"][kr]["sukces"] for o in R[u]])
                        continue
                    ttc = [do_kryterium(o, kr) for o in R[u]]
                    t[u] = dict(pchniecia_do_kryterium=ttc, mediana=med(ttc), osiagnelo=sum(x is not None for x in ttc),
                                pole=[pole(o, kr) for o in R[u]], pole_srednie=float(np.mean([pole(o, kr) for o in R[u]])),
                                sukces_koncowy=float(np.mean([o["ocena"][kr]["sukces"][-1] for o in R[u]])),
                                krzywa=np.mean([o["ocena"][kr]["sukces"] for o in R[u]], 0).round(3).tolist())
                testy = t["testy"] = {}
                for a, c in (("D", "L"), ("LP", "L"), ("D0", "L"), ("D", "D0"), ("L", "POMIESZANE")):
                    if a in R and c in R:
                        testy[f"pole {a} > {c}"] = sign_flip_p(np.array(t[a]["pole"]) - np.array(t[c]["pole"]))
                if "HEUR" in R:
                    for u in ("L", "D", "LP", "POMIESZANE"):
                        if u in R:
                            d = np.array([o["ocena"][kr]["sukces"][-1] for o in R[u]]) - np.array(t["HEUR"]["po_ziarnach"])
                            testy[f"koniec {u} > HEUR"] = sign_flip_p(d)
                            testy[f"koniec {u} > HEUR + 0,15"] = sign_flip_p(d - 0.15)
            ol["pchniecia_ocen"] = R["L"][0]["pchniecia"]
            ol["poboczne"] = {u: dict(
                model_mm=float(np.mean([o["model"][-1]["mm"] for o in R[u]])), model_deg=float(np.mean([o["model"][-1]["deg"] for o in R[u]])),
                rzadkie_mm=float(np.mean([o["model"][-1]["rzadkie_mm"] or np.nan for o in R[u]])), rzadkie_deg=float(np.mean([o["model"][-1]["rzadkie_deg"] or np.nan for o in R[u]])),
                srednia_mm=float(np.mean([o["model_srednia"][-1]["mm"] for o in R[u]])), srednia_deg=float(np.mean([o["model_srednia"][-1]["deg"] for o in R[u]])),
                pokrycie=float(np.mean([o["pokrycie"][-1] for o in R[u]])), w_lacie=float(np.mean([o["w_lacie"][-1] for o in R[u]])),
                w_lacie_po_250=float(np.mean([o["w_lacie"][o["pchniecia"].index(300)] for o in R[u]])),
                zmarnowane={k: float(np.mean([o["zmarnowane"][-1][k] for o in R[u]])) for k in R[u][0]["zmarnowane"][-1]},
                najwiekszy_udzial_rejonu=float(np.mean([max(o["udzial_rejonow"][-1]) / max(1, sum(o["udzial_rejonow"][-1])) for o in R[u]])),
                czas_wyboru_ms_nieporownywalny=float(np.mean([o["czas_wyboru_ms"] for o in R[u]])),  # bieg dzielił procesor z innymi — nie porównywać
                czas_wyboru_ms_osobno=(lambda c: None if c is None else c["czas_wyboru_ms"])(load("czas", b, lata, u, 0)),  # etap „czas”: po biegu, jeden proces naraz
                czas_s=float(np.mean([o["czas_s"] for o in R[u]])),
                koszt_z_gory=R[u][0]["koszt_z_gory"]) for u in R if u not in ("HEUR", "LOS0")}
            for a in ("D", "D0", "LP"):
                if a in R:
                    for k, f in (("model D < L", lambda o: -(o["model"][-1]["mm"] / 15 + o["model"][-1]["deg"] / 15)), ("pokrycie", lambda o: o["pokrycie"][-1]), ("w_lacie", lambda o: o["w_lacie"][-1])):
                        ol.setdefault("testy_poboczne", {})[f"{k.replace('D', a, 1) if k.startswith('model') else k + ' ' + a + ' > L'}"] = sign_flip_p(np.array([f(o) for o in R[a]]) - np.array([f(o) for o in R["L"]]))
        if "lata1" in ob and "lata0" in ob:  # interakcja z łatą szumu
            for a in ("D", "LP", "D0"):
                g1, g0 = ob["lata1"][f"prog{GLOWNY}"], ob["lata0"][f"prog{GLOWNY}"]
                if a in g1 and a in g0:
                    d = (np.array(g1[a]["pole"]) - np.array(g1["L"]["pole"])) - (np.array(g0[a]["pole"]) - np.array(g0["L"]["pole"]))
                    ob[f"interakcja {a}"] = sign_flip_p(d)
        g = ob.get("lata1", {}).get(f"prog{GLOWNY}", {})
        for a in ("D", "LP"):
            if a in g:
                mL, mA, te = g["L"]["mediana"], g[a]["mediana"], g["testy"][f"pole {a} > L"]
                stos = None if mL is None or mA is None else mA / mL
                ob[f"regula {a}"] = dict(stosunek_median=stos, roznica_pola=te["srednia"], p=te["p_jednostronne"],
                                         potwierdza=bool(stos is not None and stos <= 0.8 and te["srednia"] > 0 and te["p_jednostronne"] < pmax),
                                         odrzuca=bool((stos is not None and stos >= 0.9) or te["srednia"] <= 0 or (mA is None and mL is not None)))
    # runda 0 dla E10: najwyższy sukces po ok. 250 pchnięciach (średnia ocen 200 i 300; próg główny; łata włączona; oba ciała);
    # obok, pomocniczo, to samo po ok. 500 pchnięciach (oceny 400, 500, 600)
    po, po500 = {}, {}
    for u in ("L", "D0", "D", "LP"):
        v = [out[b]["lata1"][f"prog{GLOWNY}"][u]["krzywa"][out[b]["lata1"]["pchniecia_ocen"].index(k)]
             for b in BODIES for k in (200, 300, 400, 500, 600) if u in out[b].get("lata1", {}).get(f"prog{GLOWNY}", {})]
        if len(v) == 10:
            v = np.array(v).reshape(2, 5)
            po[u], po500[u] = float(v[:, :2].mean()), float(v[:, 2:].mean())
    if po:
        out["runda0_E10"] = dict(srednie=po, uczen=max(po, key=po.get), srednie_po_500=po500)
    rd = [out[b].get("regula D") for b in BODIES]
    if all(rd):
        w = "POTWIERDZONE" if all(r["potwierdza"] for r in rd) else "ODRZUCONE" if all(r["odrzuca"] for r in rd) else "NIEROZSTRZYGNIĘTE"
        out["werdykt"] = w if etap == "main" else f"pilot — bez werdyktu; z samych stosunków byłoby: {w}"
    (D / f"analysis_{etap}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for b in BODIES:
        for la in ("lata1", "lata0"):
            if la in out[b]:
                for kr in ("15", "5"):
                    t = out[b][la][f"prog{kr}"]
                    print(b, la, f"próg {kr}:", " | ".join(f"{u}: do kryt. {v.get('mediana')} pole {v['pole_srednie']:.3f} koniec {v['sukces_koncowy']:.2f}" if "pole" in v else f"{u}: {v['sukces']:.2f}" for u, v in t.items() if u != "testy"))
        for k in ("regula D", "regula LP", "interakcja D"):
            if k in out[b]:
                print(b, k, {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in out[b][k].items() if kk not in ("metoda", "n_par", "p_minimalne_osiagalne", "p_dwustronne")})
    print(out.get("werdykt"))
    print("runda 0 dla E10:", out.get("runda0_E10"))


if __name__ == "__main__":
    wybor() if sys.argv[1] == "wybor" else analiza(sys.argv[1])
