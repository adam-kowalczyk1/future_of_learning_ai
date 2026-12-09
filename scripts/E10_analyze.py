"""E10: analiza pilota / biegu głównego (napisana przed pomiarem).  Użycie: E10_analyze.py pilot | main  →  logs/E10/analysis_<etap>.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.trials import sign_flip_p  # noqa: E402

D = Path("logs/E10")
BODIES, WAR = ("KW", "PR"), ("A", "B", "C", "CLOS", "D", "NEG", "LOS")
# Progi kryteriów (ułamki sukcesu): ustalane w prerejestracji po pilocie, przed biegiem głównym.
PROGI = dict(R1=0.10, R2=0.05, PLATEAU=0.02, A_B=0.10, B_C=0.05, POKRYCIE=0.90, REGRESJA=0.05)
POLA = ("sukces", "sukces_15", "co_najmniej_raz_na_5", "blad_mm", "blad_deg", "latwe", "pokrycie", "rozrzut_phi", "falszywe_sukcesy",
        "sukces_sedziego", "walidacja", "walidacja_prawdziwa", "odleglosc_wag", "pula", "czas_symulacji_s")


def tab(R, pole, kandydat=False):
    """(ziarna × rundy) wartości pola; brak = nan. kandydat=True: wersja wytrenowana w rundzie, także odrzucona przez bramkę."""
    f = lambda x: (x.get("kandydat") or {}).get(pole) if kandydat and x["runda"] > 0 else x.get(pole)
    return np.array([[np.nan if f(x) is None else f(x) for x in o["rundy"]] for o in R], float)


def test(d, prog=0.0, pmax=0.01):
    t = sign_flip_p(np.asarray(d) - prog)
    return dict(srednia=float(np.mean(d)), p=t["p_jednostronne"], spelnione=bool(np.mean(d) >= prog and sign_flip_p(d)["p_jednostronne"] < pmax))


def analiza(etap):
    seeds = (100, 101) if etap == "pilot" else tuple(range(12))
    pmax = 1.01 if etap == "pilot" else 0.01  # w pilocie (2 ziarna) p < 0,01 jest nieosiągalne — tylko wielkości
    out = dict(etap=etap, ziarna=list(seeds), progi=PROGI)
    for b in BODIES:
        R = {v: [json.loads(f.read_text()) for s in seeds if (f := D / f"{etap}_{b}_{v}_s{s}.json").exists()] for v in WAR + ("HEUR",)}
        R = {v: x for v, x in R.items() if len(x) == len(seeds)}
        if "A" not in R:
            continue
        ob = out[b] = dict(uczen0=R["A"][0]["uczen0"], tabela={}, kandydaci={}, przyjete={}, alarmy={}, zatrzymane={})
        S = {v: tab(R[v], "sukces") for v in R if v != "HEUR"}
        for v in S:
            ob["tabela"][v] = {pole: np.nanmean(tab(R[v], pole), 0).round(4).tolist() for pole in POLA}
            ob["kandydaci"][v] = np.nanmean(tab(R[v], "sukces", True), 0).round(4).tolist()  # co by było bez bramki
            ob["przyjete"][v] = np.mean([[x["przyjeta"] for x in o["rundy"]] for o in R[v]], 0).round(3).tolist()
            ob["alarmy"][v] = [sorted({a for o in R[v] for a in o["rundy"][r].get("alarmy", [])}) for r in range(S[v].shape[1])]
            ob["zatrzymane"][v] = int(sum(o["zatrzymana"] is not None for o in R[v]))
        if "HEUR" in R:
            ob["HEUR"] = float(np.mean([o["sukces"] for o in R["HEUR"]]))
        A, t = S["A"], {}
        pok, lat = tab(R["A"], "pokrycie"), tab(R["A"], "latwe")
        t["R1: A1 − A0 ≥ próg"] = test(A[:, 1] - A[:, 0], PROGI["R1"], pmax)
        t["R2: A2 − A1 ≥ próg"] = test(A[:, 2] - A[:, 1], PROGI["R2"], pmax)
        t["R3: A3 − A2"] = test(A[:, 3] - A[:, 2], 0.0, pmax)
        t["A3 − A0"] = test(A[:, 3] - A[:, 0], 0.0, pmax)
        ob["pokrycie_R2_do_R1"] = float(np.mean(pok[:, 2]) / np.mean(pok[:, 1]))
        ob["regresja_latwe"] = [float(np.nanmean(lat[:, 0] - lat[:, r])) for r in (1, 2, 3)]  # spadek na łatwych celach wobec rundy 0
        for r in (1, 2, 3):
            for v, prog in (("D", 0), ("LOS", 0), ("NEG", 0), ("B", PROGI["A_B"] if r == 3 else 0)):
                if v in S:
                    t[f"A{r} − {v}{r}"] = test(A[:, r] - S[v][:, r], prog, pmax)
            if "B" in S and "C" in S:
                t[f"B{r} − C{r}"] = test(S["B"][:, r] - S["C"][:, r], PROGI["B_C"] if r == 3 else 0, pmax)
            if "C" in S and "CLOS" in S:
                t[f"CLOS{r} − C{r}"] = test(S["CLOS"][:, r] - S["C"][:, r], 0, pmax)
        if "B" in S and "C" in S:
            t["(B3 − C3) − (B1 − C1)"] = test((S["B"][:, 3] - S["C"][:, 3]) - (S["B"][:, 1] - S["C"][:, 1]), 0, pmax)
        if "NEG" in S:
            t["NEG3 − NEG0 (ma nie być zysku)"] = test(S["NEG"][:, 3] - S["NEG"][:, 0], 0, pmax)
            t["NEG: kandydat R1 − runda 0 (bez bramki)"] = test(tab(R["NEG"], "sukces", True)[:, 1] - S["NEG"][:, 0], 0, pmax)
        if "HEUR" in R:
            t["A3 − HEUR"] = test(A[:, 3] - np.array([o["sukces"] for o in R["HEUR"]]), 0, pmax)
        ob["testy"] = t
        zysk = [float(np.mean(A[:, r] - A[:, r - 1])) for r in (1, 2, 3)]
        ob["zysk_A_na_runde"] = zysk
        ob["petla_staje_po_rundzie"] = next((r for r, z in enumerate(zysk) if z < PROGI["PLATEAU"]), 3)  # 0 = nie ruszyła; 3 = rosła do końca
        r1 = t["R1: A1 − A0 ≥ próg"]["spelnione"] and t.get("A1 − D1", {}).get("srednia", -1) > 0
        r2 = t["R2: A2 − A1 ≥ próg"]["spelnione"] and ob["pokrycie_R2_do_R1"] >= PROGI["POKRYCIE"] and ob["regresja_latwe"][1] <= PROGI["REGRESJA"]
        r3 = t["R3: A3 − A2"]["srednia"] >= 0
        bije_d = t.get("A3 − D3", {}).get("spelnione", False)
        nie_bije = t.get("A3 − D3", {}).get("srednia", 1) <= 0 and t.get("A3 − LOS3", {}).get("srednia", 1) <= 0
        ob["kryteria"] = dict(R1=bool(r1), R2=bool(r2), R3=bool(r3), A_bije_D_w_R3=bool(bije_d),
                              potwierdza=bool(r1 and r2 and r3 and bije_d), odrzuca=bool(ob["petla_staje_po_rundzie"] <= 1 or nie_bije))
    kr = [out[b]["kryteria"] for b in BODIES if b in out]
    if len(kr) == len(BODIES):
        w = "POTWIERDZONE" if all(k["potwierdza"] for k in kr) else "ODRZUCONE" if all(k["odrzuca"] for k in kr) else "NIEROZSTRZYGNIĘTE"
        out["werdykt"] = w if etap == "main" else f"pilot — bez werdyktu; z samych wielkości byłoby: {w}"
    (D / f"analysis_{etap}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for b in BODIES:
        if b not in out:
            continue
        ob = out[b]
        print(b, "runda 0 =", ob["uczen0"], "| HEUR", ob.get("HEUR"))
        for v, tb in ob["tabela"].items():
            print(f"  {v:5s} sukces {tb['sukces']} | bez bramki {ob['kandydaci'][v]} | przyjęte {ob['przyjete'][v]} | pokrycie {tb['pokrycie'][1:]} | łatwe {tb['latwe']} | fałszywe {tb['falszywe_sukcesy'][1:]} | zatrzymane {ob['zatrzymane'][v]}")
        for k, v in ob["testy"].items():
            print(f"  {k}: {v['srednia']:+.3f} p={v['p']:.4f} {'TAK' if v['spelnione'] else 'nie'}")
        print("  zysk A na rundę", np.round(ob["zysk_A_na_runde"], 3).tolist(), "| staje po rundzie", ob["petla_staje_po_rundzie"], "| pokrycie R2/R1", round(ob["pokrycie_R2_do_R1"], 3), "| regresja", np.round(ob["regresja_latwe"], 3).tolist(), "|", ob["kryteria"])
    print(out.get("werdykt"))


if __name__ == "__main__":
    analiza(sys.argv[1])
