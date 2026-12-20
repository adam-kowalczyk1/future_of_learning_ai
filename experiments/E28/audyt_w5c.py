"""Audyt W5c (tylko odczyt zapisanych plików, bez trenowania): czy W5c i MLP są oceniane na tych samych punktach, ile punktów W5c zatrzymuje,
gdzie myli się najbardziej, czy ogniskowa i kolejność są wyuczone. Prawda (człony, ogniskowa sceny) wyłącznie do oceny.
  python audyt_w5c.py   → logs/E28/w5c/audyt.json"""
import json
import pickle
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w5c import czlon_prawdziwy  # noqa: E402

R = Path(__file__).resolve().parents[2]; K = R / "logs/E28/w5c"; N = 1000; NS = N // 5
F_PRAWDA = 0.5 * 480 / np.tan(np.radians(60) / 2)  # kamera „front”: fovy 60° (so101_tabletop.xml), obraz 480 px wysokości — tylko do oceny
UCZ = ("W0", "W1", "W5c")


def robot(s):
    o = json.load(open(K / f"s{s}_n{N}.json")); P = np.load(K / f"s{s}_n{N}_przewidywania.npz"); T = pickle.load(open(K / f"egzamin_s{s}.pkl", "rb")); Z = np.load(K / f"dane_s{s}.npz")
    w = dict(seed=s)
    # 1. te same punkty egzaminu dla wszystkich uczniów, żaden nie odrzucony
    w["punkty_egzaminu"] = {t: dict(n=len(T[t]["u0"]), prawda_zgodna=bool(np.array_equal(P[f"prawda_{t}"], T[t]["u1"])),
                                    przewidywania_n={u: int(len(P[f"{u}_{t}"])) for u in o["wyniki"]}, brakujace={u: int(np.isnan(P[f"{u}_{t}"]).any(1).sum()) for u in o["wyniki"]},
                                    W5c_rowne_startowi=int((np.abs(P[f"W5c_{t}"] - T[t]["u0"]).max(1) < 1e-6).sum())) for t in ("T0", "T1", "T2", "T3")}
    # 2. błąd na punkt: odsetek dobrze przewidzianych, para W5c–W1, podział na prawdziwe człony i na wielkość ruchu
    e = {t: {u: np.linalg.norm(P[f"{u}_{t}"] - T[t]["u1"], axis=1) for u in UCZ} for t in ("T0", "T3")}
    w["odsetek_ponizej"] = {t: {u: {f"{p}px": float((e[t][u] < p).mean()) for p in (5, 10, 20)} for u in UCZ} for t in e}
    w["W5c_lepszy_od_W1_punkty"] = {t: float((e[t]["W5c"] < e[t]["W1"]).mean()) for t in e}
    kt = {t: czlon_prawdziwy(T[t]["czlon"]) for t in e}
    w["wg_czlonu_T3"] = {int(k): dict(n=int((kt["T3"] == k).sum()), **{u: float(e["T3"][u][kt["T3"] == k].mean()) for u in UCZ}) for k in np.unique(kt["T3"])}
    q = np.quantile(e["T3"]["W0"], [0.5, 0.75]); maly, duzy = e["T3"]["W0"] < q[0], e["T3"]["W0"] >= q[1]
    w["wg_ruchu_T3"] = dict(mniejsza_polowa={u: float(e["T3"][u][maly].mean()) for u in UCZ}, najwieksza_cwiartka={u: float(e["T3"][u][duzy].mean()) for u in UCZ})
    # 2b. punkty „trudne do śledzenia”: tam, gdzie uczeń nie wybrałby narożnika (odpowiedź Shi–Tomasi < 1% maksimum obrazu, jak w goodFeaturesToTrack);
    # tylko stany z zapisanym obrazem (pierwsze 6 w każdym teście)
    tr = {u: [] for u in UCZ}; ln = {u: [] for u in UCZ}
    for t in ("T0", "T3"):
        for st in range(len(T[t]["I0"])):
            g = cv2.cvtColor(T[t]["I0"][st], cv2.COLOR_RGB2GRAY); q = cv2.cornerMinEigenVal(g, 3); j = np.flatnonzero(T[t]["stan"] == st)
            gl = q[T[t]["u0"][j, 1].astype(int), T[t]["u0"][j, 0].astype(int)] < 0.01 * q.max()
            for u in UCZ:
                tr[u] += list(e[t][u][j[gl]]); ln[u] += list(e[t][u][j[~gl]])
    w["tekstura_T0_T3"] = dict(gladkie=dict(n=len(tr["W0"]), **{u: tr[u] for u in UCZ}), z_naroznikiem=dict(n=len(ln["W0"]), **{u: ln[u] for u in UCZ}))
    # 3. lejek punktów ucznia (N = 1000 → pierwsze 200 odcinków)
    U, LP = Z["U"][:NS], Z["LP"][:NS]; nar = ~np.isnan(U[:, :, 0, 0]); cal = nar & ~np.isnan(U[:, :, -1, 0]); lam = nar & (LP < 1.0)
    i5 = o["info"]["W5c"]; nn = int(nar.sum())
    w["lejek"] = dict(narozniki=nn, sledzone_caly_odcinek=int(cal.sum()), po_tescie_lampy=int(lam.sum()), sledzone_i_po_lampie=int((cal & lam).sum()), poruszone_po_lampie=i5["tory_poruszone"],
                      do_dopasowania_lancucha=i5["tory_do_dopasowania"], w_modelu_ciala=i5["w_modelu"])
    w["lejek_proc"] = {k: round(100 * v / nn, 1) for k, v in w["lejek"].items()}
    # 4. czego uczeń się nauczył: ogniskowa, kolejność
    w["ogniskowa"] = dict(start=640.0, wyuczona=i5.get("ogniskowa"), prawdziwa_tylko_do_oceny=float(F_PRAWDA))
    w["kolejnosc"] = dict(ucznia=o["info"]["zagniezdzenie"]["kolejnosc"], prawdziwa=o["kolejnosc_prawdziwa"], trafiona=o["info"]["zagniezdzenie"]["trafiona"])
    return w


