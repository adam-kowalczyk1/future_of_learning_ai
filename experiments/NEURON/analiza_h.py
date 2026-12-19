"""Werdykty H1, H2, H3 według experiments/E28/E28_PREREGISTRATION.md (część H, dopisek 1). → logs/NEURON/analiza_h_{plat}.json
  python analiza_h.py e27|so101 ZIARNA"""
import json
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]; plat = sys.argv[1]; z0, z1 = map(int, sys.argv[2].split("-")); S = range(z0, z1 + 1); rng = np.random.default_rng(0)


def ci(x):
    x = np.asarray(x, float); b = x[rng.integers(len(x), size=(10000, len(x)))].mean(1); return [round(float(x.mean()), 3), *np.round(np.quantile(b, [0.025, 0.975]), 3).tolist()]


def w(pot, odr):
    return "POTWIERDZONE" if pot else "ODRZUCONE" if odr else "NIEROZSTRZYGNIĘTE"


o = {"platforma": plat, "roboty": list(S)}; V = {}
H = {s: json.load(open(R / f"logs/NEURON/h12/{plat}_s{s}.json"))["N"] for s in S}
g = lambda s, N, m, t: H[s][str(N)][m][t]
med = lambda m, t: float(np.median([g(s, 1000, m, t) if m in ("S", "S2", "G") else H[s]["1000"]["E27"][m][t] for s in S]))
o["mediany_1000"] = {m: {t: round(med(m, t), 2) for t in ("T0", "T3")} for m in ("S", "S2", "G", "M1", "M5")}
o["S_pomieszane_T0_mediana"] = float(np.median([H[s]["1000"]["S_pomieszane"]["T0"] for s in S]))
V["H1"] = w(med("S", "T3") > 2 * med("M5", "T3"), med("S", "T3") <= 2 * med("M5", "T3"))
V["H1b"] = w(med("S", "T0") <= 1.5 * med("M5", "T0"), med("S", "T0") > 2 * med("M5", "T0"))
o["H1_kontrola_b_S2_T0_lepsze_o_ponad_10pct"] = bool(med("S2", "T0") < 0.9 * med("S", "T0"))
tr = {N: int(sum(H[s][str(N)]["H2"]["trafiona"] for s in S)) for N in (300, 1000)}; o["H2_trafione"] = tr
o["H2_pomieszane_trafione"] = int(sum(H[s]["1000"]["H2_pomieszane"]["trafiona"] for s in S))
o["H2_zgodna_z_M5"] = int(sum(H[s]["1000"]["E27"]["M5"]["kolejnosc"] is not None and [x for x in H[s]["1000"]["E27"]["M5"]["kolejnosc"] if x != H[s]["1000"]["E27"]["M5"]["kolejnosc"][-1]] == [x for x in H[s]["1000"]["H2"]["kolejnosc"] if x != H[s]["1000"]["H2"]["kolejnosc"][-1]] for s in S))
V["H2"] = w(tr[300] >= 10 and tr[1000] >= 11, tr[1000] <= 8)
chw = int(sum(H[s]["1000"]["H2"]["chwytak_slaby"] for s in S)); o["H2b_chwytak_slaby"] = chw; V["H2b"] = w(chw >= 11, chw <= 9)
d = ci([g(s, 1000, "G", "T3") - H[s]["1000"]["E27"]["M5"]["T3"] for s in S]); czas = float(np.median([g(s, 1000, "G", "czas_s") for s in S]) / np.median([H[s]["1000"]["E27"]["M5"]["czas_s"] for s in S]))
o["H2c_G_minus_M5_T3"] = d; o["H2c_czas_G_do_M5"] = round(czas, 3); V["H2c"] = w(d[1] >= -1 and d[2] <= 1 and czas <= 0.2, d[1] > 1)
f3 = [R / f"logs/NEURON/h3/{plat}_s{s}.json" for s in S]
if all(f.exists() for f in f3):
    Q = [json.load(open(f))["ocena"] for f in f3]
    bl_g = [abs(q["wzmocnienie"]["wzm_lokiec"] - 0.8) / 0.8 for q in Q]; ok_g = sum(b < 0.05 for b in bl_g)
    ok_t1 = sum(all(abs(t - 0.4) < 0.05 for t in q["opoznienie"]["opoz_jedna_f"]) for q in Q); ok_t2 = sum(all(abs(t - 0.4) < 0.05 for t in q["opoznienie"]["opoz_dwie_f"]) for q in Q)
    fa = sum(q["brak_B"]["alarm"] for q in Q); ma = sum(q["masa"]["alarm"] for q in Q); n = len(Q)
    o["H3"] = dict(wzm_blad_wzgl=ci(bl_g), wzm_ok=ok_g, opoz_jedna_f_ok=ok_t1, opoz_dwie_f_ok=ok_t2, falszywe_alarmy=fa, masa_wykryta=ma, n=n,
                   opoz_jedna_f_kanaly=np.round(np.mean([q["opoznienie"]["opoz_jedna_f"] for q in Q], 0), 3).tolist())
    V["H3a"] = w(ok_g >= n - 1, n - ok_g > 2); V["H3b"] = w(ok_t1 >= n - 1, n - ok_t1 > 2); V["H3b′"] = w(ok_t2 >= n - 1, n - ok_t2 > 2)
    V["H3c"] = w(fa <= 1, fa >= 3); V["H3d"] = w(ma >= 8, ma <= 4)
o["werdykty"] = V
(R / f"logs/NEURON/analiza_h_{plat}.json").write_text(json.dumps(o, indent=1, ensure_ascii=False)); print(json.dumps(o, ensure_ascii=False, indent=1))
