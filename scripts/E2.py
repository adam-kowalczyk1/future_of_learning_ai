"""E2 — szybka pętla przed opóźnieniem czy za nim (tezy T1, T2, T26; A3 = B6). TYLKO symulacja, ramię 2-członowe (C1).

Uczeń = planista (MLP, liczy na obserwacji z chwili t) + prawo sterowania. `side` mówi, gdzie liczone jest prawo:
  'za'    — na tej samej obserwacji co planista; gotowy moment czeka `delay` kroków (jak src/sim/arm.py, biegi 83–86),
  'przed' — przez opóźnienie idzie wiadomość planisty (z nastawą); prawo liczy co krok na ŚWIEŻEJ obserwacji przy napędzie.
Rodzaje: 'fast' mała sieć przy napędzie (świeży stan, przez kanał idzie tylko cel — bez planisty); 'tau' sama sieć; 'pd' sieć + PD o stałych K_P = 4,0, K_D = 0,2; 'imp' planista wysyła q_ref, K_P, K_D i moment
wyprzedzający (prawo impedancji bez parametrów); 'cls' klasyka (PD + kompensacja grawitacji; za opóźnieniem z predyktorem).
Domyślne ścieżki src/ bez zmian: pętla symulacji tutaj używa Arm.accel; zgodność z Arm.rollout sprawdza tests/test_E2.py.

  E2.py train  --learner PARA_przed --seed 0 [--steps 2400 --lr 1e-3 --tag E2]  → logs/E2/<tag>_<learner>_s<seed>.{pt,json}
  E2.py adapt  --learner PARA_przed --seed 0 --change U4a                       → logs/E2/adapt_<learner>_<change>_s<seed>.json
  E2.py classic --seed 0                                                        → logs/E2/E2_KLASYKA_*_s<seed>.json + adaptacja
  E2.py ref                                                                     → logs/E2/ref.json (progi kryterium, J_ref)
"""
import argparse
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

import torch
import torch.nn.functional as F
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.trials import trials_to_criterion
from src.eval.arm_eval import NOISE_SEED, test_tasks
from src.learning.sysid import identify
from src.learning.world_model import mlp
from src.sim.arm import HI, LO, Arm, ArmParams, tasks
from src.sim.arm_dr import sample_arms

HIST, KP, KD, UMAX = 10, 4.0, 0.2, ArmParams().umax
LEARNERS = {"NN": ("tau", "za", 64), "PD_za": ("pd", "za", 64), "PD_przed": ("pd", "przed", 64),
            "PARA_przed": ("imp", "przed", 64), "PARA_za": ("imp", "za", 64), "JEDEN": ("tau", "za", 87),
            "MALY_przed": ("fast", "przed", 32)}
DELAYS, FRICS = (0, 2, 4, 5, 6, 7, 8, 9), (0.45, 1.0, 1.8)
CHANGES = {"U4a": {"delay": 8}, "U4b": {"delay": 8, "bv": 0.2 * 0.45}}
BUDGET, SUSTAIN, UPDATES, FT_STEPS, CRIT = 10, 3, (1, 2, 3, 4, 6, 8), 200, 1.25
KP_GRID, KD_GRID = [1.0, 2.0, 4.0, 7.0, 12.0], [0.05, 0.1, 0.2, 0.3, 0.4, 0.8]
OUT = ROOT / "logs" / "E2"


