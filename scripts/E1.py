"""E1 — czy wiedza o ciele zdobyta BEZ zadania skraca powrót do sprawności po nieprzewidzianej usterce na NOWYM zadaniu?
TYLKO symulacja, ramię 2-członowe sterowane momentem (C1), opóźnienie 5 kroków. Plan: plans/E1.json.

Usterki (nieznane uczniom, w podklasie FaultArm; domyślne ścieżki src/ bez zmian): U1 moment stawu 1 × 0,5;
U2 staw 2 zablokowany; U6 martwa strefa momentu 0,15 N·m w obu stawach (struktury nie ma we wzorze identyfikacji).
Zadanie po usterce (B, nieobecne w gaworzeniu): śledzenie celu ruchomego; ocena na scripts/E2.py: moving_tasks().
Uczniowie: L0 od zera; L2 model ciała z gaworzenia; L3 jak L2 + cele prób po niezgodzie zespołu; L4 identyfikacja
najmniejszymi kwadratami + PD z kompensacją i predyktorem; L2pom model z gaworzenia o pomieszanych wejściach;
L2init model z gaworzenia użyty tylko do wstępnego treningu polityki (po usterce model od nowa, jak L0 — teza B7).

  E1.py ref                          → logs/E1/ref.json (wyrocznia: polityka uczona przez prawdziwy symulator z usterką)
  E1.py run --learner L2 --fault U1 --seed 0 → logs/E1/<uczeń>_<usterka>_s<ziarno>.json
"""
import argparse
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.learning.sysid import identify
from src.learning.world_model import feat_m, fit_model, mlp, to_data
from src.sim.arm import HI, LO, Arm, tasks

spec = importlib.util.spec_from_file_location("E2", ROOT / "scripts" / "E2.py")
E2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E2)

HIST, UMAX, DB, K_ENS = E2.HIST, E2.UMAX, 0.15, 3
FAULTS = ("U1", "U2", "U6")
LEARNERS = ("L0", "L2", "L3", "L4", "L2pom", "L2init", "L4p", "L4v")  # dokładka, Iteracja 96: L4v = L4 + cel przesunięty; L4p = L4v + poprawna budowa usterek
BUDGET, SUSTAIN, UPDATES, TOL = 20, 3, (1, 2, 4, 8, 16), 0.25
BABBLE_EPS, FIT_STEPS, POL_STEPS, POL_STEPS0, LR = 50, 800, 150, 300, 3e-3
OUT = ROOT / "logs" / "E1"


class FaultArm(Arm):
    """Ramię z usterką; accel() wołane przez wszystkie pętle symulacji (Arm.rollout, E2.run, rollout niżej)."""

    def __init__(s, fault=None, p=None):
        super().__init__(p)
        s.fault = fault

    def accel(s, q, dq, u):
        if s.fault == "U1":
            u = u * torch.tensor([0.5, 1.0])
        elif s.fault == "U6":
            u = torch.sign(u) * (u.abs() - DB).clamp(min=0)
        if s.fault != "U2":
            return super().accel(q, dq, u)
        p = s.p  # staw 2 zablokowany: ramię jak jedna bryła wokół stawu 1, prędkość stawu 2 gaszona w jednym podkroku
        m11 = s.A + 2 * s.B * torch.cos(q[:, 1])
        r1 = u[:, 0] - s.gravity(q)[:, 0] - p.bv * dq[:, 0] - p.tc * torch.tanh(dq[:, 0] / 0.05)
        return torch.stack([r1 / m11, -dq[:, 1] / (p.dt / p.sub)], 1)


class ActArm(FaultArm):
    """Model klasyki L4p: nominalne ciało sztywne (znane z konstrukcji) + zidentyfikowany napęd każdego stawu:
    wzmocnienie k, martwa strefa dz, staw 2 zablokowany (ta sama budowa co usterki U1, U6, U2)."""

    def __init__(s, k=(1.0, 1.0), dz=(0.0, 0.0), locked=False):
        super().__init__("U2" if locked else None)
        s.k, s.dz, s.locked = torch.tensor(k), torch.tensor(dz), locked

    def accel(s, q, dq, u):
        return super().accel(q, dq, torch.sign(u) * (u.abs() - s.dz).clamp(min=0) * s.k)

    def inverse(s, tau):
        """Polecenie, które daje moment tau: odwrotność martwej strefy i wzmocnienia; zablokowany staw 2 → 0."""
        u = torch.sign(tau) * (tau.abs() / s.k + s.dz)
        return u * torch.tensor([1.0, 0.0]) if s.locked else u


