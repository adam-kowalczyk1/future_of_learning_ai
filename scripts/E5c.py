"""E5c (TYLKO symulacja) — ile punktów musi mieć plan rzadkiego planisty (co M kroków), gdy cel zna on tylko z „klipu”
8 przeszłych położeń co 100 ms; plan śledzony stałym wykonawcą PD przy napędzie wobec kawałka momentów bez pętli (plans/E5c.json).

UCZ_K: uczony planista → K punktów (przewidywane położenia celu w chwilach t_k + d + j·M/(K − 1)), wykonawca PD + grawitacja
       na liniowej interpolacji punktów (K = 1: stały punkt). KLAS_K: dopasowanie kwadratowe do klipu → K punktów, ten sam
       wykonawca. JEDEN_K: sieć tej samej wielkości co planista, w komputerze, K momentów na okno (każdy przez M/K kroków),
       bez pętli przy napędzie. BEZ_PLANU: PD na ostatnim widzianym położeniu celu.
Ciała jak E5b (C1: prawdziwy symulator; C2: So100Torque przez model świata, ocena w MuJoCo).

Użycie (logs/E5c/):
  E5c.py ref   --body C1 --M 100                       wzmocnienia wykonawcy (model nominalny / model świata) i próg po zmianie
  E5c.py train --body C1 --learner UCZ --K 4 --M 100 --seed 0 --lr 1e-3 [--steps 2400 --evals 2400,4800 --tag E5c --no_eval]
  E5c.py adapt --body C1 --learner UCZ --K 4 --M 100 --seed 0 --lr 1e-3
"""
import argparse
import importlib.util
import json
import math
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import torch
import torch.nn.functional as F
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("E5b", ROOT / "scripts" / "E5b.py")
E5b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E5b)
E2, mlp, n_params = E5b.E2, E5b.mlp, E5b.n_params

OUT = ROOT / "logs" / "E5c"
FAMILIES = ("UCZ", "JEDEN", "KLAS", "BEZ_PLANU", "KLAS_KW")
KS, CLIP, CLIP_DT, F_NEW = (1, 2, 4, 8), 8, 10, 1.5
BUDGET, UPDATES, FT_STEPS, CRIT, NOISE_SEED = 10, (1, 2, 3, 4, 6, 8), 200, 1.10, 4242


# ---------- zadania ----------
def tasks_c(body, n, seed, f=0.5, moving=True):
    """Zadania oceny: jak E5b (C1: A 0,4; C2: A 0,25), z wybraną częstotliwością celu."""
    g = torch.Generator().manual_seed(seed)
    nj, lo, hi = body.nj, body.lo, body.hi
    q0 = lo + (hi - lo) * torch.rand(n, nj, generator=g)
    if not moving:
        return q0, E2.static_target(lo + (hi - lo) * torch.rand(n, nj, generator=g))
    A = torch.full((n, nj), 0.4 if body.name == "C1" else 0.25)
    c = lo + A + (hi - lo - 2 * A) * torch.rand(n, nj, generator=g)
    return q0, E2.sine_target(c, A, torch.full((n, 1), f), 2 * math.pi * torch.rand(n, nj, generator=g))


def batch_tasks_c(body, B, gen, f_lo=0.2, f_hi=1.0, p_mov=0.5):
    lo, hi, nj = body.lo, body.hi, body.nj
    q = lo + (hi - lo) * torch.rand(B, nj, generator=gen)
    dq = 0.5 * torch.randn(B, nj, generator=gen)
    mov = (torch.rand(B, 1, generator=gen) < p_mov).float()
    A = mov * 0.5 * torch.rand(B, nj, generator=gen)
    c = lo + A + (hi - lo - 2 * A) * torch.rand(B, nj, generator=gen)
    return q, dq, E2.sine_target(c, A, f_lo + (f_hi - f_lo) * torch.rand(B, 1, generator=gen), 2 * math.pi * torch.rand(B, nj, generator=gen))


def clip(tgt, t):
    """8 przeszłych położeń celu co 100 ms: (n, CLIP, nj), [0] = najnowsze (t)."""
    return torch.stack([tgt(t - CLIP_DT * i)[0] for i in range(CLIP)], 1)


def knot_times(K, M, d):
    """Chwile punktów planu względem t_k (w krokach)."""
    return [d] if K == 1 else [d + j * M / (K - 1) for j in range(K)]