# ---------- uczniowie ----------
class Learner(nn.Module):
    def __init__(s, kind, side, width):
        super().__init__()
        s.kind, s.side, s.k = kind, side, 8 if kind == "imp" else 2
        s.net = mlp(14, width, 2) if kind == "fast" else mlp(14 + s.k * HIST, width, s.k)
        if kind == "imp":  # start: q_ref = cel, K_P = 4, K_D = 0,2, bez momentu wyprzedzającego (= PD przed/za opóźnieniem)
            nn.init.zeros_(s.net[-1].weight)
            nn.init.zeros_(s.net[-1].bias)

    @staticmethod
    def feat(q, dq, qt, dqt):
        return torch.cat([torch.sin(q), torch.cos(q), dq / 5, torch.sin(qt), torch.cos(qt), qt - q, dqt / 2], 1)

    def plan(s, q, dq, qt, dqt, hist):
        if s.kind == "fast":
            return torch.zeros(q.shape[0], 2)
        return torch.tanh(s.net(torch.cat([s.feat(q, dq, qt, dqt), hist], 1)))

    def law(s, raw, q, dq, qt, dqt):
        if s.kind == "fast":
            u = UMAX * torch.tanh(s.net(s.feat(q, dq, qt, dqt)))
        elif s.kind == "tau":
            u = UMAX * raw
        elif s.kind == "pd":
            u = UMAX * raw + KP * (qt - q) - KD * dq
        else:
            kp, kd = KP * torch.exp(1.5 * raw[:, 2:4]), KD * torch.exp(1.5 * raw[:, 4:6])
            u = kp * (qt + 0.5 * raw[:, :2] - q) - kd * dq + UMAX * raw[:, 6:8]
        return u.clamp(-UMAX, UMAX)


class Classic:
    """PD + kompensacja grawitacji z modelu `model`. 'przed': na świeżym stanie; 'za': na stanie przewidzianym modelem
    na chwilę przyłożenia (predyktor Smitha: model + wysłane, jeszcze nieprzyłożone momenty z bufora historii)."""
    kind, k = "cls", 2

    def __init__(s, kp, kd, model: Arm, side):
        s.kp, s.kd, s.model, s.side = kp, kd, model, side

    def _pd(s, q, dq, qt, dqt):
        return s.kp * (qt - q) + s.kd * (dqt - dq) + s.model.gravity(qt)

    def plan(s, q, dq, qt, dqt, hist):
        if s.side == "przed":
            return torch.zeros(q.shape[0], 2)
        p, d = s.model.p, s.model.p.delay
        for j in range(d):  # momenty wysłane w krokach t-d … t-1 zostaną przyłożone w t … t+d-1
            u = UMAX * hist[:, (HIST - d + j) * 2 : (HIST - d + j + 1) * 2]
            for _ in range(p.sub):
                dq = (dq + p.dt / p.sub * s.model.accel(q, dq, u)).clamp(-100, 100)
                q = q + p.dt / p.sub * dq
        return (s._pd(q, dq, qt, dqt) / UMAX).clamp(-1, 1)

    def law(s, raw, q, dq, qt, dqt):
        return (UMAX * raw if s.side == "za" else s._pd(q, dq, qt, dqt)).clamp(-UMAX, UMAX)


def make(name, seed=0):
    torch.manual_seed(10_000 + 97 * seed + list(LEARNERS).index(name))
    return Learner(*LEARNERS[name])


def n_params(m):
    return sum(p.numel() for p in m.parameters())


# ---------- cele ----------
def static_target(qt):
    z = torch.zeros_like(qt)
    return lambda t: (qt, z)


def sine_target(c, A, f, ph, dt=0.01):
    w = 2 * math.pi * f

    def tgt(t):
        a = w * t * dt + ph
        return c + A * torch.sin(a), A * w * torch.cos(a)

    return tgt


def moving_tasks(n=30, seed=9998):
    g = torch.Generator().manual_seed(seed)
    A = torch.full((n, 2), 0.4)
    q0 = LO + (HI - LO) * torch.rand(n, 2, generator=g)
    c = LO + A + (HI - LO - 2 * A) * torch.rand(n, 2, generator=g)
    ph = 2 * math.pi * torch.rand(n, 2, generator=g)
    return q0, sine_target(c, A, torch.full((n, 1), 0.5), ph)


def static_tasks(seed=None):
    """Zadania zamrożonego ewaluatora (seed None) albo 30 losowych zadań z ziarna `seed` (strojenie, walidacja)."""
    q0, qt = test_tasks() if seed is None else tasks(30, torch.Generator().manual_seed(seed))
    return q0, static_target(qt)


