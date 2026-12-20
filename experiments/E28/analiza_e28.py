"""Werdykty E28-A (H6a–H6d, z bramką pomiaru W-A1–W-A4, dopiski 2–2c) i E28-B (E1–E5, dopiski 2–3). Liczby tylko z plików logs/E28/e28a, logs/E28/e28b.
  python analiza_e28.py a|b"""
import json
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
ROBOTY = range(200, 212)


def med(x):
    return float(np.median(x)) if len(x) else float("nan")


def boot(d, n=10000, seed=0):
    r = np.random.default_rng(seed); d = np.asarray(d); m = np.median(d[r.integers(len(d), size=(n, len(d)))], 1); return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def e28a():
    K = R / "logs/E28/e28a"; wyn = {}
    syn = json.load(open(K / "syntetyczna.json")); wa4 = all(syn[k]["w_kwadracie"] >= 0.5 and syn[k]["poza"] <= 0.1 for k in ("k_faza", "k_przeplyw")) and syn["k_faza_pomieszane"]["w_kwadracie"] <= 0.1
    for war in ("komenda", "enkoder"):
        O = [json.load(open(f)) for s in ROBOTY if (f := K / f"s{s}_{war}.json").exists()]; ok = [o for o in O if o["walidacja"]["pomiar_dziala"]]
        g = lambda mapa, kl: [o["wyniki"][mapa].get(kl, np.nan) for o in ok]
        X = dict(IoU_K=med(g("K", "IoU_ramie")), IoU_K_przeplyw=med(g("K_przeplyw", "IoU_ramie")), IoU_K_pomieszane=med(g("K_pomieszane", "IoU_ramie")), klocek_poza_K=med(g("K", "klocek_poza_mapa")),
                 cien_w_K=med(g("K", "cien_ramienia_w_mapie")), cien_w_B=med(g("B", "cien_ramienia_w_mapie")), IoU_B=med(g("B", "IoU_ramie")), wiatrak_w_K=med(g("K", "wiatrak_w_mapie")), wiatrak_w_B=med(g("B", "wiatrak_w_mapie")),
                 odbicie_w_K=med(g("K", "odbicie_ramienia_w_mapie")), odbicie_w_B=med(g("B", "odbicie_ramienia_w_mapie")), trzymany_w_K=med(g("K", "trzymany_w_mapie")), trzymany_w_B=med(g("B", "trzymany_w_mapie")),
                 cien_w_K_przeplyw=med(g("K_przeplyw", "cien_ramienia_w_mapie")))
        nie_dziala = [dict(seed=o["seed"], **{k: v for k, v in o["walidacja"].items() if k.startswith("W_")}) for o in O if not o["walidacja"]["pomiar_dziala"]]
        brama = wa4 and len(O) == 12 and len(nie_dziala) <= 4
        v = lambda tak, nie: "NIEROZSTRZYGNIĘTE (pomiar nie działa)" if not brama else "POTWIERDZONE" if tak else "ODRZUCONE" if nie else "NIEROZSTRZYGNIĘTE"
        W = {"H6a": v(X["IoU_K"] >= 0.7, X["IoU_K"] < 0.5), "H6a-k1": v(X["IoU_K_pomieszane"] <= 0.2, X["IoU_K_pomieszane"] > 0.35), "H6a-k2": v(X["klocek_poza_K"] >= 0.9, X["klocek_poza_K"] < 0.75),
             "H6b": v(X["cien_w_K"] >= 0.5, X["cien_w_K"] < 0.2), "H6c": v(X["cien_w_B"] <= 0.2 and X["IoU_B"] >= 0.6, X["cien_w_B"] > 0.5 or X["IoU_B"] < 0.4)}
        if war == "komenda":
            W["H6d"] = v(X["wiatrak_w_B"] <= 0.2 and X["wiatrak_w_K"] >= 0.5, X["wiatrak_w_B"] > 0.5)
        W["faza_nic_ponad_przeplyw"] = bool(X["IoU_K_przeplyw"] >= X["IoU_K"] - 0.05)
        pk = {m: {k: int(sum(o["punkty_ucznia"][m][k] for o in O)) for k in O[0]["punkty_ucznia"][m]} for m in O[0]["punkty_ucznia"]} if O else {}
        wyn[war] = dict(roboty=len(O), pomiar_nie_dziala=nie_dziala, W_A4=wa4, mediany=X, werdykty=W, punkty_ucznia_suma=pk)
    return wyn