class ClassicV(E2.Classic):
    """L4 z celem przesuniętym na chwilę przyłożenia (q* + dq*·d·dt, d = opóźnienie modelu): polecenie działa po d krokach."""

    def plan(s, q, dq, qt, dqt, hist):
        return super().plan(q, dq, qt + dqt * s.model.p.delay * s.model.p.dt, dqt, hist)


class ClassicPlus(E2.Classic):
    """L4 (PD + kompensacja grawitacji + predyktor Smitha za opóźnieniem) z odwróconym modelem napędu ActArm i celem
    przesuniętym na chwilę przyłożenia (q* + dq*·d·dt): polecenie działa dopiero po d krokach, więc celuje w cel z tej chwili
    (zmiana po pierwszym pilocie: bez przesunięcia klasyka ma na zdrowym ramieniu J 0,109, z przesunięciem 0,076 — jak wyrocznia)."""

    def plan(s, q, dq, qt, dqt, hist):
        return super().plan(q, dq, qt + dqt * s.model.p.delay * s.model.p.dt, dqt, hist)

    def _pd(s, q, dq, qt, dqt):
        qg = torch.stack([qt[:, 0], q[:, 1]], 1) if s.model.locked else qt  # zablokowany staw 2: grawitacja przy jego kącie
        return s.model.inverse(s.kp * (qt - q) + s.kd * (dqt - dq) + s.model.gravity(qg))


def identify_act(rec, W=5, dz_grid=tuple(0.025 * i for i in range(13))):
    """Napęd z prób po usterce, ciało sztywne nominalne: moment potrzebny do zaobserwowanego ruchu (te same okna co sysid)
    wobec średniej z dz(polecenie sprzed `delay` kroków); na każdy staw siatka dz + najmniejsze kwadraty dla k."""
    from src.learning.sysid import _rows, true_theta
    nom = Arm()
    q, dq, u = (torch.stack([r[i] for r in rec]).double() for i in (0, 1, 3))
    T, d, dt = q.shape[0], nom.p.delay, nom.p.dt
    starts = range(0, T - W, W)
    th = torch.tensor(list(true_theta(nom).values()), dtype=torch.float64)
    tau = torch.cat([_rows(q[t : t + W], dq[t : t + W], (dq[t + W] - dq[t]) / (W * dt), W) for t in starts]) @ th  # (okna·n, 2)
    up = torch.cat([torch.zeros(d, *u.shape[1:], dtype=u.dtype), u])[:T]
    locked = dq[..., 1].abs().mean().item() < 0.05
    k, dz = [1.0, 1.0], [0.0, 0.0]
    for j in (0,) if locked else (0, 1):
        best = None
        for z in dz_grid:
            x = torch.cat([(torch.sign(up[t : t + W, :, j]) * (up[t : t + W, :, j].abs() - z).clamp(min=0)).mean(0) for t in starts])
            kj = ((x * tau[:, j]).sum() / (x * x).sum().clamp(min=1e-9)).item()
            res = ((tau[:, j] - kj * x) ** 2).mean().item()
            if best is None or res < best[0]:
                best = (res, z, kj)
        dz[j], k[j] = best[1], min(max(best[2], 0.1), 3.0)
    return ActArm(k, dz, locked), {"k": [round(x, 3) for x in k], "dz": dz, "zablokowany_2": locked}


