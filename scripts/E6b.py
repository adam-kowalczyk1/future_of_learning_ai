"""E6b (TYLKO symulacja): jak uodpornić szybką drogę wzrokową na opóźnienie klatki. Planista zamrożony (PLAN z E6 tego samego
ziarna); uczona tylko szybka droga:
  DWIE_LOS — opóźnienie klatki losowane co krok uczenia z {2, 4, 6, 8} kroków, wejścia jak w E6 (bez mechanizmu);
  DWIE_ZN  — to samo losowanie + wejście: kąty stawów z chwili klatki (względem bieżących) i wiek klatki (badany);
  DWIE_60  — wejścia jak w E6, jedno opóźnienie 6 kroków („znamy kamerę”).
Ocena: E6.eval_set przy opóźnieniu klatki 2, 4, 6, 8 (zerowy strzał); DWIE_ZN także z usuniętym znacznikiem. Próby po zmianie
20 → 60 ms (adapt). Nazwy plików jak w E6 ({tag}_{ciało}_{wariant}_s{ziarno}), żeby wybór lr i długości robił ten sam kod.
Użycie: E6b.py train --body C1 --variant DWIE_ZN --seed 0 --lr 3e-3 --steps 4800 --plan logs/E6/E6_C1_PLAN_s0.pt
        E6b.py adapt --body C1 --variant DWIE_20 --seed 0 --lr 3e-3 | E6b.py wybor lr|kroki"""
import argparse
import importlib.util
import json
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


E6 = _load("E6")
OUT = ROOT / "logs" / "E6b"
LATS = (2, 4, 6, 8)
OKNA = (2, 3, 4, 6, 8)  # liczba klatek do prędkości w klasyce (E6: 4)
VARIANTS = {"DWIE_LOS": (LATS, False), "DWIE_ZN": (LATS, True), "DWIE_60": ((6,), False)}  # wariant → (opóźnienia w treningu, znacznik)
LAT_PO, THR = 6, {"C1": 0.2445, "C2": 0.1838}  # zmiana 20 → 60 ms; próg = 0,80 × J(PLAN przy LAT 6), logs/E6/analysis_kamera.json


class FastZn(nn.Module):
    """Szybka droga ze znacznikiem: wejścia E6.Fast + (kąty stawów z chwili klatki − bieżące) + wiek klatki."""

    def __init__(s, nj, width=32):
        super().__init__()
        s.net = E6.mlp(7 + 5 * nj, width, nj)
        nn.init.zeros_(s.net[-1].weight)
        nn.init.zeros_(s.net[-1].bias)

    def forward(s, k1, k0, f1, f0, q, dq, qr, q_cap, age):
        h = E6.PIX / 2
        return s.net(torch.cat([k1 / h, k0 / h, f1[:, None], f0[:, None], E6.state_in(q, dq), qr - q, 10 * (q_cap - q),
                                torch.full((len(q), 1), age / 10.0)], 1))


class BezZnacznika(nn.Module):
    """Kanał znacznika przecięty (tylko ocena): poza z chwili klatki := bieżąca, wiek klatki := 5 (średnia z treningu)."""

    def __init__(s, fast):
        super().__init__()
        s.inner = fast

    def forward(s, k1, k0, f1, f0, q, dq, qr, q_cap, age):
        return s.inner(k1, k0, f1, f0, q, dq, qr, q, 5.0)


def make(variant, body, seed, plan_file):
    torch.manual_seed(70_000 + 97 * seed + list(VARIANTS).index(variant))
    L = E6.Dwie(body)
    if VARIANTS[variant][1]:
        L.fast, L.znacznik = FastZn(body.nj), True
    L.planner.load_state_dict(torch.load(plan_file))
    return L


def sampler(lats):
    def before(gen):  # opóźnienie klatki na ten krok uczenia
        E6.LAT = lats[int(torch.randint(0, len(lats), (), generator=gen))]
    return before


def at_lat(lat, fn):
    old, E6.LAT = E6.LAT, lat
    try:
        return fn()
    finally:
        E6.LAT = old


def validate(L, body, ex, lats):
    w, tasks = body.world(5, 1.0), (E6.tasks_e6(body, 30, 4321), E6.tasks_e6(body, 30, 4322, kind="static"))
    return round(float(np.mean([at_lat(l, lambda: sum(E6.J_of(L, body, w, t, ex).mean().item() for t in tasks) / 2) for l in lats])), 5)


def adapt(L, body, ex, seed, lr, thr):
    """Zmiana: klatka dociera po 60 ms zamiast 20 (d = 5). Próby: epizody 3 s w prawdziwym świecie przy nowym opóźnieniu; po
    próbach z E6.UPDATES dostrajanie samej szybkiej drogi 200 kroków w modelu z nowym opóźnieniem (C1 symulator, C2 model świata)."""
    E6.LAT = LAT_PO
    world, task = body.world(5, 1.0), E6.tasks_e6(body, 30, 9998)
    gen = torch.Generator().manual_seed(82_000 + 31 * seed)
    curve = [round(E6.J_of(L, body, world, task, ex).mean().item(), 5)]
    for trial in range(1, E6.BUDGET + 1):
        q0, tgt = E6.tasks_e6(body, 1, 92_000 + 97 * seed + trial)
        with torch.no_grad():
            E6.rollout(L, body, body.plant(world, q0), q0, torch.zeros_like(q0), tgt, world.p.T, 5, ex, gen=gen, noise=world.p.noise)
        if trial in E6.UPDATES:
            plant = E6.E5b.WMPlant(body.wm, 5) if body.name == "C2" else world
            E6.train_e6(L, body, [plant], E6.FT_STEPS, lr, gen, ex, p_mov=1.0)
        curve.append(round(E6.J_of(L, body, world, task, ex).mean().item(), 5))
    return {"curve": curve, "proby_do_kryterium": E6.E2.trials_after(curve, thr), "prog": thr}


