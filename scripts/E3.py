"""E3 — zapis położenia a liczba prób po zmianie geometrii i napędu (T30, T30b, T-5). TYLKO symulacja, ramię 2-członowe.

Zadanie: końcówką ramienia (kinematyka prosta l1 = 0,12, l2 = 0,14 + położenie bazy w układzie świata) dojść do celu w XY.
Koszt J: średnia odległość końcówki od celu [m]. Uczniowie różnią się tylko zapisem położenia na wejściu (propriocepcja
wspólna: sin, cos, prędkości stawów, historia 10 wysłanych momentów); wszyscy liczą moment za opóźnieniem (5 kroków).
  R_abs     XY celu i XY końcówki w układzie świata         R_rel  wektor końcówka → cel
  R_skrot   R_rel + XY bezwzględne                           R_pop  populacja 36 „komórek miejsca” (cel i końcówka)
  R_pop_pom kod populacyjny bez ciągłości (pola przestrzeni z losowo przypisanym kodem innego pola)
  R_dwu     część zadaniowa (wektor → 2 liczby) + osobna mapa ciała (propriocepcja + 2 liczby → moment), bez celu
  KLASYKA   kinematyka odwrotna → PD z kompensacją i predyktorem (scripts/E2.py: Classic)
Warunki: A0 bez zmiany; G1 nowy rejon celów; G2 baza przesunięta o 6 cm; D1 napęd stawu 1 × 0,5; C = G1 + D1.
Adaptacja: uczeń uczy się WYŁĄCZNIE na celach i stanach z prób, które przeszedł (gradient przez model z identyfikacji).

  E3.py train --learner R_rel --seed 0 [--lr 3e-3 --steps 2400 --tag E3 --no_eval]  → logs/E3/<tag>_<uczeń>_s<z>.{json,pt}
  E3.py adapt --learner R_rel --seed 0 --cond G1                                     → logs/E3/adapt_<uczeń>_<war>_s<z>.json
  E3.py ref --cond G1                                                                → logs/E3/ref_<war>.json (wyrocznia)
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
from src.learning.sysid import identify
from src.learning.world_model import mlp
from src.sim.arm import HI, LO, Arm, ArmParams


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E2, E1 = _load("E2"), _load("E1")
HIST, UMAX, NOISE_SEED = 10, ArmParams().umax, 4242
L1, L2 = ArmParams().l1, ArmParams().l2
REGION = {"A": (95.0, 175.0), "B": (5.0, 85.0)}
RMIN, RMAX = 0.17, 0.24
COND = {"A0": ("A", None, (0.0, 0.0)), "G1": ("B", None, (0.0, 0.0)), "G2": ("A", None, (0.06, 0.0)),
        "D1": ("A", "U1", (0.0, 0.0)), "C": ("B", "U1", (0.0, 0.0))}
LEARNERS = {"R_abs": 4, "R_rel": 2, "R_skrot": 6, "R_pop": 72, "R_pop_pom": 72, "R_dwu": 2, "R_rff": 72}  # R_rff: dokładka, Iteracja 96
BUDGET, SUSTAIN, K_STEPS, TOL = 10, 3, 40, 0.25
BOX = (-0.30, 0.36, -0.06, 0.30)  # x0, x1, y0, y1 — przestrzeń robocza z zapasem na przesunięcie bazy
OUT = ROOT / "logs" / "E3"


def fk(q, base):
    return torch.stack([L1 * torch.cos(q[:, 0]) + L2 * torch.cos(q[:, 0] + q[:, 1]) + base[0],
                        L1 * torch.sin(q[:, 0]) + L2 * torch.sin(q[:, 0] + q[:, 1]) + base[1]], 1)


def sample_targets(n, region, base, gen):
    """Cele osiągalne: losowe konfiguracje w zakresie stawów, przyjęte, gdy końcówka leży w rejonie (kąt, promień)."""
    lo, hi, out = *REGION[region], []
    while sum(len(x) for x in out) < n:
        q = LO + (HI - LO) * torch.rand(4 * n, 2, generator=gen)
        p = fk(q, (0.0, 0.0))
        ang, r = torch.rad2deg(torch.atan2(p[:, 1], p[:, 0])), p.norm(dim=1)
        out.append(p[(ang >= lo) & (ang <= hi) & (r >= RMIN) & (r <= RMAX)])
    return torch.cat(out)[:n] + torch.tensor(base)


def tasks3(n, cond, gen):
    region, _, base = COND[cond]
    return LO + (HI - LO) * torch.rand(n, 2, generator=gen), sample_targets(n, region, base, gen)


def test_set(cond):
    return tasks3(30, cond, torch.Generator().manual_seed(9997))


def world(cond):
    return E1.FaultArm(COND[cond][1])


# ---------- zapisy położenia ----------
GX = torch.linspace(BOX[0], BOX[1], 6)
GY = torch.linspace(BOX[2], BOX[3], 6)
CENTERS = torch.stack(torch.meshgrid(GX, GY, indexing="ij"), -1).reshape(-1, 2)
SIGMA = 0.08
NB = 24


def pop_code(p):
    return torch.exp(-((p[:, None, :] - CENTERS[None]) ** 2).sum(-1) / (2 * SIGMA**2))


def bin_centers():
    xs = BOX[0] + (torch.arange(NB) + 0.5) * (BOX[1] - BOX[0]) / NB
    ys = BOX[2] + (torch.arange(NB) + 0.5) * (BOX[3] - BOX[2]) / NB
    return torch.stack(torch.meshgrid(xs, ys, indexing="ij"), -1).reshape(-1, 2)


class Learner(nn.Module):
    def __init__(s, kind, seed):
        super().__init__()
        torch.manual_seed(30_000 + 97 * seed + list(LEARNERS).index(kind))
        s.kind, prop = kind, 6 + 2 * HIST
        if kind == "R_dwu":
            s.task, s.body = mlp(2, 32, 2), mlp(prop + 2, 64, 2)
        else:
            s.net = mlp(prop + LEARNERS[kind], 64, 2)
        if kind == "R_pop_pom":  # stała permutacja pól: miejsce → kod środka innego, losowego pola
            perm = torch.randperm(NB * NB, generator=torch.Generator().manual_seed(40_000 + seed))
            s.register_buffer("scr", bin_centers()[perm])
        if kind == "R_rff":  # losowe cechy Fouriera: to samo jądro co populacja (szerokość σ√2), ale każda cecha globalna
            g = torch.Generator().manual_seed(41_000 + seed)
            s.register_buffer("W", torch.randn(2, 36, generator=g) / (SIGMA * 2**0.5))
            s.register_buffer("b", 2 * torch.pi * torch.rand(36, generator=g))

    def code(s, p):
        if s.kind == "R_pop":
            return pop_code(p)
        if s.kind == "R_rff":
            return torch.cos(p @ s.W + s.b)
        ix = ((p[:, 0] - BOX[0]) / (BOX[1] - BOX[0]) * NB).long().clamp(0, NB - 1)
        iy = ((p[:, 1] - BOX[2]) / (BOX[3] - BOX[2]) * NB).long().clamp(0, NB - 1)
        return pop_code(s.scr[ix * NB + iy])

    def act(s, q, dq, hist, hand, tgt):
        prop = torch.cat([torch.sin(q), torch.cos(q), dq / 5, hist], 1)
        rel, k = (tgt - hand) / 0.25, s.kind
        if k == "R_dwu":
            v = s.task(rel)  # kanał 2 liczb bez nasycenia (z tanh 1 z 2 ziaren pilota się nie uczyło)
            return UMAX * torch.tanh(s.body(torch.cat([prop, v], 1)))
        f = {"R_abs": lambda: torch.cat([tgt, hand], 1) / 0.25, "R_rel": lambda: rel,
             "R_skrot": lambda: torch.cat([rel, tgt / 0.25, hand / 0.25], 1),
             "R_pop": lambda: torch.cat([s.code(tgt), s.code(hand)], 1), "R_pop_pom": lambda: torch.cat([s.code(tgt), s.code(hand)], 1),
             "R_rff": lambda: torch.cat([s.code(tgt), s.code(hand)], 1)}[k]()
        return UMAX * torch.tanh(s.net(torch.cat([prop, f], 1)))


class ClassicIK:
    """Kinematyka odwrotna (gałąź w zakresie stawów, najbliższa stanowi startowemu) → E2.Classic za opóźnieniem."""

    def __init__(s, kp, kd, model, base):
        s.C, s.base, s.qt = E2.Classic(kp, kd, model, "za"), torch.tensor(base), None

    def reset(s):
        s.qt = None

    def ik(s, q, tgt):
        p = tgt - s.base
        c2 = ((p**2).sum(1) - L1**2 - L2**2) / (2 * L1 * L2)
        sols = []
        for sgn in (1.0, -1.0):
            q2 = sgn * torch.acos(c2.clamp(-1, 1))
            q1 = torch.atan2(p[:, 1], p[:, 0]) - torch.atan2(L2 * torch.sin(q2), L1 + L2 * torch.cos(q2))
            sols.append(torch.stack([q1, q2], 1))
        a, b = sols
        bad = lambda x: ((x < LO) | (x > HI)).any(1).float() * 10
        da, db = (a - q).abs().sum(1) + bad(a), (b - q).abs().sum(1) + bad(b)
        return torch.where((da <= db)[:, None], a, b)

    def act(s, q, dq, hist, hand, tgt):
        if s.qt is None:
            s.qt = s.ik(q, tgt)
        return UMAX * s.C.plan(q, dq, s.qt, torch.zeros_like(q), hist)


# ---------- pętla symulacji ----------
def run3(P, arm, base, q, tgt, T, hist, gen=None, noise=0.0, pend="zero", rec=None, train=False, dq=None):
    """Moment za opóźnieniem (jak NN w E2). Zwraca (J [m] na epizod, strata). rec: (q_obs, dq_obs, bufor, u) dla identyfikacji."""
    p, d, n = arm.p, arm.p.delay, q.shape[0]
    dq = torch.zeros_like(q) if dq is None else dq
    queue = [torch.zeros(n, 2) if pend == "zero" else UMAX * hist[:, (HIST - d + j) * 2 : (HIST - d + j + 1) * 2] for j in range(d)]
    err, loss, up = torch.zeros(n), 0.0, None
    for _ in range(T):
        if gen is not None:
            qo, dqo = q + noise * 0.002 * torch.randn(n, 2, generator=gen), dq + noise * 0.02 * torch.randn(n, 2, generator=gen)
        else:
            qo, dqo = q, dq
        u = P.act(qo, dqo, hist, fk(qo, base), tgt).clamp(-UMAX, UMAX)
        if rec is not None:
            rec.append((qo, dqo, UMAX * hist, u))
        hist = torch.cat([hist[:, 2:], u / UMAX], 1)
        queue.append(u)
        ua = queue.pop(0)
        for _ in range(p.sub):
            dq = (dq + p.dt / p.sub * arm.accel(q, dq, ua)).clamp(-100, 100)
            q = q + p.dt / p.sub * dq
        e = fk(q, base) - tgt
        err = err + e.norm(dim=1)
        if train:
            loss = loss + F.smooth_l1_loss(e, torch.zeros_like(e), beta=0.01) + 1e-3 * (u / UMAX).pow(2).mean()
            if up is not None:
                loss = loss + 1e-2 * ((u - up) / UMAX).pow(2).mean()
            up = u
    return torch.nan_to_num(err / T, nan=1e9, posinf=1e9), loss / T


def J3(P, cond, arm=None):
    q0, tg = test_set(cond)
    if isinstance(P, ClassicIK):
        P.reset()
    with torch.no_grad():
        J, _ = run3(P, arm or world(cond), COND[cond][2], q0, tg, ArmParams().T, torch.zeros(30, 2 * HIST),
                    gen=torch.Generator().manual_seed(NOISE_SEED), noise=1.0)
    return round(J.mean().item(), 5)


def train3(P, arm, cond, steps, lr, gen, params=None, starts=None, B=256, H=60):
    """starts=None: starty losowe i cele z rozkładu warunku (trening z góry, wyrocznia). starts=(q, dq, hist, tgt): uczenie
    tylko na stanach i celach z przebytych prób (adaptacja)."""
    opt = torch.optim.Adam(params or P.parameters(), lr)
    base = COND[cond][2]
    for _ in range(steps):
        if starts is None:
            q, tgt = tasks3(B, cond, gen)
            dq = 0.5 * torch.randn(B, 2, generator=gen)
            hold = torch.rand(B, 1, generator=gen) < 0.3
            tgt = torch.where(hold, fk(q, base) + 0.01 * torch.randn(B, 2, generator=gen), tgt)
            hist = (0.2 * torch.randn(B, 2 * HIST, generator=gen)).clamp(-1, 1)
        else:
            i = torch.randint(0, len(starts[0]), (min(B, 64),), generator=gen)
            q, dq, hist, tgt = (x[i] for x in starts)
        _, loss = run3(P, arm, base, q, tgt, H, hist, pend="hist", train=True, dq=dq)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(params or P.parameters(), 1.0)
        opt.step()
    return P


def tune_ik(model, base, gen_seed=557, kps=None, kds=None, max_ext=4):
    """Siatka domknięta (K_P, K_D) dla ClassicIK w modelu, na 10 zadaniach rejonu A."""
    q0, tg = tasks3(10, "A0", torch.Generator().manual_seed(gen_seed))
    tg = tg + torch.tensor(base)
    kps, kds, cache = list(kps or [2.0, 4.0, 8.0, 16.0, 32.0]), list(kds or [0.1, 0.2, 0.4, 0.8, 1.6]), {}

    def cost(kp, kd):
        if (kp, kd) not in cache:
            with torch.no_grad():
                cache[(kp, kd)] = run3(ClassicIK(kp, kd, model, base), model, base, q0, tg, ArmParams().T, torch.zeros(10, 2 * HIST))[0].mean().item()
        return cache[(kp, kd)]

    for _ in range(max_ext + 1):
        best = min(((a, b) for a in kps for b in kds), key=lambda x: cost(*x))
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
    return best


def threshold(cond):
    jc, ja = (json.load(open(OUT / f"ref_{c}.json"))["J_ref"] for c in (cond, "A0"))
    return round(jc + TOL * ja, 5)


def adapt3(name, seed, cond, lr):
    """Próby po zmianie: losowy cel z warunku; po każdej próbie identyfikacja (najmniejsze kwadraty) i 40 kroków gradientu
    przez model na stanach i celach z przebytych prób. R_dwu przy zmianie napędu (D1, C) douczą tylko mapę ciała."""
    arm, base = world(cond), COND[cond][2]
    gen = torch.Generator().manual_seed(60_000 + 31 * seed + list(COND).index(cond))
    if name == "KLASYKA":
        k = json.load(open(OUT / "klasyka_nominal.json"))
        P = ClassicIK(k["kp"], k["kd"], Arm(), base)
    else:
        P = Learner(name, seed)
        P.load_state_dict(torch.load(OUT / f"E3_{name}_s{seed}.pt"))
    params = list(P.body.parameters()) if name == "R_dwu" and COND[cond][1] else None
    curve, data, S, t0 = [J3(P, cond, arm)], [], [], time.perf_counter()
    for _ in range(BUDGET):
        q0, tg = tasks3(1, cond, gen)
        rec = []
        if isinstance(P, ClassicIK):
            P.reset()
        with torch.no_grad():
            run3(P, arm, base, q0, tg, ArmParams().T, torch.zeros(1, 2 * HIST), gen=gen, noise=1.0, rec=rec)
        data.extend(rec)
        S.append((torch.cat([r[0] for r in rec]), torch.cat([r[1] for r in rec]), torch.cat([r[2] for r in rec]) / UMAX, tg.repeat(len(rec), 1)))
        model, _ = identify(data, arm.p)
        if name == "KLASYKA":
            kp, kd = tune_ik(model, base, kps=[P.C.kp / 2, P.C.kp, P.C.kp * 2], kds=[P.C.kd / 2, P.C.kd, P.C.kd * 2])
            P = ClassicIK(kp, kd, model, base)
        else:
            starts = tuple(torch.cat([s[i] for s in S]) for i in range(4))
            train3(P, model, cond, K_STEPS, lr, gen, params=params, starts=starts)
        curve.append(J3(P, cond, arm))
    thr = threshold(cond)
    return {"curve": curve, "proby_do_kryterium": E2.trials_after(curve, thr), "prog": thr, "czas_s": round(time.perf_counter() - t0, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["train", "adapt", "ref", "klasyka"])
    ap.add_argument("--learner", default="R_rel")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--cond", default="G1")
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--steps", type=int, default=2400)
    ap.add_argument("--tag", default="E3")
    ap.add_argument("--no_eval", action="store_true")
    a = ap.parse_args()
    torch.set_num_threads(1)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    if a.cmd == "ref":  # wyrocznia: R_rel uczony przez prawdziwy symulator na rozkładzie warunku
        f = OUT / f"ref_{a.cond}.json"
        if not f.exists():
            P = train3(Learner("R_rel", 0), world(a.cond), a.cond, 2400, a.lr, torch.Generator().manual_seed(91_000 + list(COND).index(a.cond)))
            json.dump({"cond": a.cond, "J_ref": J3(P, a.cond)}, open(f, "w"), indent=1)
        return
    if a.cmd == "klasyka":  # strojenie nominalne raz (model zdrowy, baza w zerze)
        f = OUT / "klasyka_nominal.json"
        if not f.exists():
            kp, kd = tune_ik(Arm(), (0.0, 0.0))
            json.dump({"kp": kp, "kd": kd, "J": {c: J3(ClassicIK(kp, kd, Arm(), COND[c][2]), c) for c in COND}}, open(f, "w"), indent=1)
        return
    if a.cmd == "train":
        f = OUT / f"{a.tag}_{a.learner}_s{a.seed}.json"
        if f.exists():
            return
        P = train3(Learner(a.learner, a.seed), Arm(), "A0", a.steps, a.lr, torch.Generator().manual_seed(1000 * a.seed + list(LEARNERS).index(a.learner)))
        q0, tg = tasks3(30, "A0", torch.Generator().manual_seed(4321))  # walidacja do strojenia lr (nie zadania testowe)
        with torch.no_grad():
            val = run3(P, Arm(), (0.0, 0.0), q0, tg, ArmParams().T, torch.zeros(30, 2 * HIST), gen=torch.Generator().manual_seed(NOISE_SEED), noise=1.0)[0].mean().item()
        out = {"learner": a.learner, "seed": a.seed, "lr": a.lr, "steps": a.steps, "params": sum(p.numel() for p in P.parameters()), "val": round(val, 5)}
        if not a.no_eval:
            out["zero_shot"] = {c: J3(P, c) for c in COND}
            torch.save(P.state_dict(), OUT / f"{a.tag}_{a.learner}_s{a.seed}.pt")
        out["czas_s"] = round(time.perf_counter() - t0, 1)
        json.dump(out, open(f, "w"), indent=1)
        print(a.learner, a.seed, a.lr, out["val"], out.get("zero_shot"), flush=True)
        return
    f = OUT / f"adapt_{a.learner}_{a.cond}_s{a.seed}.json"
    if f.exists():
        return
    r = adapt3(a.learner, a.seed, a.cond, a.lr)
    json.dump({"learner": a.learner, "seed": a.seed, "cond": a.cond} | r, open(f, "w"), indent=1)
    print(a.learner, a.cond, a.seed, r["proby_do_kryterium"], r["curve"][:3], r["curve"][-1], r["czas_s"], flush=True)


if __name__ == "__main__":
    main()