# ---------- pętla symulacji (ta sama w treningu, ocenie i próbach) ----------
def run(L, arm: Arm, q, dq, tgt, T, hist, gen=None, noise=0.0, pend="zero", override=None, rec=None, train=False, rate_pen=1e-2):
    """Zwraca (J na epizod, strata treningowa). pend='zero': przed pierwszą wiadomością napęd daje 0 (jak Arm.rollout);
    pend='hist': oczekujące wiadomości = ostatnie `delay` wpisów historii (start z połowy ruchu w treningu).
    override(t) -> raw: wiadomość podstawiona zamiast planisty (kanał przecięty, atrapy). rec: lista (q_obs, dq_obs, None, u)."""
    p, d, n = arm.p, arm.p.delay, q.shape[0]
    queue = []
    for j in range(d):
        if pend == "zero":
            queue.append(torch.zeros(n, 2) if L.side == "za" else None)
            continue
        raw_j = hist[:, (HIST - d + j) * L.k : (HIST - d + j + 1) * L.k]
        qt_j, dqt_j = tgt(j - d)
        queue.append(L.law(raw_j, q, dq, qt_j, dqt_j) if L.side == "za" else (raw_j, qt_j, dqt_j))
    err, loss, up = torch.zeros(n), 0.0, None
    for t in range(T):
        if gen is not None:
            qo = q + noise * 0.002 * torch.randn(n, 2, generator=gen)
            dqo = dq + noise * 0.02 * torch.randn(n, 2, generator=gen)
        else:
            qo, dqo = q, dq
        qt, dqt = tgt(t)
        raw = L.plan(qo, dqo, qt, dqt, hist) if override is None else override(t)
        hist = torch.cat([hist[:, L.k :], raw], 1)
        queue.append(L.law(raw, qo, dqo, qt, dqt) if L.side == "za" else (raw, qt, dqt))
        e = queue.pop(0)
        if L.side == "za":
            u = e
        else:
            u = torch.zeros(n, 2) if e is None else L.law(e[0], qo, dqo, e[1], e[2])
        if rec is not None:
            rec.append((qo, dqo, None, u))
        for _ in range(p.sub):
            dq = (dq + p.dt / p.sub * arm.accel(q, dq, u)).clamp(-100, 100)
            q = q + p.dt / p.sub * dq
        qn, _ = tgt(t + 1)
        err = err + (q - qn).abs().mean(1)
        if train:
            loss = loss + F.smooth_l1_loss(q, qn, beta=0.05) + 1e-3 * raw.pow(2).mean()
            if up is not None:
                loss = loss + rate_pen * ((u - up) / UMAX).pow(2).mean()
            up = u
    return torch.nan_to_num(err / T, nan=1e9, posinf=1e9), loss / T


def J_of(L, arm, task, override=None):
    q0, tgt = task
    with torch.no_grad():
        J, _ = run(L, arm, q0, torch.zeros_like(q0), tgt, arm.p.T, torch.zeros(q0.shape[0], L.k * HIST),
                   gen=torch.Generator().manual_seed(NOISE_SEED), noise=arm.p.noise, override=override)
    return J


# ---------- trening (gradient przez symulator o znanych parametrach) ----------
def train(L, arms, steps, lr, gen, B=256, H=60):
    opt = torch.optim.Adam(L.parameters(), lr)
    for _ in range(steps):
        arm = arms[torch.randint(0, len(arms), (), generator=gen).item()]
        q = LO + (HI - LO) * torch.rand(B, 2, generator=gen)
        dq = 0.5 * torch.randn(B, 2, generator=gen)
        mov = (torch.rand(B, 1, generator=gen) < 0.5).float()
        A = mov * 0.5 * torch.rand(B, 2, generator=gen)
        c = LO + A + (HI - LO - 2 * A) * torch.rand(B, 2, generator=gen)
        hold = (torch.rand(B, 1, generator=gen) < 0.3) & (mov == 0)
        c = torch.where(hold, q + 0.05 * torch.randn(B, 2, generator=gen), c)
        tgt = sine_target(c, A, 0.2 + 0.8 * torch.rand(B, 1, generator=gen), 2 * math.pi * torch.rand(B, 2, generator=gen))
        hist = (0.2 * torch.randn(B, L.k * HIST, generator=gen)).clamp(-1, 1)
        _, loss = run(L, arm, q, dq, tgt, H, hist, pend="hist", train=True)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(L.parameters(), 1.0)
        opt.step()
    return L


