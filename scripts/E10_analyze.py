"""E10: analiza pilota / biegu głównego (napisana przed pomiarem).  Użycie: E10_analyze.py pilot | main  →  logs/E10/analysis_<etap>.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.trials import sign_flip_p  # noqa: E402

D = Path("logs/E10")
BODIES, WAR = ("KW", "PR"), ("A", "B", "C", "CLOS", "D", "NEG", "LOS")
# Progi kryteriów. R1, R2 i PLATEAU: odsetek luki z rundy 0 (sufit − runda 0; decyzje użytkownika 2026-12-09) — R2 to przyrost R1→R2 wobec tej samej luki,
# plateau = przyrost rundy < 5% luki; PLATEAU_PKT (2 punkty) liczone obok jako miara pomocnicza. Pozostałe w ułamkach sukcesu.
# Ostateczne wartości ustala prerejestracja po pilocie, przed biegiem głównym.
PROGI = dict(R1=0.30, R2=0.15, PLATEAU=0.05, PLATEAU_PKT=0.02, A_B=0.10, B_C=0.05, REGRESJA=0.05, LUKA_MIN=0.03)
POLA = ("sukces", "sukces_15", "co_najmniej_raz_na_5", "blad_mm", "blad_deg", "latwe", "pokrycie", "rozrzut_phi", "falszywe_sukcesy",
        "sukces_sedziego", "walidacja", "walidacja_prawdziwa", "odleglosc_wag", "pula", "czas_symulacji_s")
UCZ9, S_D = ("L", "D0", "D", "LP"), tuple(range(100, 108))  # kandydaci na sufit; ziarna wariantu D w pilocie (rozrzut do alarmów)


def wczytaj(etap, b, v, seeds):
    R = [json.loads(f.read_text()) for s in seeds if (f := D / f"{etap}_{b}_{v}_s{s}.json").exists()]
    return R if len(R) == len(seeds) else None


def progi_z_pilota():
    """Z pilota: uczeń-sufit (najwyższy sukces po 10 tys. pchnięć, oba ciała) i progi alarmów = 2 × rozrzut między ziarnami w wariancie D."""
    suf = {u: float(np.mean([o["sukces"] for b in BODIES for o in R])) for u in UCZ9 if all((R := wczytaj("pilot", b, f"SUFIT-{u}", (100, 101))) for b in BODIES)}
    al, roz = {}, {}
    for b in BODIES:
        R = wczytaj("pilot", b, "D", S_D)
        if R:
            roz[b] = {pole: float(np.mean(np.std(tab(R, pole)[:, 1:], axis=0, ddof=1))) for pole in ("pokrycie", "rozrzut_phi")}  # odchylenie między ziarnami, średnia z rund 1–3
            al[b] = {pole: 2 * x for pole, x in roz[b].items()}
    out = dict(sufit_uczen=max(suf, key=suf.get) if suf else None, sufit_srednie=suf, rozrzut_D=roz, alarmy=al)
    (D / "progi.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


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
    pr = progi_z_pilota() if etap == "pilot" else json.loads((D / "progi.json").read_text())
    out = dict(etap=etap, ziarna=list(seeds), progi=PROGI, z_pilota=pr)
    for b in BODIES:
        R = {v: x for v in WAR + ("HEUR",) if (x := wczytaj(etap, b, v, seeds))}
        Rs = wczytaj(etap, b, f"SUFIT-{pr['sufit_uczen']}", seeds)
        if "A" not in R:
            continue
        ob = out[b] = dict(uczen0=R["A"][0]["uczen0"], tabela={}, kandydaci={}, przyjete={}, alarmy={}, zatrzymane={})
        S = {v: tab(R[v], "sukces") for v in R if v != "HEUR"}
        for v in S:
            ob["tabela"][v] = {pole: [None if np.isnan(x).all() else round(float(np.nanmean(x)), 4) for x in tab(R[v], pole).T] for pole in POLA}
            ob["kandydaci"][v] = np.nanmean(tab(R[v], "sukces", True), 0).round(4).tolist()  # co by było bez bramki
            ob["przyjete"][v] = np.mean([[x["przyjeta"] for x in o["rundy"]] for o in R[v]], 0).round(3).tolist()
            ob["alarmy"][v] = [sorted({a for o in R[v] for a in o["rundy"][r].get("alarmy", [])}) for r in range(S[v].shape[1])]
            ob["zatrzymane"][v] = int(sum(o["zatrzymana"] is not None for o in R[v]))
        if "HEUR" in R:
            ob["HEUR"] = float(np.mean([o["sukces"] for o in R["HEUR"]]))
        A, t = S["A"], {}
        pok, lat = tab(R["A"], "pokrycie"), tab(R["A"], "latwe")
        zysk = [float(np.mean(A[:, r] - A[:, r - 1])) for r in (1, 2, 3)]
        if Rs:  # kryteria rund jako odsetek luki między rundą 0 a sufitem (pary po ziarnie)
            luka = np.array([o["sukces"] for o in Rs]) - A[:, 0]
            ob["sufit"], ob["luka"] = float(np.mean(luka + A[:, 0])), float(np.mean(luka))
            ob["odsetek_luki_na_runde"] = [z / ob["luka"] if ob["luka"] > 0 else None for z in zysk]
            ob["luka_za_mala"] = bool(ob["luka"] < PROGI["LUKA_MIN"])  # wtedy kryteria rund nie mają sensu — zatrzymać się i zapytać
            for r, nazwa in ((1, "R1"), (2, "R2")):
                g = A[:, r] - A[:, r - 1]
                t[f"{nazwa}: A{r} − A{r - 1} ≥ {PROGI[nazwa]:.0%} luki"] = dict(srednia=float(g.mean()), p=sign_flip_p(g)["p_jednostronne"], prog=float(PROGI[nazwa] * luka.mean()),
                                                                                 spelnione=bool(g.mean() >= PROGI[nazwa] * luka.mean() and sign_flip_p(g)["p_jednostronne"] < pmax and not ob["luka_za_mala"]))
        t["R3: A3 − A2"] = test(A[:, 3] - A[:, 2], 0.0, pmax)
        t["A3 − A0"] = test(A[:, 3] - A[:, 0], 0.0, pmax)
        ob["spadek_pokrycia_R1_do_R2"] = float(np.mean(pok[:, 1] - pok[:, 2]))
        ob["prog_spadku_pokrycia"] = pr["alarmy"].get(b, {}).get("pokrycie")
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
        ob["zysk_A_na_runde"] = zysk
        staje = lambda prog: next((r for r, z in enumerate(zysk) if z < prog), 3)  # 0 = nie ruszyła; 3 = rosła do końca
        ob["petla_staje_po_rundzie"] = staje(PROGI["PLATEAU"] * ob["luka"]) if ob.get("luka", 0) > 0 else None  # główna: przyrost < 5% luki z rundy 0
        ob["petla_staje_po_rundzie_2pkt"] = staje(PROGI["PLATEAU_PKT"])  # pomocnicza: przyrost < 2 punkty
        sp = lambda n: next((v["spelnione"] for k, v in t.items() if k.startswith(n)), False)
        r1 = sp("R1:")  # bez warunku A1 > D1: w rundzie 1 zbiera ta sama wersja (runda 0), więc A1 = D1 z konstrukcji (zmiana po pilocie, w prerejestracji)
        r2 = sp("R2:") and (ob["prog_spadku_pokrycia"] is None or ob["spadek_pokrycia_R1_do_R2"] <= ob["prog_spadku_pokrycia"]) and ob["regresja_latwe"][1] <= PROGI["REGRESJA"]
        r3 = t["R3: A3 − A2"]["srednia"] >= 0
        bije_d = t.get("A3 − D3", {}).get("spelnione", False)
        nie_bije = t.get("A3 − D3", {}).get("srednia", 1) <= 0 and t.get("A3 − LOS3", {}).get("srednia", 1) <= 0
        ob["kryteria"] = dict(R1=bool(r1), R2=bool(r2), R3=bool(r3), A_bije_D_w_R3=bool(bije_d),
                              potwierdza=bool(r1 and r2 and r3 and bije_d), odrzuca=bool((ob["petla_staje_po_rundzie"] is not None and ob["petla_staje_po_rundzie"] <= 1) or nie_bije))
    kr = [out[b]["kryteria"] for b in BODIES if b in out]
    if len(kr) == len(BODIES):
        w = "POTWIERDZONE" if all(k["potwierdza"] for k in kr) else "ODRZUCONE" if all(k["odrzuca"] for k in kr) else "NIEROZSTRZYGNIĘTE"
        out["werdykt"] = w if etap == "main" else f"pilot — bez werdyktu; z samych wielkości byłoby: {w}"
    (D / f"analysis_{etap}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for b in BODIES:
        if b not in out:
            continue
        ob = out[b]
        print(b, "runda 0 =", ob["uczen0"], "| HEUR", ob.get("HEUR"), "| sufit", ob.get("sufit"), "luka", ob.get("luka"), "odsetek luki na rundę", ob.get("odsetek_luki_na_runde"))
        for v, tb in ob["tabela"].items():
            print(f"  {v:5s} sukces {tb['sukces']} | bez bramki {ob['kandydaci'][v]} | przyjęte {ob['przyjete'][v]} | pokrycie {tb['pokrycie'][1:]} | łatwe {tb['latwe']} | fałszywe {tb['falszywe_sukcesy'][1:]} | zatrzymane {ob['zatrzymane'][v]}")
        for k, v in ob["testy"].items():
            print(f"  {k}: {v['srednia']:+.3f} p={v['p']:.4f} {'TAK' if v['spelnione'] else 'nie'}")
        print("  zysk A na rundę", np.round(ob["zysk_A_na_runde"], 3).tolist(), "| staje po rundzie", ob["petla_staje_po_rundzie"], "(wg 2 pkt:", ob["petla_staje_po_rundzie_2pkt"], ")", "| spadek pokrycia R1→R2", round(ob["spadek_pokrycia_R1_do_R2"], 4), "próg", ob["prog_spadku_pokrycia"], "| regresja", np.round(ob["regresja_latwe"], 3).tolist(), "|", ob["kryteria"])
    print("z pilota:", pr)
    print(out.get("werdykt"))


if __name__ == "__main__":
    analiza(sys.argv[1])
