"""E2, ciało C2: SO-ARM100 w MuJoCo (TYLKO symulacja) — położenie pętli PD względem opóźnienia, bez uczenia.

Ta sama postać regulatora: u = K_P (q* − q) − K_D q̇ + g(q*) (g: grawitacja z prawdziwego modelu, moment znormalizowany 3,5 N·m).
  PD_za    — So100Torque z opóźnieniem napędu d; regulator liczy na obserwacji z chwili t, moment przykładany po d krokach.
  PD_przed — So100Torque bez opóźnienia napędu; nastawa q* dociera po d krokach, PD liczy co krok na świeżej obserwacji
             (zanim dotrze pierwsza nastawa: moment 0, jak w PD_za).
  SERWO    — So100 (serwo pozycyjne z modelu menagerie, pętla w serwie przed opóźnieniem), komenda = cel (u = 0).
PD_przed i PD_za strojone OSOBNO siatką domkniętą przy d = 5 na zadaniach strojenia (ziarno 555); ocena zerowego strzału
dla d ∈ DELAYS. Pilot: zadania z ziarna 9999, szum z ziarna 4242 → logs/E2/so100.json. Bieg główny (`main`, po
prerejestracji): te same wzmocnienia, 12 nowych zestawów (zadania z ziarna 20000 + s, szum z ziarna 30000 + s)
→ logs/E2/so100_main.json; pary po zestawie.
"""
import json
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.sim.so100 import So100, So100Params, So100Torque

DELAYS = (0, 2, 4, 5, 6, 7, 8, 9)
KP_GRID, KD_GRID = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0], [0.01, 0.02, 0.05, 0.1, 0.2, 0.4]


def ctrl_pd(kp, kd, g, wait=0):
    t = [0]

    def c(q, dq, qt, buf):
        t[0] += 1
        u = kp * (qt - q) - kd * dq + g
        return u if t[0] > wait else torch.zeros_like(u)

    return c


def J(side, kp, kd, d, q0, qt, g, noise_seed=4242):
    gen = torch.Generator().manual_seed(noise_seed)
    if side == "SERWO":
        return So100(So100Params(delay=d)).rollout(lambda q, dq, t, b: torch.zeros_like(q), q0, qt, gen, hist=1)[0].mean().item()
    if side == "PD_za":
        return So100Torque(So100Params(delay=d)).rollout(ctrl_pd(kp, kd, g), q0, qt, gen)[0].mean().item()
    return So100Torque(So100Params(delay=0)).rollout(ctrl_pd(kp, kd, g, wait=d), q0, qt, gen)[0].mean().item()


def tune(side, q0, qt, g, d=5, max_ext=4):
    kps, kds, cache = list(KP_GRID), list(KD_GRID), {}

    def cost(kp, kd):
        if (kp, kd) not in cache:
            cache[(kp, kd)] = J(side, kp, kd, d, q0, qt, g)
        return cache[(kp, kd)]

    for _ in range(max_ext + 1):
        best = min(((kp, kd) for kp in kps for kd in kds), key=lambda x: cost(*x))
        edge = False
        for gr, v in ((kps, best[0]), (kds, best[1])):
            if v == gr[0]:
                gr.insert(0, gr[0] / 2)
                edge = True
            elif v == gr[-1]:
                gr.append(gr[-1] * 2)
                edge = True
        if not edge:
            break
    return best, cost(*best), edge, {f"{k[0]},{k[1]}": round(v, 5) for k, v in cache.items()}


def main_run():
    t0, pilot = time.perf_counter(), json.load(open(ROOT / "logs" / "E2" / "so100.json"))
    base, out = So100Torque(), {"strojenie": {k: {x: v[x] for x in ("kp", "kd")} for k, v in pilot["strojenie"].items()}, "J": {}}
    for s in range(12):
        q0, qt = base.tasks(30, torch.Generator().manual_seed(20000 + s))
        g = base.gravity_ff(qt)
        out["J"][s] = {side: {str(d): round(J(side, out["strojenie"].get(side, {"kp": 0})["kp"], out["strojenie"].get(side, {"kd": 0})["kd"], d, q0, qt, g, 30000 + s), 5)
                              for d in DELAYS} for side in ("PD_przed", "PD_za", "SERWO")}
        print(s, {k: (v["5"], v["9"]) for k, v in out["J"][s].items()}, f"{time.perf_counter() - t0:.0f}s", flush=True)
    json.dump(out, open(ROOT / "logs" / "E2" / "so100_main.json", "w"), indent=1)


def main():
    t0 = time.perf_counter()
    base = So100Torque()
    q0s, qts = base.tasks(30, torch.Generator().manual_seed(555))
    q0, qt = base.tasks(30, torch.Generator().manual_seed(9999))
    gs, g = base.gravity_ff(qts), base.gravity_ff(qt)
    out = {"strojenie": {}, "J": {}}
    for side in ("PD_przed", "PD_za"):
        (kp, kd), jt, edge, cache = tune(side, q0s, qts, gs)
        out["strojenie"][side] = {"kp": kp, "kd": kd, "J_tuning": round(jt, 5), "krawedz": edge, "siatka": cache}
        print(side, kp, kd, round(jt, 5), "krawędź" if edge else "", f"{time.perf_counter() - t0:.0f}s", flush=True)
    for side in ("PD_przed", "PD_za", "SERWO"):
        s = out["strojenie"].get(side, {"kp": 0, "kd": 0})
        out["J"][side] = {str(d): round(J(side, s["kp"], s["kd"], d, q0, qt, g), 5) for d in DELAYS}
        print(side, out["J"][side], flush=True)
    out["total_s"] = round(time.perf_counter() - t0, 1)
    (ROOT / "logs" / "E2").mkdir(parents=True, exist_ok=True)
    json.dump(out, open(ROOT / "logs" / "E2" / "so100.json", "w"), indent=1)


if __name__ == "__main__":
    main_run() if sys.argv[1:] == ["main"] else main()