def rollout(arm, ctrl, q0, tgt, gen, act_noise=0.0):
    """Jak Arm.rollout (ta sama kolejność szumu), ale z celem tgt(t) -> (q*, dq*); zapis (q_obs, dq_obs, bufor, u wysłane)."""
    p, n = arm.p, q0.shape[0]
    L = max(p.delay, HIST)
    q, dq, acts, err, rec = q0.clone(), torch.zeros(n, 2), torch.zeros(n, L * 2), torch.zeros(n), []
    for t in range(p.T):
        qo = q + p.noise * 0.002 * torch.randn(n, 2, generator=gen)
        dqo = dq + p.noise * 0.02 * torch.randn(n, 2, generator=gen)
        buf = acts[:, -HIST * 2 :]
        qt, dqt = tgt(t)
        u = ctrl(qo, dqo, qt, dqt, buf)
        if act_noise:
            u = u + act_noise * torch.randn(n, 2, generator=gen)
        u = u.clamp(-UMAX, UMAX)
        rec.append((qo, dqo, buf, u))
        applied = acts[:, (L - p.delay) * 2 : (L - p.delay) * 2 + 2]
        acts = torch.cat([acts[:, 2:], u], 1)
        for _ in range(p.sub):
            dq = (dq + p.dt / p.sub * arm.accel(q, dq, applied)).clamp(-100, 100)
            q = q + p.dt / p.sub * dq
        err = err + (q - tgt(t + 1)[0]).abs().mean(1)
    return torch.nan_to_num(err / p.T, nan=1e9, posinf=1e9), rec


def ctrl_of(L):
    def c(q, dq, qt, dqt, buf):
        with torch.no_grad():
            raw = L.plan(q, dq, qt, dqt, buf / UMAX)
            return L.law(raw, q, dq, qt, dqt)

    return c


def task_b(n, gen):
    """Losowe zadania B (cel ruchomy jak w ocenie: 0,5 Hz, 0,4 rad)."""
    A = torch.full((n, 2), 0.4)
    q0 = LO + (HI - LO) * torch.rand(n, 2, generator=gen)
    c = LO + A + (HI - LO - 2 * A) * torch.rand(n, 2, generator=gen)
    return q0, E2.sine_target(c, A, torch.full((n, 1), 0.5), 2 * math.pi * torch.rand(n, 2, generator=gen))


def babble(arm, gen, eps=BABBLE_EPS):
    """Gaworzenie bez zadania: PD o losowych wzmocnieniach do losowych celów stałych + szum akcji (jak runda 0 train_wm)."""
    q0, qt = tasks(eps, gen)
    kp, kd = 1 + 7 * torch.rand(eps, 2, generator=gen), 0.05 + 0.25 * torch.rand(eps, 2, generator=gen)
    _, rec = rollout(arm, lambda q, dq, t, dt_, b: kp * (t - q) - kd * dq, q0, E2.static_target(qt), gen, act_noise=0.15)
    return to_data(rec)


def scramble(D, gen):
    """Kontrola: wejścia (stan, bufor, akcja) przetasowane względem wyjść — te same liczby, zniszczony związek."""
    i = torch.randperm(len(D["y"]), generator=gen)
    return {k: (v if k == "y" else v[i]) for k, v in D.items()}


class Ensemble:
    def __init__(s, seed):
        torch.manual_seed(20_000 + seed)
        s.models, s.ostd = [mlp((4 + HIST) * 2, 128, 4) for _ in range(K_ENS)], None

    def fit(s, D, gen, steps=FIT_STEPS):
        for m in s.models:
            s.ostd, _ = fit_model(m, D, gen, UMAX, steps=steps)

    def step(s, q, dq, buf, u, k=None):
        f = feat_m(q, dq, buf, u, UMAX)
        d = (s.models[k](f) if k is not None else torch.stack([m(f) for m in s.models]).mean(0)) * s.ostd
        return q + d[:, :2], (dq + d[:, 2:]).clamp(-20, 20)