def e28b(N=1000):
    K = R / "logs/E28/e28b"; O = [json.load(open(f)) for s in ROBOTY if (f := K / f"s{s}_n{N}.json").exists()]
    m = lambda o, w, t: o["wyniki"][w][t]["srednia"]; uc = list(O[0]["wyniki"]) if O else []
    tab = {w: {t: med([m(o, w, t) for o in O]) for t in ("T0", "T1", "T2", "T3")} for w in uc}
    d = [m(o, "W5", "T3") - m(o, "W1", "T3") for o in O if "W5" in o["wyniki"]]; ci = boot(d) if d else [np.nan] * 2
    jest5 = O and "W5" in O[0]["wyniki"]; d = d if jest5 else []; ci = ci if jest5 else [np.nan] * 2
    kol = sum(o["info"]["W5"]["kolejnosc"] == o["kolejnosc_prawdziwa"] for o in O) if jest5 else None; kol_z = sum(o["info"]["zagniezdzenie"]["trafiona"] for o in O)
    r3 = med([m(o, "W5", "T3") / m(o, "W5", "T0") for o in O]) if jest5 else None; r4 = med([m(o, "W1", "T3") / m(o, "W1", "T0") for o in O])
    W = {"E1": "POTWIERDZONE" if ci[1] < 0 else "ODRZUCONE" if ci[0] > 0 else "NIEROZSTRZYGNIĘTE", "E2": "POTWIERDZONE" if (kol or 0) >= 9 else "ODRZUCONE" if (kol or 0) <= 6 else "NIEROZSTRZYGNIĘTE",
         "E3": "POTWIERDZONE" if (r3 or 99) <= 3 else "ODRZUCONE" if (r3 or 0) > 6 else "NIEROZSTRZYGNIĘTE", "E4": "POTWIERDZONE" if r4 > 3 else "ODRZUCONE" if r4 < 1.5 else "NIEROZSTRZYGNIĘTE",
         "E5": "NIEROZSTRZYGNIĘTE (nie do wykonania w zarejestrowanej postaci: reguła H2 wymaga wektorów 3D, tory obrazu są 2D)"}
    if "W5" not in uc:  # dopisek 3: W5 nie przeszedł sprawdzenia na danych syntetycznych
        for e in ("E1", "E2", "E3"):
            W[e] = "NIEROZSTRZYGNIĘTE (implementacja W5 nie przeszła sprawdzenia na danych syntetycznych, dopisek 3)"
    kz = sum(o["info"]["zagniezdzenie"]["trafiona"] for o in O); W["E2z"] = "POTWIERDZONE" if kz >= 9 else "ODRZUCONE" if kz <= 6 else "NIEROZSTRZYGNIĘTE"
    kat = {}
    for o in O:
        for q in o["kategorie_punktow"].values():
            for k, v in q.items():
                kat[k] = kat.get(k, 0) + v
    spr = dict(polecenia_w_dziurze=sum(o["dzieciinstwo"]["polecenia_w_dziurze"] for o in O), max_kanalow_naraz=max((o["dzieciinstwo"]["max_kanalow_naraz"] for o in O), default=None))
    return dict(N=N, roboty=len(O), mediany_px=tab, W5_minus_W1_T3=dict(mediana=med(d), ci95=ci), kolejnosc_W5=kol, kolejnosc_zagniezdzenie=kol_z, W5_T3_do_T0=r3, W1_T3_do_T0=r4, werdykty=W,
                kategorie_punktow_ucznia=kat, sprawdzenie_dzieciinstwa=spr)


def e28a_stop():
    """Reguła stopu z dopisku 2c: pilotaż 4 (198, 199) musi przejść W-A1–W-A3 na obu robotach, inaczej bez biegu głównego i H6a–H6d NIEROZSTRZYGNIĘTE."""
    K = R / "logs/E28/e28a/pilot4"; O = {f.stem: json.load(open(f)) for f in sorted(K.glob("s19*.json"))}
    przeszly = {k: o["walidacja"]["pomiar_dziala"] for k, o in O.items()}
    W = {h: "NIEROZSTRZYGNIĘTE (pomiar nie działa: reguła stopu z dopisku 2c)" for h in ("H6a", "H6a-k1", "H6a-k2", "H6b", "H6c", "H6d")} if not all(przeszly.values()) else None
    opis = {k: dict(walidacja={q: v for q, v in o["walidacja"].items() if q != "px"}, px=o["walidacja"]["px"], mapy={m: {q: round(v, 3) for q, v in d.items() if not q.endswith("_px")} for m, d in o["wyniki"].items()},
                    punkty_ucznia=o["punkty_ucznia"]) for k, o in O.items()}
    return dict(pilotaz4_przeszedl=przeszly, bieg_glowny=W is None, werdykty=W, opisowo_pilotaz4=opis)


if __name__ == "__main__":
    co = sys.argv[1]
    w = e28a() if co == "a" else e28a_stop() if co == "a_stop" else dict(n300=e28b(300), n1000=e28b(1000))
    f = R / f"logs/E28/analiza_e28{co}.json"; f.write_text(json.dumps(w, ensure_ascii=False, indent=1)); print(json.dumps(w, ensure_ascii=False, indent=1))
