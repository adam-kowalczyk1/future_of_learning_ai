"""E5b (TYLKO symulacja) — trzy sposoby łączenia wolnego planisty z szybkim wykonawcą przy napędzie (plans/E5b.json).

OSOBNO: wykonawca uczony sam, nadzorem, na losowych poleceniach czytelnych (q_ref, dq_ref, log K_P, log K_D, moment
wyprzedzający; naśladuje prawo impedancji), potem planista uczony zadaniem przez zamrożonego wykonawcę.
RAZEM_pelne: wspólny trening od początku, łącze = uczony wektor (5 liczb na staw), pełny gradient.
RAZEM_odciete: jak wyżej, ale gradient odcięty na łączu; planista uczy się celem pomocniczym (cel w 5 chwilach okna trzymania).
WYKONAWCA_SAM: ten sam wykonawca bez planisty (cel z chwili planowania + wiek). JEDEN: jedna sieć o liczbie parametrów pary,
za opóźnieniem, wywoływana co M1 kroków (ten sam budżet mnożeń na sekundę), moment trzymany. KLASYKA: PD + grawitacja przy
napędzie, cel z chwili planowania ekstrapolowany liniowo.
Równa informacja: cel (q*, dq*) powstaje w komputerze tylko co M kroków (t_k); przy napędzie jest dostępny od t_k + d.
Ciała: C1 = src/sim/arm.py (trening przez prawdziwy, różniczkowalny symulator; fizyka i opóźnienie 4–6 losowane jak w E2);
C2 = So100Torque (trening przez nauczony model świata, ocena i próby w MuJoCo) — patrz BodyC2.

Użycie (wyniki w logs/E5b/):
  E5b.py ref   --body C1 --M 10                    klasyka strojona w prawdziwym świecie po zmianie → próg kryterium
  E5b.py train --body C1 --learner OSOBNO --M 10 --seed 0 --lr 1e-3 [--steps 2400 --tag E5b --no_eval]
  E5b.py adapt --body C1 --learner OSOBNO --M 10 --seed 0 --lr 1e-3
  E5b.py swap  --body C1 --learner OSOBNO --M 10 --seed 0      planista z ziarna z + wykonawca z ziarna z+1 (mod 12)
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
from src.learning.sysid import identify
from src.learning.world_model import mlp
from src.sim.arm import HI, LO, Arm, ArmParams
from src.sim.arm_dr import sample_arms

spec = importlib.util.spec_from_file_location("E2", ROOT / "scripts" / "E2.py")
E2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E2)

OUT = ROOT / "logs" / "E5b"
LEARNERS = ("OSOBNO", "RAZEM_pelne", "RAZEM_odciete", "WYKONAWCA_SAM", "JEDEN", "KLASYKA")
PAIRS = ("OSOBNO", "RAZEM_pelne", "RAZEM_odciete")
DELAYS = (0, 2, 4, 5, 6, 7, 8, 9)
BUDGET, SUSTAIN, UPDATES, FT_STEPS, CRIT, D_NEW = 10, 3, (1, 2, 3, 4, 6, 8), 200, 1.10, 8
W_PLAN, W_EXEC, NOISE_SEED = 64, 32, 4242


def feat(q, dq, qt, dqt):
    return torch.cat([torch.sin(q), torch.cos(q), dq / 5, torch.sin(qt), torch.cos(qt), qt - q, dqt / 2], 1)


def n_params(m):
    return sum(p.numel() for p in m.parameters())


# ---------- ciała ----------
class BodyC1:
    name, nj, umax, kp0, kd0, lo, hi, frics = "C1", 2, ArmParams().umax, E2.KP, E2.KD, LO, HI, (0.45, 1.0, 1.8)
    kp_grid, kd_grid = (12.0, 24.0, 48.0, 96.0, 192.0), (0.4, 0.8, 1.6, 3.2, 6.4)
    w_exec = 32  # szerokość wykonawcy, ta sama we wszystkich rodzinach (pilot: naśladowanie prawa 0,002 po 20 000 krokach)

    def train_plants(s, seed):
        return sample_arms(16, 100)  # jak E2 i E5: te same ramiona treningowe (masy, tarcia, opóźnienie 4–6)

    def plant(s, arm, q0=None):
        p = arm.p

        def f(q, dq, u):
            for _ in range(p.sub):
                dq = (dq + p.dt / p.sub * arm.accel(q, dq, u)).clamp(-100, 100)
                q = q + p.dt / p.sub * dq
            return q, dq

        return f

    def delay_of(s, arm):
        return arm.p.delay

    def world(s, delay=5, fric=1.0):
        return Arm(ArmParams(delay=delay, bv=0.2 * fric))

    def eval_tasks(s):
        return {"static": E2.static_tasks(), "moving": E2.moving_tasks()}

    def tune_tasks(s, kind):
        return E2.moving_tasks(10, 555) if kind == "moving" else E2.static_tasks(555)

    def trial_task(s, gen):
        A = torch.full((1, 2), 0.4)
        q0 = LO + (HI - LO) * torch.rand(1, 2, generator=gen)
        c = LO + A + (HI - LO - 2 * A) * torch.rand(1, 2, generator=gen)
        return q0, E2.sine_target(c, A, torch.full((1, 1), 0.5), 2 * math.pi * torch.rand(1, 2, generator=gen))

    def gravity(s):
        return Arm().gravity

    def identified_plant(s, rec, world):
        arm_id, _ = identify(rec, world.p, max_delay=0)
        return arm_id


class WMPlant:
    """Obiekt C2 do treningu: nauczony model świata (bez opóźnienia — opóźnienie robi pętla rollout) + parametry epizodu."""

    def __init__(s, wm, delay):
        from src.sim.so100 import So100Params
        s.wm, s.p = wm, So100Params(delay=delay)


class WM(nn.Module):
    """Zespół MLP: (sin q, cos q, dq/5, u) → (Δq, Δdq) / ostd na krok sterowania 10 ms; średnia zespołu."""

    def __init__(s, nj=6, k=3, w=128):
        super().__init__()
        s.nj, s.models = nj, nn.ModuleList([mlp(4 * nj, w, 2 * nj) for _ in range(k)])
        s.register_buffer("ostd", torch.ones(2 * nj))

    def step(s, q, dq, u):
        f = torch.cat([torch.sin(q), torch.cos(q), dq / 5, u], 1)
        d = torch.stack([m(f) for m in s.models]).mean(0) * s.ostd
        return q + d[:, : s.nj], (dq + d[:, s.nj :]).clamp(-20, 20)


class BodyC2:
    """So100Torque (MuJoCo, 6 stawów, moment / 3,5 N·m). Trening: model świata z eksploracji (WM, ten sam dla wszystkich
    uczniów ziarna); ocena, próby i strojenie klasyki: prawdziwe MuJoCo (opóźnienie w pętli rollout, obiekt bez opóźnienia)."""
    name, nj, umax, kp0, kd0, frics = "C2", 6, 1.0, 2.8, 0.6, (1.0,)
    kp_grid, kd_grid = (0.7, 1.4, 2.8, 5.6, 11.2), (0.15, 0.3, 0.6, 1.2, 2.4)
    w_exec = 64  # zmiana po pilocie: przy 32 naśladowanie prawa dla 6 stawów 0,038, przy 64 0,0045 (20 000 kroków); równa we wszystkich rodzinach
    N_EXPLORE = 60

    def __init__(s):
        from src.sim.so100 import So100Params, So100Torque
        s.sim = So100Torque(So100Params(delay=0), threads=1)
        s.lo, s.hi, s.wm = s.sim.lo, s.sim.hi, None

    def world(s, delay=5, fric=1.0):
        from src.sim.so100 import So100Params
        return _MjWorld(s.sim, So100Params(delay=delay))

    def plant(s, obj, q0=None):
        if isinstance(obj, WMPlant):
            return obj.wm.step
        return mj_plant(s.sim, q0)

    def delay_of(s, obj):
        return obj.p.delay

    def train_plants(s, seed):
        return [WMPlant(s.wm, d) for d in (4, 5, 6)]

    def _tasks(s, n, gen, moving):
        q0 = s.lo + (s.hi - s.lo) * torch.rand(n, 6, generator=gen)
        if not moving:
            return q0, E2.static_target(s.lo + (s.hi - s.lo) * torch.rand(n, 6, generator=gen))
        A = torch.full((n, 6), 0.25)
        c = s.lo + A + (s.hi - s.lo - 2 * A) * torch.rand(n, 6, generator=gen)
        return q0, E2.sine_target(c, A, torch.full((n, 1), 0.5), 2 * math.pi * torch.rand(n, 6, generator=gen))

    def eval_tasks(s):
        return {"static": s._tasks(30, torch.Generator().manual_seed(9997), False), "moving": s._tasks(30, torch.Generator().manual_seed(9998), True)}

    def tune_tasks(s, kind):
        return s._tasks(10, torch.Generator().manual_seed(555), kind == "moving")

    def trial_task(s, gen):
        return s._tasks(1, gen, True)

    def gravity(s):
        return s.sim.gravity_ff

    def identified_plant(s, rec, world):
        return WMPlant(s.wm, world.p.delay)  # zmiana opóźnienia nie zmienia obiektu: dostrajanie w tym samym modelu świata

    def explore(s, n, gen):
        """Eksploracja na prawdziwym So100Torque (bez opóźnienia): PD o losowych wzmocnieniach do celów nieruchomych i ruchomych
        + szum akcji AR(1); zwraca przejścia (obs, u) → (Δobs)."""
        q0, tgt = s._tasks(n, gen, False)
        _, tgm = s._tasks(n, gen, True)
        mov = torch.rand(n, 1, generator=gen) < 0.5
        kp, kd = 0.5 + 4 * torch.rand(n, 6, generator=gen), 0.1 + 1.0 * torch.rand(n, 6, generator=gen)
        f, q, dq, eps, X = mj_plant(s.sim, q0), q0.clone(), torch.zeros(n, 6), torch.zeros(n, 6), []
        for t in range(s.sim.p.T):
            qo, dqo = q + 0.002 * torch.randn(n, 6, generator=gen), dq + 0.02 * torch.randn(n, 6, generator=gen)
            qt, dqt = (torch.where(mov, a, b) for a, b in zip(tgm(t), tgt(t)))
            eps = 0.9 * eps + 0.15 * torch.randn(n, 6, generator=gen)
            u = (kp * (qt - qo) + kd * (dqt - dqo) + eps).clamp(-1, 1)
            q, dq = f(q, dq, u)
            X.append(torch.cat([qo, dqo, u], 1))
        X = torch.stack(X)  # (T, n, 18); przejście t → t+1 między kolejnymi obserwacjami
        return {"x": X[:-1].reshape(-1, 18), "y": (X[1:, :, :12] - X[:-1, :, :12]).reshape(-1, 12)}

    def fit_wm(s, D, gen, steps=3000, B=512):
        wm = WM()
        wm.ostd = D["y"].std(0) + 1e-6
        for m in wm.models:
            opt = torch.optim.Adam(m.parameters(), 1e-3)
            for _ in range(steps):
                i = torch.randint(0, len(D["x"]), (B,), generator=gen)
                x = D["x"][i]
                f = torch.cat([torch.sin(x[:, :6]), torch.cos(x[:, :6]), x[:, 6:12] / 5, x[:, 12:]], 1)
                loss = F.mse_loss(m(f), D["y"][i] / wm.ostd)
                opt.zero_grad()
                loss.backward()
                opt.step()
        return wm, loss.item()


class _MjWorld:
    def __init__(s, sim, p):
        s.sim, s.p = sim, p


def mj_plant(sim, q0):
    """Prawdziwe MuJoCo dla partii epizodów: f(q, dq, u) → (q, dq) po 10 ms (5 kroków fizyki); start z q0, prędkość 0."""
    import mujoco
    import numpy as np
    n = q0.shape[0]
    datas = [mujoco.MjData(sim.m) for _ in range(n)]
    for d, x in zip(datas, q0.double().numpy()):
        d.qpos[:] = x

    def f(q, dq, u):
        cmd = sim.TAU_MAX * u.detach().double().numpy()
        for i, d in enumerate(datas):
            d.ctrl[:] = cmd[i]
            mujoco.mj_step(sim.m, d, sim.p.sub)
        return (torch.from_numpy(np.stack([d.qpos for d in datas])).float(), torch.from_numpy(np.stack([d.qvel for d in datas])).float())

    return f


def batch_tasks(body, B, gen):
    """Rozkład zadań treningowych z E2.train: pół celów ruchomych (amplituda ≤ 0,5, 0,2–1 Hz), część celów blisko startu."""
    lo, hi, nj = body.lo, body.hi, body.nj
    q = lo + (hi - lo) * torch.rand(B, nj, generator=gen)
    dq = 0.5 * torch.randn(B, nj, generator=gen)
    mov = (torch.rand(B, 1, generator=gen) < 0.5).float()
    A = mov * 0.5 * torch.rand(B, nj, generator=gen)
    c = lo + A + (hi - lo - 2 * A) * torch.rand(B, nj, generator=gen)
    hold = (torch.rand(B, 1, generator=gen) < 0.3) & (mov == 0)
    c = torch.where(hold, q + 0.05 * torch.randn(B, nj, generator=gen), c)
    return q, dq, E2.sine_target(c, A, 0.2 + 0.8 * torch.rand(B, 1, generator=gen), 2 * math.pi * torch.rand(B, nj, generator=gen))


# ---------- uczniowie ----------
class Pair(nn.Module):
    """Planista (w komputerze, co M kroków) + wykonawca (przy napędzie, co krok). WYKONAWCA_SAM: bez planisty."""

    def __init__(s, kind, body):
        super().__init__()
        s.kind, s.nj, s.umax, s.kp0, s.kd0 = kind, body.nj, body.umax, body.kp0, body.kd0
        nj = body.nj
        s.planner = None if kind == "WYKONAWCA_SAM" else mlp(7 * nj, W_PLAN, 5 * nj)
        s.executor = mlp(7 * nj + 1, body.w_exec, nj)
        if kind == "OSOBNO":  # start planisty: q_ref = q*, dq_ref = dq*, K_P, K_D nominalne, bez momentu wyprzedzającego
            nn.init.zeros_(s.planner[-1].weight)
            nn.init.zeros_(s.planner[-1].bias)

    def plan(s, q, dq, qt, dqt):
        nj = s.nj
        if s.planner is None:
            return torch.cat([qt, dqt, torch.zeros(q.shape[0], 3 * nj)], 1), None
        o = s.planner(feat(q, dq, qt, dqt))
        if s.kind == "OSOBNO":
            return torch.cat([qt + 0.5 * torch.tanh(o[:, :nj]), dqt + torch.tanh(o[:, nj : 2 * nj]), torch.tanh(o[:, 2 * nj :])], 1), o
        return (torch.tanh(o) if s.kind == "RAZEM_pelne" else o), o

    def motor(s, q, dq, link, age):
        if s.kind == "RAZEM_odciete":
            link = link.detach()
        return s.umax * torch.tanh(s.executor(torch.cat([q, dq / 5, link, age / 100], 1)))

    def law(s, link, q, dq, age):
        """Znaczenie czytelnego łącza (OSOBNO): prawo impedancji; wiek w krokach, /100 = sekundy."""
        nj = s.nj
        kp, kd = s.kp0 * torch.exp(1.5 * link[:, 2 * nj : 3 * nj]), s.kd0 * torch.exp(1.5 * link[:, 3 * nj : 4 * nj])
        u = kp * (link[:, :nj] + link[:, nj : 2 * nj] * age / 100 - q) - kd * (dq - link[:, nj : 2 * nj]) + s.umax * link[:, 4 * nj :]
        return u.clamp(-s.umax, s.umax)


class One(nn.Module):
    """JEDEN: ta sama liczba parametrów co para, za opóźnieniem, wywoływany co M1 kroków; cel z ostatniej chwili planowania."""
    kind = "JEDEN"

    def __init__(s, body, n_target):
        super().__init__()
        nj = body.nj
        w = int((-(8 * nj + 3) + math.sqrt((8 * nj + 3) ** 2 + 4 * (n_target - nj))) / 2)
        s.umax, s.net = body.umax, mlp(7 * nj + 1, w, nj)

    def act(s, q, dq, qk, dqk, age):
        return s.umax * torch.tanh(s.net(torch.cat([feat(q, dq, qk, dqk), age / 100], 1)))


class Klasyka:
    """PD + kompensacja grawitacji przy napędzie; cel z ostatniej chwili planowania ekstrapolowany do chwili przyłożenia."""
    kind = "KLASYKA"

    def __init__(s, kp, kd, grav, umax):
        s.kp, s.kd, s.grav, s.umax = kp, kd, grav, umax

    def plan(s, q, dq, qt, dqt):
        return torch.cat([qt, dqt], 1), None

    def motor(s, q, dq, link, age):
        nj = q.shape[1]
        qe, dqe = link[:, :nj] + link[:, nj:] * age / 100, link[:, nj:]
        return (s.kp * (qe - q) + s.kd * (dqe - dq) + s.grav(qe)).clamp(-s.umax, s.umax)


def pair_params(body):
    return n_params(Pair("RAZEM_pelne", body))


def m1_of(body, M):
    """Przerwa JEDEN dającą ten sam budżet mnożeń na sekundę co para: P_pary / (P_plan / M + P_wyk)."""
    p = Pair("RAZEM_pelne", body)
    return max(1, round(n_params(p) / (n_params(p.planner) / M + n_params(p.executor))))


def make(name, body, seed, M):
    torch.manual_seed(50_000 + 97 * seed + LEARNERS.index(name) + 1000 * M)
    return One(body, pair_params(body)) if name == "JEDEN" else Pair(name, body)


# ---------- jedna pętla: trening, ocena, próby ----------
def rollout(L, plant, q, dq, tgt, T, d, M, M1=1, gen=None, noise=0.0, train=False, override=None, rec=None, links=None):
    """Zwraca (J na epizod, strata). Planowanie w t_k = 0, M, 2M…; wiadomość dociera do napędu po d krokach (przed nią napęd
    daje 0, jak w E2). JEDEN: moment liczony co M1 kroków w komputerze, trzymany, przykładany po d krokach.
    override(k) -> łącze k-tej chwili planowania (kanał przecięty, atrapy); links: zapis łączy; rec: (q_obs, dq_obs, None, u)."""
    n, nj = q.shape
    umax, one = getattr(L, "umax", 1.0), L.kind == "JEDEN"
    sent, tq, held, info = [], [torch.zeros(n, nj)] * d, torch.zeros(n, nj), None
    err, loss, up = torch.zeros(n), 0.0, None
    for t in range(T):
        if gen is not None:
            qo, dqo = q + noise * 0.002 * torch.randn(n, nj, generator=gen), dq + noise * 0.02 * torch.randn(n, nj, generator=gen)
        else:
            qo, dqo = q, dq
        if t % M == 0:
            qt, dqt = tgt(t)
            info = (t, qt, dqt)
            if not one:
                if override is not None:
                    link = override(t // M)
                else:
                    link, o = L.plan(qo, dqo, qt, dqt)
                    if train and o is not None:
                        if L.kind != "RAZEM_odciete":  # kara na surowe wyjście planisty (jak E2); dla odciętego o = przewidywany cel
                            loss = loss + 1e-3 * o.pow(2).mean()
                        else:  # cel pomocniczy planisty: cel w 5 chwilach okna trzymania
                            y = torch.cat([tgt(t + d + j * M // 4)[0] for j in range(5)], 1)
                            loss = loss + F.mse_loss(o, y) * T / max(1, T // M)
                if links is not None:
                    links.append(link.detach())
                sent.append((t, link))
        if one:
            if t % M1 == 0:
                tk, qk, dqk = info
                held = L.act(qo, dqo, qk, dqk, torch.full((n, 1), float(t - tk)))
            tq.append(held)
            u = tq.pop(0)
        elif t < d:
            u = torch.zeros(n, nj)
        else:
            tm, link = sent[(t - d) // M]
            u = L.motor(qo, dqo, link, torch.full((n, 1), float(t - tm)))
        if rec is not None:
            rec.append((qo, dqo, None, u.detach()))
        q, dq = plant(q, dq, u)
        qn = tgt(t + 1)[0]
        err = err + (q - qn).abs().mean(1)
        if train:
            loss = loss + F.smooth_l1_loss(q, qn, beta=0.05)
            if up is not None:
                loss = loss + 1e-2 * ((u - up) / umax).pow(2).mean()
            up = u
    return torch.nan_to_num(err / T, nan=1e9, posinf=1e9), loss / T


def horizon(M):
    return max(60, M + 10)  # trening widzi pełne okno trzymania i następną wiadomość


def trainable(L, stage="all"):
    if L.kind == "OSOBNO" and stage != "executor":
        return list(L.planner.parameters())  # wykonawca zamrożony: jego łącze ma stałe znaczenie
    return [p for p in L.parameters()]


def train5b(L, body, plants, steps, lr, gen, M, M1, B=256, params=None, ckpt=None, evals=(), on_eval=None, val=None):
    """ckpt: punkt kontrolny co 600 kroków (model, optymalizator, generator, dotychczasowe oceny) — wznowienie po przerwie.
    evals / on_eval(k): ocena po k krokach (strojenie długości uczenia); wyniki w słowniku val."""
    params = params if params is not None else trainable(L)
    opt = torch.optim.Adam(params, lr)
    start, val = 0, ({} if val is None else val)
    if ckpt is not None and ckpt.exists():
        c = torch.load(ckpt)
        L.load_state_dict(c["model"])
        opt.load_state_dict(c["opt"])
        gen.set_state(c["gen"])
        start = c["step"]
        val.update(c["val"])
    for i in range(start, steps):
        arm = plants[torch.randint(0, len(plants), (), generator=gen).item()]
        q, dq, tgt = batch_tasks(body, B, gen)
        _, loss = rollout(L, body.plant(arm), q, dq, tgt, horizon(M), body.delay_of(arm), M, M1, train=True)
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


def pretrain_executor(L, body, gen, steps=20000, B=1024, lr=3e-3):
    """OSOBNO, etap 1: wykonawca uczy się nadzorem wykonywać losowe polecenia czytelne (naśladuje prawo impedancji)."""
    nj, lo, hi = body.nj, body.lo, body.hi
    opt = torch.optim.Adam(L.executor.parameters(), lr)
    for i in range(steps):
        q = lo + (hi - lo) * torch.rand(B, nj, generator=gen)
        dq = torch.randn(B, nj, generator=gen)
        far = (torch.rand(B, 1, generator=gen) < 0.3).float()
        qr = far * (lo + (hi - lo) * torch.rand(B, nj, generator=gen)) + (1 - far) * (q + 0.3 * torch.randn(B, nj, generator=gen))
        link = torch.cat([qr, torch.randn(B, nj, generator=gen), 2 * torch.rand(B, 3 * nj, generator=gen) - 1], 1)
        age = 120 * torch.rand(B, 1, generator=gen)
        loss = F.mse_loss(L.motor(q, dq, link, age), L.law(link, q, dq, age)) / body.umax**2
        opt.zero_grad()
        loss.backward()
        opt.step()
        if i == int(0.7 * steps):
            for g in opt.param_groups:
                g["lr"] = lr / 3
    return loss.item()


def J_of(L, body, world, task, M, M1=1, override=None):
    q0, tgt = task
    with torch.no_grad():
        J, _ = rollout(L, body.plant(world, q0), q0, torch.zeros_like(q0), tgt, world.p.T, world.p.delay, M, M1,
                       gen=torch.Generator().manual_seed(NOISE_SEED), noise=world.p.noise, override=override)
    return J


def decoys(L, body, world, task, M):
    """Łącza planisty z innego epizodu z tym samym celem (start z sąsiedniego zadania)."""
    q0, tgt = task
    q0d, links = q0.roll(1, 0), []
    with torch.no_grad():
        rollout(L, body.plant(world, q0d), q0d, torch.zeros_like(q0d), tgt, world.p.T, world.p.delay, M,
                gen=torch.Generator().manual_seed(NOISE_SEED + 1), noise=world.p.noise, links=links)
    return lambda k: links[k]


def grid(L, body, M, M1, extra=False):
    res, tasks_ = {}, body.eval_tasks()
    for d in DELAYS:
        for b in body.frics:
            w = body.world(d, b)
            for tn, task in tasks_.items():
                key = f"d{d}_b{b}_{tn}"
                res[key] = round(J_of(L, body, w, task, M, M1).mean().item(), 5)
                if extra:
                    n = task[0].shape[0]
                    res[key + "_ciety"] = round(J_of(L, body, w, task, M, M1, override=lambda k: torch.zeros(n, 5 * body.nj)).mean().item(), 5)
                    res[key + "_atrapy"] = round(J_of(L, body, w, task, M, M1, override=decoys(L, body, w, task, M)).mean().item(), 5)
    return res


def tune(cost, kps, kds, max_ext=4):
    """Siatka (K_P, K_D) domknięta: optimum na krawędzi → siatka rozszerzana (×2 / ÷2)."""
    kps, kds, cache = list(kps), list(kds), {}

    def c(kp, kd):
        if (kp, kd) not in cache:
            cache[(kp, kd)] = cost(kp, kd)
        return cache[(kp, kd)]

    for _ in range(max_ext + 1):
        best = min(((kp, kd) for kp in kps for kd in kds), key=lambda x: c(*x))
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
    return best, c(*best), edge


def tuned_classic(body, world_like, M, tasks_kind="mix", start=None, grav=None):
    grav = grav or body.gravity()
    ts = [body.tune_tasks("static"), body.tune_tasks("moving")] if tasks_kind == "mix" else [body.tune_tasks(tasks_kind)]
    g = {} if start is None else {"kps": (start[0] / 2, start[0], start[0] * 2), "kds": (start[1] / 2, start[1], start[1] * 2)}
    cost = lambda kp, kd: sum(J_of(Klasyka(kp, kd, grav, body.umax), body, world_like, t, M).mean().item() for t in ts) / len(ts)
    (kp, kd), J, edge = tune(cost, g.get("kps", body.kp_grid), g.get("kds", body.kd_grid))
    return Klasyka(kp, kd, grav, body.umax), {"kp": kp, "kd": kd, "J_strojenia": round(J, 5), "krawedz": edge}


# ---------- próby po zmianie ----------
def adapt(L, body, M, M1, seed, lr, thr):
    """Prawdziwe próby: epizod 3 s na ruchomym celu w świecie po zmianie (opóźnienie D_NEW, znane z numeracji pakietów);
    po próbach z UPDATES: model z identyfikacji (C1) i dostrajanie z nowym opóźnieniem; klasyka: siatka 3 × 3 wokół optimum."""
    world, task = body.world(D_NEW, 1.0), body.eval_tasks()["moving"]
    gen = torch.Generator().manual_seed(60_000 + 31 * seed + M)
    curve, data = [round(J_of(L, body, world, task, M, M1).mean().item(), 5)], []
    for trial in range(1, BUDGET + 1):
        q0, tgt = body.trial_task(gen)
        with torch.no_grad():
            rollout(L, body.plant(world, q0), q0, torch.zeros_like(q0), tgt, world.p.T, D_NEW, M, M1, gen=gen, noise=world.p.noise, rec=data)
        if trial in UPDATES:
            plant_id = body.identified_plant(data, world)
            plant_id.p = replace(plant_id.p, delay=D_NEW)
            if L.kind == "KLASYKA":
                L, _ = tuned_classic(body, plant_id, M, "moving", start=(L.kp, L.kd), grav=L.grav)
            else:
                train5b(L, body, [plant_id], FT_STEPS, lr, gen, M, M1)
        curve.append(round(J_of(L, body, world, task, M, M1).mean().item(), 5))
    return {"curve": curve, "proby_do_kryterium": E2.trials_after(curve, thr), "prog": thr}


# ---------- CLI ----------
def body_of(name, seed=None):
    if name == "C1":
        return BodyC1()
    b = BodyC2()
    f = OUT / f"wm_C2_s{seed}.pt"
    if seed is not None and f.exists():
        b.wm = WM()
        b.wm.load_state_dict(torch.load(f))
        for p in b.wm.parameters():
            p.requires_grad_(False)
    return b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["wm", "ref", "train", "adapt", "swap"])
    ap.add_argument("--body", default="C1")
    ap.add_argument("--learner", default="OSOBNO")
    ap.add_argument("--M", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--steps", type=int, default=2400)
    ap.add_argument("--tag", default="E5b")
    ap.add_argument("--no_eval", action="store_true")
    ap.add_argument("--evals", default="", help="np. 2400,4800: walidacja po tylu krokach (strojenie długości uczenia)")
    a = ap.parse_args()
    torch.set_num_threads(1)
    OUT.mkdir(parents=True, exist_ok=True)
    body, M, t0 = body_of(a.body, a.seed), a.M, time.perf_counter()
    M1 = m1_of(body, M)
    stem = f"{a.tag}_{a.body}_{a.learner}_M{M}_s{a.seed}"
    if a.cmd == "wm":  # C2: eksploracja na prawdziwym So100Torque + zespół modeli (koszt z góry, ten sam dla uczniów ziarna)
        f = OUT / f"wm_C2_s{a.seed}.pt"
        if f.exists():
            return
        gen = torch.Generator().manual_seed(70_000 + a.seed)
        D = body.explore(BodyC2.N_EXPLORE, gen)
        wm, loss = body.fit_wm(D, gen)
        V = body.explore(10, torch.Generator().manual_seed(71_000 + a.seed))  # sprawdzenie: błąd jednego kroku na nowych epizodach
        with torch.no_grad():
            x = V["x"]
            q1, dq1 = wm.step(x[:, :6], x[:, 6:12], x[:, 12:])
            err = (torch.cat([q1, dq1], 1) - x[:, :12] - V["y"]).abs().mean(0)
        torch.save(wm.state_dict(), f)
        json.dump({"epizody_eksploracji": BodyC2.N_EXPLORE, "strata_konc": round(loss, 5), "blad_1_kroku_q": round(err[:6].mean().item(), 6),
                   "blad_1_kroku_dq": round(err[6:].mean().item(), 5), "zmiennosc_dq": round(V["y"][:, 6:].abs().mean().item(), 5),
                   "czas_s": round(time.perf_counter() - t0, 1)}, open(f.with_suffix(".json"), "w"), indent=1)
        return
    if a.cmd == "ref":  # przed pilotem: klasyka z równą informacją strojona w PRAWDZIWYM świecie po zmianie, cel ruchomy
        f = OUT / f"ref_{a.body}_M{M}.json"
        if not f.exists():
            C, info = tuned_classic(body, body.world(D_NEW, 1.0), M, "moving")
            J = J_of(C, body, body.world(D_NEW, 1.0), body.eval_tasks()["moving"], M).mean().item()
            json.dump(info | {"J_ref": round(J, 5), "prog": round(CRIT * J, 5), "M": M, "cialo": a.body}, open(f, "w"), indent=1)
        return
    if a.cmd == "train":
        f = OUT / f"{stem}.json"
        if f.exists():
            return
        gen = torch.Generator().manual_seed(1000 * a.seed + 10 + LEARNERS.index(a.learner) + 7 * M)
        out = {"learner": a.learner, "body": a.body, "M": M, "M1_jeden": M1, "seed": a.seed, "lr": a.lr, "steps": a.steps}
        if a.learner == "KLASYKA":  # C1: model nominalny (znany z konstrukcji); C2: ten sam model świata co uczniowie, grawitacja z CAD
            L, out["strojenie"] = tuned_classic(body, body.world(5, 1.0) if a.body == "C1" else WMPlant(body.wm, 5), M)
        else:
            L = make(a.learner, body, a.seed, M)
            out["params"] = n_params(L)
            ck = OUT / f"ckpt_{stem}.pt"
            if a.learner == "OSOBNO":
                if not ck.exists():  # po wznowieniu wykonawca jest w punkcie kontrolnym
                    t1 = time.perf_counter()
                    out["blad_nasladowania_prawa"] = round(pretrain_executor(L, body, gen), 6)
                    out["czas_wykonawcy_s"] = round(time.perf_counter() - t1, 1)
                for p in L.executor.parameters():
                    p.requires_grad_(False)
            w, val = body.world(5, 1.0), {}
            validate = lambda: round(sum(J_of(L, body, w, t, M, M1).mean().item() for t in body.eval_tasks().values()) / 2, 5)
            evals = tuple(int(x) for x in a.evals.split(",") if x)
            train5b(L, body, body.train_plants(a.seed), a.steps, a.lr, gen, M, M1, ckpt=ck, evals=evals, on_eval=validate, val=val)
            for p in L.parameters():
                p.requires_grad_(True)
            out["J_walidacja_po_krokach"] = val
            out["koszt_z_gory"] = {"kroki_treningu": a.steps, "partia": 256, "horyzont": horizon(M), "kroki_symulacji": a.steps * 256 * horizon(M),
                                   "kroki_nadzoru_wykonawcy": 20000 if a.learner == "OSOBNO" else 0,
                                   "epizody_eksploracji_prawdziwe": BodyC2.N_EXPLORE if a.body == "C2" else 0}
        w = body.world(5, 1.0)
        out["J_walidacja"] = round(sum(J_of(L, body, w, t, M, M1).mean().item() for t in body.eval_tasks().values()) / 2, 5)
        if not a.no_eval:
            out["grid"] = grid(L, body, M, M1, extra=a.learner in PAIRS)
            if a.learner == "KLASYKA":
                json.dump({"kp": L.kp, "kd": L.kd}, open(OUT / f"{stem}.klasyka.json", "w"))
            else:
                torch.save(L.state_dict(), OUT / f"{stem}.pt")
        out["czas_s"] = round(time.perf_counter() - t0, 1)
        json.dump(out, open(f, "w"), indent=1)
        (OUT / f"ckpt_{stem}.pt").unlink(missing_ok=True)  # bieg zakończony: punkt kontrolny niepotrzebny
        print(stem, out.get("J_walidacja"), out["czas_s"], flush=True)
        return
    if a.cmd in ("adapt", "swap"):
        if a.learner == "KLASYKA":
            k = json.load(open(OUT / f"{a.tag}_{a.body}_KLASYKA_M{M}_s{a.seed}.klasyka.json"))
            L = Klasyka(k["kp"], k["kd"], body.gravity(), body.umax)
        else:
            L = make(a.learner, body, a.seed, M)
            L.load_state_dict(torch.load(OUT / f"{stem}.pt"))
            if a.learner == "OSOBNO":
                for p in L.executor.parameters():
                    p.requires_grad_(False)
        if a.cmd == "adapt":
            f = OUT / f"adapt_{stem}.json"
            if f.exists():
                return
            thr = json.load(open(OUT / f"ref_{a.body}_M{M}.json"))["prog"]
            r = adapt(L, body, M, M1, a.seed, a.lr, thr)
            json.dump({"learner": a.learner, "body": a.body, "M": M, "seed": a.seed, "lr": a.lr} | r | {"czas_s": round(time.perf_counter() - t0, 1)}, open(f, "w"), indent=1)
            print("adapt", stem, r["proby_do_kryterium"], r["curve"][:3], flush=True)
            return
        f = OUT / f"swap_{stem}.json"  # zamiana partnera: wykonawca z ziarna z+1 (mod 12)
        if f.exists() or a.learner not in PAIRS:
            return
        other = make(a.learner, body, a.seed, M)
        partner = 201 - a.seed if a.seed >= 100 else (a.seed + 1) % 12  # pilot: 100 ↔ 101; bieg główny: z+1 mod 12
        other.load_state_dict(torch.load(OUT / f"{a.tag}_{a.body}_{a.learner}_M{M}_s{partner}.pt"))
        L.executor.load_state_dict(other.executor.state_dict())
        res = {}
        for d in (4, 5, 6):
            for b in body.frics:
                for tn, task in body.eval_tasks().items():
                    res[f"d{d}_b{b}_{tn}"] = round(J_of(L, body, body.world(d, b), task, M, M1).mean().item(), 5)
        json.dump({"learner": a.learner, "body": a.body, "M": M, "planista_z": a.seed, "wykonawca_z": partner, "grid": res}, open(f, "w"), indent=1)
        return


if __name__ == "__main__":
    main()