if __name__ == "__main__":
    W = [robot(s) for s in range(212, 224) if (K / f"s{s}_n{N}.json").exists()]
    med = lambda f: float(np.median([f(w) for w in W]))
    sum_ = dict(roboty=[w["seed"] for w in W],
                te_same_punkty=all(all(p["prawda_zgodna"] and len(set(p["przewidywania_n"].values())) == 1 and p["n"] == 300 and not any(p["brakujace"].values())
                                       for p in w["punkty_egzaminu"].values()) for w in W),
                W5c_przewidywania_rowne_startowi=sum(p["W5c_rowne_startowi"] for w in W for p in w["punkty_egzaminu"].values()),
                odsetek_ponizej_mediana={t: {u: {p: med(lambda w: w["odsetek_ponizej"][t][u][p]) for p in ("5px", "10px", "20px")} for u in UCZ} for t in ("T0", "T3")},
                W5c_lepszy_od_W1_punkty_mediana={t: med(lambda w: w["W5c_lepszy_od_W1_punkty"][t]) for t in ("T0", "T3")},
                wg_czlonu_T3_mediana={k: {u: med(lambda w: w["wg_czlonu_T3"].get(k, {}).get(u, np.nan)) for u in UCZ} for k in sorted({k for w in W for k in w["wg_czlonu_T3"]})},
                wg_ruchu_T3_mediana={g: {u: med(lambda w: w["wg_ruchu_T3"][g][u]) for u in UCZ} for g in ("mniejsza_polowa", "najwieksza_cwiartka")},
                tekstura_srednie_px={g: dict(n=sum(w["tekstura_T0_T3"][g]["n"] for w in W), **{u: float(np.mean(sum((w["tekstura_T0_T3"][g][u] for w in W), []))) for u in UCZ})
                                     for g in ("gladkie", "z_naroznikiem")},
                lejek_proc_mediana={k: med(lambda w: w["lejek_proc"][k]) for k in W[0]["lejek_proc"]},
                lejek_proc_zakres={k: [min(w["lejek_proc"][k] for w in W), max(w["lejek_proc"][k] for w in W)] for k in W[0]["lejek_proc"]},
                ogniskowa_wyuczona=[round(w["ogniskowa"]["wyuczona"], 1) for w in W], ogniskowa_prawdziwa=round(float(F_PRAWDA), 1),
                kolejnosc_trafiona=sum(w["kolejnosc"]["trafiona"] for w in W))
    (K / "audyt.json").write_text(json.dumps(dict(podsumowanie=sum_, roboty=W), ensure_ascii=False, indent=1, default=float))
    print(json.dumps(sum_, ensure_ascii=False, indent=1, default=float))