# ---------- planiści ----------
class Ucz(nn.Module):
    """Uczony planista: wejście stan + klip (względem ostatniego położenia celu), wyjście K punktów (przesunięcia od clip[0])."""
    kind = "UCZ"

    def __init__(s, body, K):
        super().__init__()
        s.K, s.nj = K, body.nj
        s.net = mlp(11 * body.nj, 64, K * body.nj)
        nn.init.zeros_(s.net[-1].weight)
        nn.init.zeros_(s.net[-1].bias)

    def inp(s, q, dq, c):
        return torch.cat([torch.sin(q), torch.cos(q), dq / 5, (c[:, 0] - q), (c[:, 1:] - c[:, :1]).flatten(1)], 1)

    def plan(s, q, dq, c, M, d):
        return c[:, :1] + s.net(s.inp(q, dq, c)).view(-1, s.K, s.nj)


class Jeden(Ucz):
    """Ta sama sieć (wielkość, wejście, rytm), ale wyjście = K momentów na okno, wykonywanych bez pętli przy napędzie."""
    kind = "JEDEN"

    def __init__(s, body, K):
        super().__init__(body, K)
        s.umax = body.umax

    def plan(s, q, dq, c, M, d):
        return s.umax * torch.tanh(s.net(s.inp(q, dq, c)).view(-1, s.K, s.nj))


class Klas:
    """Dopasowanie kwadratowe (stałe przyspieszenie) do klipu najmniejszymi kwadratami; K punktów z dopasowania."""
    kind = "KLAS"

    def __init__(s, K):
        s.K = K
        tau = -CLIP_DT * torch.arange(CLIP, dtype=torch.float32) * 0.01
        s.pinv = torch.linalg.pinv(torch.stack([torch.ones(CLIP), tau, tau**2], 1))  # (3, CLIP)

    def plan(s, q, dq, c, M, d):
        coef = torch.einsum("pc,ncj->npj", s.pinv, c)  # (n, 3, nj)
        ts = torch.tensor(knot_times(s.K, M, d)) * 0.01
        return coef[:, 0:1] + coef[:, 1:2] * ts[None, :, None] + coef[:, 2:3] * ts[None, :, None] ** 2


class KlasSin:
    """Klasyka znająca rodzaj ruchu celu: dopasowanie sinusoidy c + a·sin(ωτ) + b·cos(ωτ) do klipu (każdy staw osobno;
    ω z siatki 0–2 Hz co 0,01 Hz, dla każdego ω najmniejsze kwadraty), K punktów z dopasowania."""
    kind = "KLAS"

    def __init__(s, K):
        s.K = K
        s.tau = -CLIP_DT * torch.arange(CLIP, dtype=torch.float32) * 0.01
        s.om = 2 * math.pi * torch.linspace(0.0, 2.0, 201)
        Bs = torch.stack([torch.stack([torch.ones(CLIP), torch.sin(w * s.tau), torch.cos(w * s.tau)], 1) for w in s.om])  # (W, CLIP, 3)
        s.B, s.pinv = Bs, torch.linalg.pinv(Bs, rtol=1e-6)  # (W, 3, CLIP)

    def plan(s, q, dq, c, M, d):
        coef = torch.einsum("wpc,ncj->nwpj", s.pinv, c)  # (n, W, 3, nj)
        res = (torch.einsum("wcp,nwpj->nwcj", s.B, coef) - c[:, None]).pow(2).sum(2)  # (n, W, nj)
        best = res.argmin(1)  # (n, nj); przy remisie najmniejsze ω
        cf = torch.gather(coef, 1, best[:, None, None, :].expand(-1, 1, 3, -1))[:, 0]  # (n, 3, nj)
        om = s.om[best]  # (n, nj)
        ts = torch.tensor(knot_times(s.K, M, d)) * 0.01
        return cf[:, None, 0] + cf[:, None, 1] * torch.sin(om[:, None] * ts[None, :, None]) + cf[:, None, 2] * torch.cos(om[:, None] * ts[None, :, None])


class BezPlanu:
    kind = "BEZ_PLANU"
    K = 1

    def plan(s, q, dq, c, M, d):
        return c[:, :1]


def make(family, body, K, seed, M):
    if family == "KLAS":
        return KlasSin(K)
    if family == "KLAS_KW":
        return Klas(K)
    if family == "BEZ_PLANU":
        return BezPlanu()
    torch.manual_seed(70_000 + 97 * seed + 10 * K + FAMILIES.index(family) + 1000 * M)
    return (Ucz if family == "UCZ" else Jeden)(body, K)