def train_in_model(L, ens, D, steps, gen, B=256, H=60):
    """Polityka uczona gradientem przez zamrożony zespół modeli na celach ruchomych (zadanie B); starty ze stanów z danych."""
    for m in ens.models:
        m.requires_grad_(False)
    opt = torch.optim.Adam(L.parameters(), LR)
    for _ in range(steps):
        i = torch.randint(0, len(D["q"]), (B,), generator=gen)
        q, dq, buf = D["q"][i], D["dq"][i], D["buf"][i]
        A = 0.5 * torch.rand(B, 2, generator=gen)
        c = LO + A + (HI - LO - 2 * A) * torch.rand(B, 2, generator=gen)
        tgt = E2.sine_target(c, A, 0.2 + 0.8 * torch.rand(B, 1, generator=gen), 2 * math.pi * torch.rand(B, 2, generator=gen))
        loss, up = 0.0, None
        for t in range(H):
            qt, dqt = tgt(t)
            raw = L.plan(q, dq, qt, dqt, buf / UMAX)
            u = L.law(raw, q, dq, qt, dqt)
            q, dq = ens.step(q, dq, buf, u)
            buf = torch.cat([buf[:, 2:], u], 1)
            loss = loss + F.smooth_l1_loss(q, tgt(t + 1)[0], beta=0.05) + 1e-3 * raw.pow(2).mean()
            if up is not None:
                loss = loss + 1e-2 * ((u - up) / UMAX).pow(2).mean()
            up = u
        opt.zero_grad()
        (loss / H).backward()
        nn.utils.clip_grad_norm_(L.parameters(), 1.0)
        opt.step()
    for m in ens.models:
        m.requires_grad_(True)


@torch.no_grad()
def pick_by_disagreement(L, ens, gen, n_cand=8, T=150):
    """L3: spośród n_cand losowych zadań B wybierz to, na którym modele zespołu najbardziej się rozjeżdżają (bieżąca polityka)."""
    q0, tgt = task_b(n_cand, gen)
    traj = []
    for k in range(K_ENS):
        q, dq, buf = q0.clone(), torch.zeros_like(q0), torch.zeros(n_cand, HIST * 2)
        qs = []
        for t in range(T):
            qt, dqt = tgt(t)
            u = L.law(L.plan(q, dq, qt, dqt, buf / UMAX), q, dq, qt, dqt)
            q, dq = ens.step(q, dq, buf, u, k)
            buf = torch.cat([buf[:, 2:], u], 1)
            qs.append(q)
        traj.append(torch.stack(qs))
    j = int(torch.stack(traj).var(0).mean((0, 2)).argmax())
    return q0[j : j + 1], (lambda t, tgt=tgt, j=j: tuple(x[j : j + 1] for x in tgt(t)))


def threshold(fault):
    """Próg kryterium: J_ref(usterka) + TOL × J_ref(zdrowe ciało). Tolerancja bezwzględna, liczona od wyroczni na zdrowym
    ciele, żeby nieusuwalny błąd usterki (np. cel w zablokowanym stawie) nie poszerzał progu (zmiana przed pilotem)."""
    jf, jh = (json.load(open(OUT / f"ref_{x}.json"))["J_ref"] for x in (fault, "H"))
    return round(jf + TOL * jh, 5)


def trials_after(curve, thr):
    return E2.trials_after(curve, thr)