def klas_str(body, ex):
    """Klasyka dostrojona do opóźnienia klatki: liczba klatek do prędkości wybierana osobno dla każdego opóźnienia na zadaniach
    walidacyjnych (ziarno 4321, obiekt ruchomy, d = 5); ocena na zadaniach miary głównej. Klasyka nie zależy od ziarna."""
    out = {"okno": {}, "walidacja": {}, "oceny": {}}
    for l in LATS:
        v = {n: at_lat(l, lambda: round(E6.J_of(E6.Klas(body, n), body, body.world(5, 1.0), E6.tasks_e6(body, 30, 4321), ex).mean().item(), 5)) for n in OKNA}
        n = min(v, key=v.get)
        out["okno"][f"LAT{l}"], out["walidacja"][f"LAT{l}"] = n, v
        out["oceny"][f"LAT{l}"] = at_lat(l, lambda: E6.eval_set(E6.Klas(body, n), body, ex))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["train", "adapt", "wybor", "klas"])
    ap.add_argument("stage", nargs="?")
    ap.add_argument("--body", default="C1")
    ap.add_argument("--variant", default="DWIE_ZN")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--steps", type=int, default=4800)
    ap.add_argument("--evals", default="")
    ap.add_argument("--tag", default="E6")
    ap.add_argument("--no_eval", action="store_true")
    ap.add_argument("--plan", default=None)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.cmd == "wybor":  # ta sama reguła co w E6 (scripts/E6_wybor.py), inny katalog i rodziny
        W = _load("E6_wybor")
        W.D, W.FAMS = OUT, tuple(VARIANTS)
        return W.main(a.stage)
    torch.set_num_threads(1)
    body, t0 = E6.E5b.body_of(a.body, a.seed), time.perf_counter()
    ex, stem = E6.executor(body), f"{a.tag}_{a.body}_{a.variant}_s{a.seed}"
    if a.cmd == "klas":
        r = klas_str(body, ex)
        json.dump(r | {"body": a.body, "czas_s": round(time.perf_counter() - t0, 1)}, open(OUT / f"klas_str_{a.body}.json", "w"), indent=1)
        return print(a.body, "okno", r["okno"], r["walidacja"], flush=True)
    if a.cmd == "train":
        f = OUT / f"{stem}.json"
        if f.exists():
            return
        lats = VARIANTS[a.variant][0]
        L = make(a.variant, body, a.seed, a.plan or E6.OUT / f"E6_{a.body}_PLAN_s{a.seed}.pt")
        gen, ck, val = torch.Generator().manual_seed(2000 * a.seed + list(VARIANTS).index(a.variant)), OUT / f"ckpt_{stem}.pt", {}
        E6.train_e6(L, body, body.train_plants(a.seed), a.steps, a.lr, gen, ex, ckpt=ck, evals=tuple(int(x) for x in a.evals.split(",") if x),
                    on_eval=lambda: validate(L, body, ex, lats), val=val, before=sampler(lats))
        E6.LAT = 2
        out = {"learner": a.variant, "body": a.body, "seed": a.seed, "lr": a.lr, "steps": a.steps, "lats": list(lats),
               "params_szybka": E6.n_params(L.fast), "J_walidacja_po_krokach": val, "J_walidacja": validate(L, body, ex, lats),
               "koszt_z_gory": {"kroki_treningu": a.steps, "partia": 256, "horyzont": E6.M + 10, "kroki_symulacji": a.steps * 256 * (E6.M + 10),
                                "epizody_eksploracji_prawdziwe": E6.E5b.BodyC2.N_EXPLORE if a.body == "C2" else 0,
                                "uwaga": "doliczyć koszt PLAN tego samego ziarna (Iteracja 99)"}}
        torch.save(L.state_dict(), OUT / f"{stem}.pt")
        if not a.no_eval:
            out["oceny"] = {f"LAT{l}": at_lat(l, lambda: E6.eval_set(L, body, ex)) for l in LATS}
            if VARIANTS[a.variant][1]:
                L.fast = BezZnacznika(L.fast)
                out["oceny_przeciety"] = {f"LAT{l}": at_lat(l, lambda: E6.eval_set(L, body, ex)) for l in LATS}
        out["czas_s"] = round(time.perf_counter() - t0, 1)
        json.dump(out, open(f, "w"), indent=1)
        ck.unlink(missing_ok=True)
        print(stem, out["J_walidacja"], out["czas_s"], flush=True)
        return
    f = OUT / f"adapt_{stem}.json"
    if f.exists():
        return
    if a.variant == "DWIE_20":  # DWIE z Iteracji 99 (uczony przy 20 ms)
        L = E6.make("DWIE", body, a.seed)
        L.load_state_dict(torch.load(E6.OUT / f"E6_{a.body}_DWIE_s{a.seed}.pt"))
    else:
        L = make(a.variant, body, a.seed, a.plan or E6.OUT / f"E6_{a.body}_PLAN_s{a.seed}.pt")
        L.load_state_dict(torch.load(OUT / f"{stem}.pt"))
    r = adapt(L, body, ex, a.seed, a.lr, THR[a.body])
    json.dump({"learner": a.variant, "body": a.body, "seed": a.seed} | r | {"czas_s": round(time.perf_counter() - t0, 1)}, open(f, "w"), indent=1)
    print("adapt", stem, r["proby_do_kryterium"], r["curve"][:3], flush=True)


if __name__ == "__main__":
    main()