# ---------- wykonawca przy napędzie i pętla ----------
def reference(W, t_rel, M, d):
    """Liniowa interpolacja punktów W (n, K, nj) w chwili t_rel (kroki od t_k); poza zakresem — skrajny punkt; prędkość z odcinka."""
    K = W.shape[1]
    if K == 1:
        return W[:, 0], torch.zeros_like(W[:, 0])
    kt = knot_times(K, M, d)
    if t_rel <= kt[0]:
        return W[:, 0], torch.zeros_like(W[:, 0])
    if t_rel >= kt[-1]:
        return W[:, -1], torch.zeros_like(W[:, 0])
    j = min(K - 2, int((t_rel - kt[0]) / (kt[1] - kt[0])))
    a = (t_rel - kt[j]) / (kt[j + 1] - kt[j])
    v = (W[:, j + 1] - W[:, j]) / ((kt[j + 1] - kt[j]) * 0.01)
    return W[:, j] + a * (W[:, j + 1] - W[:, j]), v


def rollout(L, plant, q, dq, tgt, T, d, M, ex, gen=None, noise=0.0, train=False, override=None, plans=None):
    """ex = (kp, kd, grav, umax): stały wykonawca PD przy napędzie. Plan z chwili t_k dociera do napędu po d krokach;
    przed pierwszym napęd daje 0. JEDEN: momenty z planu, odcinek j przez M/K kroków, bez pętli."""
    kp, kd, grav, umax = ex
    n, nj = q.shape
    sent, err, loss, up = [], torch.zeros(n), 0.0, None
    for t in range(T):
        if gen is not None:
            qo, dqo = q + noise * 0.002 * torch.randn(n, nj, generator=gen), dq + noise * 0.02 * torch.randn(n, nj, generator=gen)
        else:
            qo, dqo = q, dq
        if t % M == 0:
            W = override(t // M) if override is not None else L.plan(qo, dqo, clip(tgt, t), M, d)
            if plans is not None:
                plans.append(W.detach())
            sent.append(W)
        if t < d:
            u = torch.zeros(n, nj)
        else:
            i = (t - d) // M
            W, t_rel = sent[i], t - i * M
            if L.kind == "JEDEN":
                u = W[:, min(L.K - 1, (t_rel - d) * L.K // M)]
            else:
                qr, vr = reference(W, t_rel, M, d)
                u = (kp * (qr - qo) + kd * (vr - dqo) + grav(qr)).clamp(-umax, umax)
        q, dq = plant(q, dq, u)
        qn = tgt(t + 1)[0]
        err = err + (q - qn).abs().mean(1)
        if train:
            loss = loss + F.smooth_l1_loss(q, qn, beta=0.05)
            if up is not None:
                loss = loss + 1e-2 * ((u - up) / umax).pow(2).mean()
            up = u
    return torch.nan_to_num(err / T, nan=1e9, posinf=1e9), loss / T


def J_of(L, body, world, task, M, ex, override=None):
    q0, tgt = task
    with torch.no_grad():
        J, _ = rollout(L, body.plant(world, q0), q0, torch.zeros_like(q0), tgt, world.p.T, world.p.delay, M, ex,
                       gen=torch.Generator().manual_seed(NOISE_SEED), noise=world.p.noise, override=override)
    return J


def train_c(L, body, plants, steps, lr, gen, M, ex, B=256, ckpt=None, evals=(), on_eval=None, val=None, f_lo=0.2, f_hi=1.0, p_mov=0.5):
    params, val = list(L.parameters()), ({} if val is None else val)
    opt, start = torch.optim.Adam(params, lr), 0
    if ckpt is not None and ckpt.exists():
        c = torch.load(ckpt)
        L.load_state_dict(c["model"])
        opt.load_state_dict(c["opt"])
        gen.set_state(c["gen"])
        start = c["step"]
        val.update(c["val"])
    for i in range(start, steps):
        arm = plants[torch.randint(0, len(plants), (), generator=gen).item()]
        q, dq, tgt = batch_tasks_c(body, B, gen, f_lo, f_hi, p_mov)
        _, loss = rollout(L, body.plant(arm), q, dq, tgt, M + 10, body.delay_of(arm), M, ex, train=True)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        k = i + 1
        if on_eval is not None and k in evals:
            val[k] = on_eval()
        if ckpt is not None and k % 600 == 0 and k < steps:
            tmp = ckpt.with_suffix(".tmp")
            torch.save({"step": k, "model": L.state_dict(), "opt": opt.state_dict(), "gen": gen.get_state(), "val": val}, tmp)
            os.replace(tmp, ckpt)
    return L


def gravity_c(body):
    """C1: grawitacja z modelu (różniczkowalna). C2: mała sieć dopasowana do grawitacji z modelu MuJoCo (gravity_ff liczy po
    jednym mj_forward na próbkę i nie przepuszcza gradientu) — ta sama dla wszystkich rodzin i dla klasyki."""
    if body.name == "C1":
        return body.gravity()
    f = OUT / "grawitacja_C2.pt"
    net = mlp(12, 64, 6)
    if f.exists():
        net.load_state_dict(torch.load(f))
    else:
        g = torch.Generator().manual_seed(123)
        q = body.lo + (body.hi - body.lo) * torch.rand(30000, 6, generator=g)
        y = body.sim.gravity_ff(q)
        feats = lambda q: torch.cat([torch.sin(q), torch.cos(q)], 1)
        opt = torch.optim.Adam(net.parameters(), 3e-3)
        for i in range(6000):
            j = torch.randint(0, 30000, (1024,), generator=g)
            loss = F.mse_loss(net(feats(q[j])), y[j])
            opt.zero_grad()
            loss.backward()
            opt.step()
            if i == 4000:
                opt.param_groups[0]["lr"] = 1e-3
        OUT.mkdir(parents=True, exist_ok=True)
        torch.save(net.state_dict(), f)
    for p in net.parameters():
        p.requires_grad_(False)
    return lambda q: net(torch.cat([torch.sin(q), torch.cos(q)], 1))


def executor(body, M):
    k = json.load(open(OUT / f"ref_{body.name}_M{M}.json"))
    return k["kp"], k["kd"], gravity_c(body), body.umax


def eval_set(L, body, M, ex, extra=False):
    """J w zakresie opóźnień 4–6 (wszystkie tarcia C1) na celu ruchomym (główna) i nieruchomym (kontrola negatywna)."""
    res = {}
    for d in (4, 5, 6):
        for b in body.frics:
            w = body.world(d, b)
            for tn, task in (("moving", tasks_c(body, 30, 9998)), ("static", tasks_c(body, 30, 9997, moving=False))):
                key = f"d{d}_b{b}_{tn}"
                res[key] = round(J_of(L, body, w, task, M, ex).mean().item(), 5)
                if extra and tn == "moving":
                    q0, tg = task
                    plans = []
                    with torch.no_grad():  # atrapy: plany z epizodu o tym samym celu, start z sąsiedniego zadania
                        rollout(L, body.plant(w, q0.roll(1, 0)), q0.roll(1, 0), torch.zeros_like(q0), tg, w.p.T, d, M, ex,
                                gen=torch.Generator().manual_seed(NOISE_SEED + 1), noise=w.p.noise, plans=plans)
                    res[key + "_atrapy"] = round(J_of(L, body, w, task, M, ex, override=lambda k: plans[k]).mean().item(), 5)
    return res


def adapt(L, body, M, ex, seed, lr, thr):
    """Zmiana: cel szybszy (F_NEW Hz). Próby: epizody 3 s na celu F_NEW w prawdziwym świecie (d = 5); po próbach z UPDATES
    dostrajanie 200 kroków na celach 1,2–1,8 Hz (wszystkie ruchome) w modelu (C1: identyfikacja, C2: model świata)."""
    world, task = body.world(5, 1.0), tasks_c(body, 30, 9998, f=F_NEW)
    gen = torch.Generator().manual_seed(80_000 + 31 * seed + M)
    curve = [round(J_of(L, body, world, task, M, ex).mean().item(), 5)]
    for trial in range(1, BUDGET + 1):
        q0, tgt = tasks_c(body, 1, 90_000 + 97 * seed + trial, f=F_NEW)
        with torch.no_grad():
            rollout(L, body.plant(world, q0), q0, torch.zeros_like(q0), tgt, world.p.T, 5, M, ex, gen=gen, noise=world.p.noise)
        if trial in UPDATES and L.kind in ("UCZ", "JEDEN"):
            plant_id = body.identified_plant([], world) if body.name == "C2" else world  # zmienia się tylko cel: C1 symulator, C2 model świata
            train_c(L, body, [plant_id], FT_STEPS, lr, gen, M, ex, f_lo=F_NEW - 0.3, f_hi=F_NEW + 0.3, p_mov=1.0)
        curve.append(round(J_of(L, body, world, task, M, ex).mean().item(), 5))
    return {"curve": curve, "proby_do_kryterium": E2.trials_after(curve, thr), "prog": thr}


# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ref", "train", "adapt"])
    ap.add_argument("--body", default="C1")
    ap.add_argument("--learner", default="UCZ")
    ap.add_argument("--K", type=int, default=4)
    ap.add_argument("--M", type=int, default=100)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--steps", type=int, default=2400)
    ap.add_argument("--evals", default="")
    ap.add_argument("--tag", default="E5c")
    ap.add_argument("--no_eval", action="store_true")
    a = ap.parse_args()
    torch.set_num_threads(1)
    OUT.mkdir(parents=True, exist_ok=True)
    body, M, t0 = E5b.body_of(a.body, a.seed), a.M, time.perf_counter()
    if a.cmd == "ref":  # przed pilotem: wzmocnienia stałego wykonawcy (KLAS_8, model nominalny C1 / model świata C2) i próg
        f = OUT / f"ref_{a.body}_M{M}.json"
        if f.exists():
            return
        if a.body == "C2":  # model świata ziarna 0 E5b (ten sam proces co w E5b)
            body = E5b.body_of("C2", 0)
        like = body.world(5, 1.0) if a.body == "C1" else E5b.WMPlant(body.wm, 5)
        grav, L = gravity_c(body), KlasSin(8)
        tt = [tasks_c(body, 10, 555), tasks_c(body, 10, 556, moving=False)]
        cost = lambda kp, kd: sum(J_of(L, body, like, t, M, (kp, kd, grav, body.umax)).mean().item() for t in tt) / len(tt)
        (kp, kd), J, edge = E5b.tune(cost, body.kp_grid, body.kd_grid)
        ex = (kp, kd, grav, body.umax)
        J_new = J_of(L, body, body.world(5, 1.0), tasks_c(body, 30, 9998, f=F_NEW), M, ex).mean().item()
        json.dump({"kp": kp, "kd": kd, "J_strojenia": round(J, 5), "krawedz": edge, "J_KLAS8_sin_po_zmianie": round(J_new, 5),
                   "prog": round(CRIT * J_new, 5), "M": M}, open(f, "w"), indent=1)
        return
    ex = executor(body, M)
    stem = f"{a.tag}_{a.body}_{a.learner}_K{a.K}_M{M}_s{a.seed}"
    if a.cmd == "train":
        f = OUT / f"{stem}.json"
        if f.exists():
            return
        L = make(a.learner, body, a.K, a.seed, M)
        out = {"learner": a.learner, "body": a.body, "K": a.K, "M": M, "seed": a.seed, "lr": a.lr, "steps": a.steps}
        validate = lambda: round(sum(J_of(L, body, body.world(5, 1.0), t, M, ex).mean().item() for t in (tasks_c(body, 30, 4321), tasks_c(body, 30, 4322, moving=False))) / 2, 5)
        if a.learner in ("UCZ", "JEDEN"):
            gen, ck, val = torch.Generator().manual_seed(1000 * a.seed + 17 * a.K + FAMILIES.index(a.learner) + 7 * M), OUT / f"ckpt_{stem}.pt", {}
            train_c(L, body, body.train_plants(a.seed), a.steps, a.lr, gen, M, ex, ckpt=ck,
                    evals=tuple(int(x) for x in a.evals.split(",") if x), on_eval=validate, val=val)
            out |= {"params": n_params(L), "J_walidacja_po_krokach": val,
                    "koszt_z_gory": {"kroki_treningu": a.steps, "partia": 256, "horyzont": M + 10, "kroki_symulacji": a.steps * 256 * (M + 10),
                                     "epizody_eksploracji_prawdziwe": E5b.BodyC2.N_EXPLORE if a.body == "C2" else 0}}
            if not a.no_eval:
                torch.save(L.state_dict(), OUT / f"{stem}.pt")
        out["J_walidacja"] = validate()
        if not a.no_eval:
            out["oceny"] = eval_set(L, body, M, ex, extra=a.learner == "UCZ")
        out["czas_s"] = round(time.perf_counter() - t0, 1)
        json.dump(out, open(f, "w"), indent=1)
        (OUT / f"ckpt_{stem}.pt").unlink(missing_ok=True)
        print(stem, out["J_walidacja"], out["czas_s"], flush=True)
        return
    f = OUT / f"adapt_{stem}.json"
    if f.exists():
        return
    L = make(a.learner, body, a.K, a.seed, M)
    if a.learner in ("UCZ", "JEDEN"):
        L.load_state_dict(torch.load(OUT / f"{stem}.pt"))
    r = adapt(L, body, M, ex, a.seed, a.lr, json.load(open(OUT / f"ref_{a.body}_M{M}.json"))["prog"])
    json.dump({"learner": a.learner, "body": a.body, "K": a.K, "M": M, "seed": a.seed} | r | {"czas_s": round(time.perf_counter() - t0, 1)}, open(f, "w"), indent=1)
    print("adapt", stem, r["proby_do_kryterium"], r["curve"][:3], flush=True)


if __name__ == "__main__":
    main()