def run_learner(name, fault, seed, thr):
    world, gen = FaultArm(fault), torch.Generator().manual_seed(70_000 + 97 * seed + FAULTS.index(fault))
    test_b, t0, info = E2.moving_tasks(), time.perf_counter(), {}
    if name in ("L4", "L4v", "L4p"):
        tune_task, cls = task_b(10, torch.Generator().manual_seed(556)), {"L4": E2.Classic, "L4v": ClassicV, "L4p": ClassicPlus}[name]

        def tuned(model, start=None):
            """Siatka domknięta w modelu; po próbach: 3 × 3 wokół poprzedniego optimum (×½, ×1, ×2), rozszerzana do wnętrza."""
            g = {} if start is None else {"kps": [start[0] / 2, start[0], start[0] * 2], "kds": [start[1] / 2, start[1], start[1] * 2]}
            (kp, kd), _, _ = E2.tune_classic("za", [model], lambda a_: a_, tune_task, cls=cls, **g)
            return cls(kp, kd, model, "za")

        fn = OUT / "L4_nominal.json"  # przed pierwszą próbą: model nominalny (zdrowe ciało) — to samo dla ziaren i usterek
        if not fn.exists():
            C = tuned(Arm())
            tmp = fn.with_suffix(f".{seed}{fault}.tmp")
            json.dump({"kp": C.kp, "kd": C.kd}, open(tmp, "w"))
            tmp.replace(fn)
        k = json.load(open(fn))
        L = ClassicPlus(k["kp"], k["kd"], ActArm(), "za") if name == "L4p" else cls(k["kp"], k["kd"], Arm(), "za")
    else:
        L = E2.make("NN", seed)  # ta sama polityka co NN w E2: MLP 64, historia 10 akcji, moment za opóźnieniem
        ens = Ensemble(seed)
        D0 = None
        if name != "L0":  # koszt z góry: gaworzenie na ZDROWYM ciele, bez zadania
            D0 = babble(Arm(), torch.Generator().manual_seed(80_000 + seed))
            if name == "L2pom":
                D0 = scramble(D0, gen)
            ens.fit(D0, gen)
            train_in_model(L, ens, D0, POL_STEPS0, gen)  # zadanie B ogłoszone po usterce: planowanie w modelu, zero prób
            if name == "L2init":  # wiedza o ciele zostaje tylko w polityce: po usterce model od nowa, bez danych gaworzenia
                ens, D0 = Ensemble(seed + 500), None
    curve, data = [round(E2.J_of(L, world, test_b).mean().item(), 5)], []
    for trial in range(1, BUDGET + 1):
        if name == "L3":
            q0, tgt = pick_by_disagreement(L, ens, gen)
        else:
            q0, tgt = task_b(1, gen)
        _, rec = rollout(world, ctrl_of(L), q0, tgt, gen)
        data.extend(rec)
        if trial in UPDATES:
            if name in ("L4", "L4v"):
                arm_id, inf = identify(data, world.p)
                L, info[trial] = tuned(arm_id, (L.kp, L.kd)), {"delay": inf["delay"], "reszta": inf["reszta"]}
            elif name == "L4p":
                arm_id, info[trial] = identify_act(data)
                L = tuned(arm_id, (L.kp, L.kd))
            else:
                Dn = to_data(data)
                D = Dn if D0 is None else {k: torch.cat([Dn[k]] * 4 + [D0[k]]) for k in Dn}
                extra = name == "L0" and trial == UPDATES[0]  # ten sam łączny koszt obliczeń, jaki L2 wydał z góry
                ens.fit(D, gen, steps=FIT_STEPS * (2 if extra else 1))
                train_in_model(L, ens, Dn, POL_STEPS + (POL_STEPS0 if extra else 0), gen)
        curve.append(round(E2.J_of(L, world, test_b).mean().item(), 5) if trial in UPDATES or trial == 1 else curve[-1])
    return {"curve": curve, "proby_do_kryterium": trials_after(curve, thr), "prog": thr, "info": info, "czas_s": round(time.perf_counter() - t0, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ref", "run"])
    ap.add_argument("--learner", default="L2")
    ap.add_argument("--fault", default="U1")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    torch.set_num_threads(1)
    OUT.mkdir(parents=True, exist_ok=True)
    if a.cmd == "ref":  # wyrocznia: polityka NN uczona 2400 krokami przez PRAWDZIWY symulator (z usterką albo zdrowy: H)
        f = OUT / f"ref_{a.fault}.json"
        if f.exists():
            return
        L, arm = E2.make("NN", 0), FaultArm(None if a.fault == "H" else a.fault)
        E2.train(L, [arm], 2400, LR, torch.Generator().manual_seed(90_000 + (FAULTS + ("H",)).index(a.fault)))
        J = E2.J_of(L, arm, E2.moving_tasks()).mean().item()
        json.dump({"fault": a.fault, "J_ref": round(J, 5)}, open(f, "w"), indent=1)
        print(a.fault, round(J, 5), flush=True)
        return
    f = OUT / f"{a.tag}{a.learner}_{a.fault}_s{a.seed}.json"
    if f.exists():
        return
    thr = threshold(a.fault)
    r = run_learner(a.learner, a.fault, a.seed, thr)
    json.dump({"learner": a.learner, "fault": a.fault, "seed": a.seed} | r, open(f, "w"), indent=1)
    print(a.learner, a.fault, a.seed, r["proby_do_kryterium"], r["curve"][:3], r["curve"][-1], r["czas_s"], flush=True)


if __name__ == "__main__":
    main()
