"""E5 — para z rzadkim planistą: jak rzadko planista może wysyłać plan, gdy szybka pętla liczy przy napędzie, i czy para
bije jeden model przy tym samym budżecie obliczeń na sekundę; wariant z flagą (błąd nadążania wraca do planisty).
TYLKO symulacja, ramię 2-członowe (jak E2). Plan: plans/E5.json. Wyniki dla M = 1 pochodzą z E2 (logs/E2, te same ziarna).

Pętla E2 rozszerzona: planista liczy co M kroków (wiadomość trzymana); dla FLAGA prawo impedancji przy napędzie mierzy
błąd q_ref − q na świeżym stanie i odsyła go planiście z tym samym opóźnieniem. Funkcje E2 (train, J_of, adapt) używają
tej pętli przez podmianę E2.run.

  E5.py train --learner PARA_przed_M10 --seed 0 [--lr 1e-3 --steps 2400 --tag E5 --no_grid] → logs/E5/<tag>_<uczeń>_s<z>.{json,pt}
  E5.py adapt --learner PARA_przed_M10 --seed 0 --change U4a --lr 1e-3                     → logs/E5/adapt_<uczeń>_<zm>_s<z>.json
"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.learning.world_model import mlp
from src.sim.arm import Arm, ArmParams
from src.sim.arm_dr import sample_arms

spec = importlib.util.spec_from_file_location("E2", ROOT / "scripts" / "E2.py")
E2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E2)

HIST, UMAX = E2.HIST, E2.UMAX
LEARNERS = {"PARA_przed_M10": ("imp", "przed", 64, 10, False), "FLAGA_przed_M10": ("imp", "przed", 64, 10, True),
            "PARA_za_M10": ("imp", "za", 64, 10, False), "JEDEN_M10": ("tau", "za", 87, 10, False),
            # dokładka (Iteracja 96): rzadszy planista; _ct = cel z chwili planowania (ekstrapolowany liniowo), nie strumień z zadania
            "PARA_przed_M25": ("imp", "przed", 64, 25, False), "PARA_przed_M100": ("imp", "przed", 64, 100, False),
            "JEDEN_M25": ("tau", "za", 87, 25, False), "JEDEN_M100": ("tau", "za", 87, 100, False),
            "PARA_przed_M10_ct": ("imp", "przed", 64, 10, False, True), "PARA_przed_M25_ct": ("imp", "przed", 64, 25, False, True),
            "PARA_przed_M100_ct": ("imp", "przed", 64, 100, False, True)}
OUT = ROOT / "logs" / "E5"


class Learner5(E2.Learner):
    def __init__(s, kind, side, width, M=1, flag=False, ct=False):
        super().__init__(kind, side, width)
        s.M, s.flag, s.fb, s.ct = M, flag, None, ct
        if flag:
            s.net = mlp(16 + s.k * HIST, width, s.k)
            nn.init.zeros_(s.net[-1].weight)
            nn.init.zeros_(s.net[-1].bias)

    def plan(s, q, dq, qt, dqt, hist):
        if not s.flag:
            return super().plan(q, dq, qt, dqt, hist)
        fb = s.fb if s.fb is not None else torch.zeros_like(q)
        return torch.tanh(s.net(torch.cat([s.feat(q, dq, qt, dqt), 5 * fb, hist], 1)))

    @staticmethod
    def feat(q, dq, qt, dqt):
        return torch.cat([torch.sin(q), torch.cos(q), dq / 5, torch.sin(qt), torch.cos(qt), qt - q, dqt / 2], 1)


def make5(name, seed=0):
    torch.manual_seed(20_000 + 97 * seed + list(LEARNERS).index(name))
    return Learner5(*LEARNERS[name])


def run5(L, arm: Arm, q, dq, tgt, T, hist, gen=None, noise=0.0, pend="zero", override=None, rec=None, train=False, rate_pen=1e-2, raw_log=None):
    """Jak E2.run, plus: planista co L.M kroków (wiadomość trzymana), flaga zwrotna (L.flag), raw_log — wiadomość w każdym kroku."""
    M, flag, ct = getattr(L, "M", 1), getattr(L, "flag", False), getattr(L, "ct", False)
    p, d, n = arm.p, arm.p.delay, q.shape[0]
    queue = []
    for j in range(d):
        if pend == "zero":
            queue.append(torch.zeros(n, 2) if L.side == "za" else None)
            continue
        raw_j = hist[:, (HIST - d + j) * L.k : (HIST - d + j + 1) * L.k]
        qt_j, dqt_j = tgt(j - d)
        queue.append(L.law(raw_j, q, dq, qt_j, dqt_j) if L.side == "za" else (raw_j, qt_j, dqt_j))
    fbq, fb, held = [torch.zeros(n, 2) for _ in range(d)], torch.zeros(n, 2), None
    err, loss, up = torch.zeros(n), 0.0, None
    for t in range(T):
        if gen is not None:
            qo = q + noise * 0.002 * torch.randn(n, 2, generator=gen)
            dqo = dq + noise * 0.02 * torch.randn(n, 2, generator=gen)
        else:
            qo, dqo = q, dq
        qt, dqt = tgt(t)
        if flag:
            L.fb = fb
        if t % M == 0:
            t_k, qt_k, dqt_k = t, qt, dqt
        if override is not None:
            raw = override(t)
        elif held is None or t % M == 0:
            raw = held = L.plan(qo, dqo, qt, dqt, hist)
        else:
            raw = held
        if ct:  # prawo przy napędzie zna cel tylko z chwili planowania: nastawa + prędkość, ekstrapolacja liniowa
            qt, dqt = qt_k + dqt_k * (t - t_k) * p.dt, dqt_k
        if raw_log is not None:
            raw_log.append(raw)
        hist = torch.cat([hist[:, L.k :], raw], 1)
        queue.append(L.law(raw, qo, dqo, qt, dqt) if L.side == "za" else (raw, qt, dqt))
        e = queue.pop(0)
        if L.side == "za":
            u = e
        else:
            u = torch.zeros(n, 2) if e is None else L.law(e[0], qo, dqo, e[1], e[2])
            if flag:  # błąd nadążania względem nastawy, mierzony przy napędzie, wraca do planisty z opóźnieniem d
                fbq.append(torch.zeros(n, 2) if e is None else (e[1] + 0.5 * e[0][:, :2] - qo).detach())
                fb = fbq.pop(0)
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


E2.run = run5  # E2.train, E2.J_of, E2.adapt liczą odtąd przez pętlę z rzadkim planistą


def grid5(L, extra=False):
    tasks_ = {"static": E2.static_tasks(), "moving": E2.moving_tasks()}
    res = {}
    for d in E2.DELAYS:
        for b in E2.FRICS:
            arm = Arm(ArmParams(delay=d, bv=0.2 * b))
            for tn, task in tasks_.items():
                key = f"d{d}_b{b}_{tn}"
                res[key] = round(E2.J_of(L, arm, task).mean().item(), 5)
                if extra:
                    q0, tgt = task
                    n = q0.shape[0]
                    res[key + "_ciety"] = round(E2.J_of(L, arm, task, override=lambda t: torch.zeros(n, L.k)).mean().item(), 5)
                    log = []
                    with torch.no_grad():
                        run5(L, arm, q0.roll(1, 0), torch.zeros_like(q0), tgt, arm.p.T, torch.zeros(n, L.k * HIST),
                             gen=torch.Generator().manual_seed(4243), noise=arm.p.noise, raw_log=log)
                    res[key + "_atrapy"] = round(E2.J_of(L, arm, task, override=lambda t: log[t]).mean().item(), 5)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["train", "adapt"])
    ap.add_argument("--learner", default="PARA_przed_M10")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--steps", type=int, default=2400)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--tag", default="E5")
    ap.add_argument("--change", default="U4a")
    ap.add_argument("--no_grid", action="store_true")
    a = ap.parse_args()
    torch.set_num_threads(1)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    if a.cmd == "train":
        f = OUT / f"{a.tag}_{a.learner}_s{a.seed}.json"
        if f.exists():
            return
        L = make5(a.learner, a.seed)
        E2.train(L, sample_arms(16, 100), a.steps, a.lr, torch.Generator().manual_seed(1000 * a.seed + 10 + list(LEARNERS).index(a.learner)),
                 H=max(60, L.M))  # horyzont treningu ≥ przerwa planisty (M ≤ 60: bez zmian)
        val = sum(E2.J_of(L, arm, E2.static_tasks(4321)).mean().item() for arm in sample_arms(12, 200)) / 12
        out = {"learner": a.learner, "seed": a.seed, "steps": a.steps, "lr": a.lr, "params": sum(p.numel() for p in L.parameters()), "val_in": round(val, 5)}
        if not a.no_grid:
            out["grid"] = grid5(L, extra=a.learner == "PARA_przed_M10")
            torch.save(L.state_dict(), OUT / f"{a.tag}_{a.learner}_s{a.seed}.pt")
        out["total_s"] = round(time.perf_counter() - t0, 1)
        json.dump(out, open(f, "w"), indent=1)
        print(a.learner, a.seed, a.lr, out["val_in"], flush=True)
        return
    f = OUT / f"adapt_{a.learner}_{a.change}_s{a.seed}.json"
    if f.exists():
        return
    L = make5(a.learner, a.seed)
    L.load_state_dict(torch.load(OUT / f"{a.tag}_{a.learner}_s{a.seed}.pt"))
    thr = json.load(open(ROOT / "logs" / "E2" / "ref.json"))[a.change]["prog"]
    r = E2.adapt(L, a.change, a.seed, a.lr, thr)
    json.dump({"learner": a.learner, "seed": a.seed, "change": a.change, "lr": a.lr} | r, open(f, "w"), indent=1)
    print(a.learner, a.change, a.seed, r["proby_do_kryterium"], r["curve"][:3], flush=True)


if __name__ == "__main__":
    main()