def grid(L, extra=False):
    """Koszt zerowego strzału na siatce opóźnienie × tarcie × zadanie; extra: kanał przecięty i atrapy (tylko 'imp' przed)."""
    tasks_ = {"static": static_tasks(), "moving": moving_tasks()}
    res = {}
    for d in DELAYS:
        for b in FRICS:
            arm = Arm(ArmParams(delay=d, bv=0.2 * b))
            for tn, task in tasks_.items():
                key = f"d{d}_b{b}_{tn}"
                res[key] = round(J_of(L, arm, task).mean().item(), 5)
                if extra:
                    n = task[0].shape[0]
                    res[key + "_ciety"] = round(J_of(L, arm, task, override=lambda t: torch.zeros(n, L.k)).mean().item(), 5)
                    res[key + "_atrapy"] = round(J_of(L, arm, task, override=decoys(L, arm, task)).mean().item(), 5)
    return res


def decoys(L, arm, task):
    """Wiadomości planisty z innego epizodu z tym samym celem: start z zadania sąsiedniego, cel bez zmian."""
    q0, tgt = task
    q0d, msgs = q0.roll(1, 0), []
    with torch.no_grad():
        rec_plan = L.plan

        def spy(*a):
            r = rec_plan(*a)
            msgs.append(r)
            return r

        L.plan = spy
        try:
            run(L, arm, q0d, torch.zeros_like(q0d), tgt, arm.p.T, torch.zeros(q0.shape[0], L.k * HIST),
                gen=torch.Generator().manual_seed(NOISE_SEED + 1), noise=arm.p.noise)
        finally:
            del L.plan
    return lambda t: msgs[t]


# ---------- klasyka: strojenie siatką domkniętą ----------
def tune_classic(side, arms, model_of, task, kps=None, kds=None, max_ext=4, cls=None):
    """Siatka (K_P, K_D); jeśli optimum na krawędzi, siatka rozszerzana (×2 / ÷2) aż optimum jest wewnątrz (maks. max_ext)."""
    kps, kds, cache = list(kps or KP_GRID), list(kds or KD_GRID), {}

    def cost(kp, kd):
        if (kp, kd) not in cache:
            cache[(kp, kd)] = sum(J_of((cls or Classic)(kp, kd, model_of(a), side), a, task).mean().item() for a in arms) / len(arms)
        return cache[(kp, kd)]

    for _ in range(max_ext + 1):
        best = min(((kp, kd) for kp in kps for kd in kds), key=lambda x: cost(*x))
        edge = False
        for g, v in ((kps, best[0]), (kds, best[1])):
            if v == g[0]:
                g.insert(0, g[0] / 2)
                edge = True
            elif v == g[-1]:
                g.append(g[-1] * 2)
                edge = True
        if not edge:
            break
    return best, cost(*best), edge


# ---------- adaptacja po zmianie ----------
def trials_after(curve, thr):
    """curve[0] = zerowy strzał, curve[i] = po i próbach. Zwraca liczbę prób do kryterium (0 = od razu) albo None."""
    r = trials_to_criterion(curve, thr, higher_is_better=False, sustain=SUSTAIN)
    return None if r is None else r - 1


def world_of(change):
    return Arm(ArmParams(**CHANGES[change]))


def adapt(L, change, seed, lr, thr, retune=None):
    """Prawdziwe próby: epizod 3 s na losowym celu nieruchomym; po próbach z UPDATES identyfikacja (momenty przyłożone,
    opóźnienie znane z numeracji pakietów) i dostrajanie w modelu zidentyfikowanym. retune(arm_id) zamiast treningu dla klasyki."""
    world = world_of(change)
    gen = torch.Generator().manual_seed(50_000 + 31 * seed + list(CHANGES).index(change))
    task = static_tasks()
    curve, data, info, t_ft = [round(J_of(L, world, task).mean().item(), 5)], [], [], 0.0
    for trial in range(1, BUDGET + 1):
        q0, qt = tasks(1, gen)
        with torch.no_grad():
            run(L, world, q0, torch.zeros_like(q0), static_target(qt), world.p.T, torch.zeros(1, L.k * HIST), gen=gen, noise=world.p.noise, rec=data)
        if trial in UPDATES:
            t0 = time.perf_counter()
            arm_id, inf = identify(data, world.p, max_delay=0)
            arm_id.p = replace(arm_id.p, delay=world.p.delay)
            if retune is None:
                train(L, [arm_id], FT_STEPS, lr, gen)
            else:
                L = retune(arm_id)
            t_ft += time.perf_counter() - t0
            info.append({"proba": trial, "theta": inf["theta"], "reszta": inf["reszta"]})
        curve.append(round(J_of(L, world, task).mean().item(), 5))
    return {"curve": curve, "proby_do_kryterium": trials_after(curve, thr), "prog": thr, "identyfikacja": info, "czas_adaptacji_s": round(t_ft, 1)}


# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["train", "adapt", "classic", "classic_tune", "ref"])
    ap.add_argument("--learner", default="NN")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--steps", type=int, default=2400)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--tag", default="E2")
    ap.add_argument("--change", default="U4a")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--no_grid", action="store_true", help="lr: tylko koszt walidacyjny, bez siatki")
    ap.add_argument("--ft_lr", type=float, default=0.0, help="lr dostrajania po zmianie (0 = lr treningu)")
    ap.add_argument("--suffix", default="", help="dopisek do nazwy pliku adaptacji (strojenie ft_lr)")
    ap.add_argument("--shared", action="store_true", help="classic: wzmocnienia i siatka z logs/E2/classic_tune_<uczeń>.json (bieg główny)")
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    if a.cmd == "ref":  # wyrocznia klasyczna na prawdziwym świecie po zmianie → próg kryterium (przed pomiarem uczniów)
        tune_task = static_tasks(555)
        res = {}
        for ch in CHANGES:
            w = world_of(ch)
            (kp, kd), jt, edge = tune_classic("przed", [w], lambda a_: a_, tune_task)
            J = J_of(Classic(kp, kd, w, "przed"), w, static_tasks()).mean().item()
            res[ch] = {"kp": kp, "kd": kd, "J_tuning": round(jt, 5), "krawedz": edge, "J_ref": round(J, 5), "prog": round(CRIT * J, 5)}
            print(ch, res[ch], flush=True)
        json.dump(res, open(OUT / "ref.json", "w"), indent=1)
        return

    if a.cmd == "train":
        f = OUT / f"{a.tag}_{a.learner}_s{a.seed}.json"
        if f.exists():
            print("jest", f)
            return
        L = make(a.learner, a.seed)
        gen = torch.Generator().manual_seed(1000 * a.seed + list(LEARNERS).index(a.learner))
        train(L, sample_arms(16, 100), a.steps, a.lr, gen)
        t_train = time.perf_counter() - t0
        val_task = static_tasks(4321)
        val = sum(J_of(L, arm, val_task).mean().item() for arm in sample_arms(12, 200)) / 12
        out = {"learner": a.learner, "seed": a.seed, "steps": a.steps, "lr": a.lr, "params": n_params(L), "train_s": round(t_train, 1), "val_in": round(val, 5)}
        if not a.no_grid:
            out["grid"] = grid(L, extra=a.learner == "PARA_przed")
            torch.save(L.state_dict(), OUT / f"{a.tag}_{a.learner}_s{a.seed}.pt")
        out["total_s"] = round(time.perf_counter() - t0, 1)
        json.dump(out, open(f, "w"), indent=1)
        print(a.learner, a.seed, "val", out["val_in"], "train_s", out["train_s"], flush=True)
        return

    ref = json.load(open(OUT / "ref.json"))
    if a.cmd == "adapt":
        f = OUT / f"adapt_{a.learner}_{a.change}_s{a.seed}{a.suffix}.json"
        if f.exists():
            print("jest", f)
            return
        L = make(a.learner, a.seed)
        L.load_state_dict(torch.load(OUT / f"{a.tag}_{a.learner}_s{a.seed}.pt"))
        ft = a.ft_lr or a.lr
        r = adapt(L, a.change, a.seed, ft, ref[a.change]["prog"])
        json.dump({"learner": a.learner, "seed": a.seed, "change": a.change, "lr": a.lr, "ft_lr": ft} | r, open(f, "w"), indent=1)
        print(a.learner, a.change, a.seed, r["proby_do_kryterium"], r["curve"], flush=True)
        return

    SIDES = {"KLASYKA_przed": "przed", "KLASYKA_za_predyktor": "za"}
    nominal = Arm()

    def tune_and_grid(name, tune_task):
        """Strojenie na 12 ramionach z zakresu (model nominalny) + siatka zerowego strzału."""
        side = SIDES[name]
        (kp, kd), jt, edge = tune_classic(side, sample_arms(12, 200), lambda a_: nominal, tune_task)
        C, grid_ = Classic(kp, kd, nominal, side), {}
        for d in DELAYS:  # predyktor zakłada opóźnienie nominalne (5): po zmianie nie wie o niej, dopóki nie zmierzy
            for b in FRICS:
                arm = Arm(ArmParams(delay=d, bv=0.2 * b))
                for tn, task in (("static", static_tasks()), ("moving", moving_tasks())):
                    grid_[f"d{d}_b{b}_{tn}"] = round(J_of(C, arm, task).mean().item(), 5)
        return {"kp": kp, "kd": kd, "J_tuning": round(jt, 5), "krawedz": edge, "grid": grid_}

    if a.cmd == "classic_tune":  # bieg główny: strojenie raz, wspólne dla ziaren (zadania strojenia z ziarna 555)
        f = OUT / f"classic_tune_{a.learner}.json"
        if not f.exists():
            json.dump(tune_and_grid(a.learner, static_tasks(555)) | {"total_s": round(time.perf_counter() - t0, 1)}, open(f, "w"), indent=1)
        return

    if a.cmd == "classic":  # pilot: strojenie na ziarno (zadania 555 + ziarno); --shared: wspólne strojenie; potem adaptacja
        tune_task = static_tasks(555 if a.shared else 555 + a.seed)
        for name, side in SIDES.items():
            f = OUT / f"{a.tag}_{name}_s{a.seed}.json"
            if f.exists():
                continue
            t = json.load(open(OUT / f"classic_tune_{name}.json")) if a.shared else tune_and_grid(name, tune_task)
            C = Classic(t["kp"], t["kd"], nominal, side)
            out = {"learner": name, "seed": a.seed, "wspolne_strojenie": a.shared} | {k: t[k] for k in ("kp", "kd", "J_tuning", "krawedz", "grid")}

            def retune(arm_id, side=side):
                (kp2, kd2), _, _ = tune_classic(side, [arm_id], lambda a_: a_, tune_task)
                return Classic(kp2, kd2, arm_id, side)

            out["adapt"] = {ch: adapt(C, ch, a.seed, 0.0, ref[ch]["prog"], retune=retune) for ch in CHANGES}
            out["total_s"] = round(time.perf_counter() - t0, 1)
            json.dump(out, open(f, "w"), indent=1)
            print(name, a.seed, t["kp"], t["kd"], {ch: v["proby_do_kryterium"] for ch, v in out["adapt"].items()}, flush=True)

if __name__ == "__main__":
    main()
