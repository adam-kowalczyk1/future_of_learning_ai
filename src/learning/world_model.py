"""Model świata + trening polityki w wyobraźni dla ramienia z opóźnieniem aktuacji.

Model: MLP (stan, okno `hist` ostatnich akcji, akcja) -> Δstan, uczony na rzeczywistych epizodach.
Polityka: MLP (stan, cel, okno akcji) -> moment, trenowana gradientem przez zamrożony model (horyzont 0,6 s).
Procedura: 5 rund po 10 epizodów (runda 0: eksploracja PD o losowych wzmocnieniach + szum).
"""
import copy
import time

import torch
import torch.nn.functional as F
from torch import nn

from src.eval.controls import pid
from src.sim.arm import HI, LO, Arm, tasks


def mlp(i, h, o):
    return nn.Sequential(nn.Linear(i, h), nn.SiLU(), nn.Linear(h, h), nn.SiLU(), nn.Linear(h, o))


def feat_m(q, dq, buf, u, umax):
    return torch.cat([torch.sin(q), torch.cos(q), dq / 5, buf / umax, u / umax], 1)


def feat_p(q, dq, qt, buf, umax):
    return torch.cat([torch.sin(q), torch.cos(q), dq / 5, torch.sin(qt), torch.cos(qt), qt - q, buf / umax], 1)


def policy_ctrl(pi, umax, abs_cmd=False, ff=None):
    """Regulator dla prawdziwego obiektu; zwraca przesunięcie/moment. abs_cmd: obiekt podaje historię przesunięć
    względem celu, a polityka i model pracują na komendach bezwzględnych (cel + przesunięcie)."""

    def ctrl(q, dq, qt, buf):
        with torch.no_grad():
            if abs_cmd:
                buf = buf + qt.repeat(1, buf.shape[1] // qt.shape[1])
            out = umax * torch.tanh(pi(feat_p(q, dq, qt, buf, umax)))
            return out if ff is None else (out + ff(qt)).clamp(-umax, umax)  # ff: podpowiedź na wyjściu (kompensacja z modelu)

    return ctrl


def to_data(rec, D=None):
    qo, dqo, buf, u = (torch.stack([r[i] for r in rec]) for i in range(4))  # (T, n, ·)
    new = {"q": qo[:-1], "dq": dqo[:-1], "buf": buf[:-1], "u": u[:-1], "y": torch.cat([qo[1:] - qo[:-1], dqo[1:] - dqo[:-1]], 2)}
    new = {k: v.reshape(-1, v.shape[-1]) for k, v in new.items()}
    return new if D is None else {k: torch.cat([D[k], new[k]]) for k in new}


def fit_model(model, D, gen, umax, steps=1500, B=512):
    ostd = D["y"].std(0) + 1e-6
    opt = torch.optim.Adam(model.parameters(), 1e-3)
    for _ in range(steps):
        i = torch.randint(0, len(D["q"]), (B,), generator=gen)
        loss = F.mse_loss(model(feat_m(D["q"][i], D["dq"][i], D["buf"][i], D["u"][i], umax)), D["y"][i] / ostd)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return ostd, loss.item()


def train_policy(pi, model, ostd, D, gen, umax, steps=600, B=256, H=60, lo=LO, hi=HI, abs_cmd=False, ff=None, ff_ramp=None):
    """ff: podpowiedź dodawana do wyjścia polityki (np. kompensacja grawitacji ze zidentyfikowanego modelu);
    ff_ramp=(a, b): jej waga rośnie liniowo od 0 do 1 między ułamkami a i b liczby kroków (Iteracja 61), inaczej 1 od początku."""
    nj = D["q"].shape[1]
    opt = torch.optim.Adam(pi.parameters(), 1e-3)
    for p in model.parameters():
        p.requires_grad_(False)
    for it in range(steps):
        alpha = 1.0 if ff_ramp is None else min(1.0, max(0.0, (it / steps - ff_ramp[0]) / max(ff_ramp[1] - ff_ramp[0], 1e-9)))
        i = torch.randint(0, len(D["q"]), (B,), generator=gen)
        q, dq, buf = D["q"][i], D["dq"][i], D["buf"][i]
        qt = lo + (hi - lo) * torch.rand(B, nj, generator=gen)
        hold = torch.rand(B, generator=gen) < 0.3  # 30% startów: cel tuż obok, żeby uczyć utrzymywania pozycji
        qt = torch.where(hold[:, None], q + 0.05 * torch.randn(B, nj, generator=gen), qt)
        loss, up = 0.0, buf[:, -nj:]
        hint = None if ff is None else alpha * ff(qt).detach()
        for _ in range(H):
            a = umax * torch.tanh(pi(feat_p(q, dq, qt, buf, umax)))
            u = qt + a if abs_cmd else a  # komenda bezwzględna = cel + przesunięcie
            if hint is not None:
                u = (u + hint).clamp(-umax, umax)
            d = model(feat_m(q, dq, buf, u, umax)) * ostd
            q, dq = q + d[:, :nj], (dq + d[:, nj:]).clamp(-20, 20)
            buf = torch.cat([buf[:, nj:], u], 1)
            loss = loss + F.smooth_l1_loss(q, qt, beta=0.05) + 1e-3 * (a / umax).pow(2).mean() + 1e-2 * ((u - up) / umax).pow(2).mean()
            up = u
        opt.zero_grad()
        (loss / H).backward()
        nn.utils.clip_grad_norm_(pi.parameters(), 1.0)
        opt.step()
    for p in model.parameters():
        p.requires_grad_(True)


def macs(hist, nj=2, widths=(128, 64)):
    """Mnożenia z dodawaniem na krok: (polityka, model)."""
    wm, wp = widths
    return (6 + hist) * nj * wp + wp * wp + wp * nj, (4 + hist) * nj * wm + wm * wm + wm * 2 * nj


def train_wm(arm: Arm, seed, hist=None, rounds=5, eps=10, on_round=None, widths=(128, 64)):
    """Zwraca słownik: model, pi, D, gen, hist, t_fit. on_round(runda, pi) wywoływane po każdej rundzie.
    Liczba stawów, zakresy i eksploracja pochodzą z obiektu (arm.nj, arm.lo/hi, arm.tasks, arm.explore_ctrl), jeśli je ma;
    inaczej obowiązuje ramię 2-członowe z src/sim/arm.py."""
    hist, umax, nj = hist or arm.p.delay, arm.p.umax, getattr(arm, "nj", 2)
    task_fn, lo, hi = getattr(arm, "tasks", tasks), getattr(arm, "lo", LO), getattr(arm, "hi", HI)
    abs_cmd = getattr(arm, "abs_cmd", False)
    gen = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    model, pi = mlp((4 + hist) * nj, widths[0], 2 * nj), mlp((6 + hist) * nj, widths[1], nj)
    if getattr(arm, "zero_init_policy", False):  # polityka resztkowa startuje dokładnie z odruchu „komenda = cel”
        nn.init.zeros_(pi[-1].weight)
        nn.init.zeros_(pi[-1].bias)
    D, t_fit = None, 0.0
    for rnd in range(rounds):
        q0, qt = task_fn(eps, gen)
        if rnd == 0 and hasattr(arm, "explore_ctrl"):
            _, _, rec = arm.rollout(arm.explore_ctrl(eps, gen), q0, qt, gen, hist=hist, noise=0.15)
        elif rnd == 0:  # eksploracja: PD o losowych wzmocnieniach + szum
            Kx = torch.cat([1 + 7 * torch.rand(eps, 2, generator=gen), torch.zeros(eps, 2), 0.05 + 0.25 * torch.rand(eps, 2, generator=gen)], 1)
            _, _, rec = arm.rollout(pid(Kx, arm), q0, qt, gen, hist=hist, noise=0.15)
        else:
            _, _, rec = arm.rollout(policy_ctrl(pi, umax, abs_cmd), q0, qt, gen, hist=hist, noise=0.05)
        D = to_data(rec, D)
        t0 = time.time()
        ostd, mloss = fit_model(model, D, gen, umax)
        train_policy(pi, model, ostd, D, gen, umax, lo=lo, hi=hi, abs_cmd=abs_cmd)
        t_fit += time.time() - t0
        if on_round:
            on_round(rnd, pi, mloss)
    return {"model": model, "pi": pi, "D": D, "gen": gen, "hist": hist, "ostd": ostd, "lo": lo, "hi": hi, "task_fn": task_fn, "abs_cmd": abs_cmd, "t_fit": round(t_fit, 1)}


def adapt(arm_new: Arm, wm, episodes=10):
    """Adaptacja do zmienionego obiektu: `episodes` epizodów bieżącą polityką, dotrenowanie kopii modelu i polityki.
    Nowe dane ważone 4:1 względem starych w dopasowaniu modelu; starty wyobraźni tylko z nowego obiektu."""
    umax, gen, hist = arm_new.p.umax, wm["gen"], wm["hist"]
    model, pi = copy.deepcopy(wm["model"]), copy.deepcopy(wm["pi"])
    q0, qt = wm.get("task_fn", tasks)(episodes, gen)
    _, _, rec = arm_new.rollout(policy_ctrl(pi, umax, wm.get("abs_cmd", False)), q0, qt, gen, hist=hist, noise=0.05)
    Dn = to_data(rec)
    Dmix = {k: torch.cat([Dn[k]] * 4 + [wm["D"][k]]) for k in Dn}
    ostd, _ = fit_model(model, Dmix, gen, umax)
    train_policy(pi, model, ostd, Dn, gen, umax, lo=wm.get("lo", LO), hi=wm.get("hi", HI), abs_cmd=wm.get("abs_cmd", False))
    return pi


class ModelArm:
    """Nauczony model świata w roli obiektu: ten sam interfejs rollout() co Arm, ale epizody dzieją się w wyobraźni
    (bez szumu, bez dodatkowych danych). Pozwala stroić w modelu dowolny regulator, np. PID zamrożonym tunerem."""

    def __init__(s, wm, params):
        s.model, s.ostd, s.hist, s.p, s.abs_cmd = wm["model"], wm["ostd"], wm["hist"], params, wm.get("abs_cmd", False)

    @torch.no_grad()
    def rollout(s, ctrl, q0, qt, gen=None, hist=None, noise=0.0):
        p, (n, nj) = s.p, q0.shape
        q, dq, buf = q0.clone(), torch.zeros(n, nj), torch.zeros(n, s.hist * nj)
        if s.abs_cmd:  # historia komend bezwzględnych; na starcie serwo „trzyma pozycję startową”
            buf, qt_h = q0.repeat(1, s.hist), qt.repeat(1, s.hist)
        err, fin = torch.zeros(n), torch.zeros(n)
        for t in range(p.T):
            u = ctrl(q, dq, qt, buf - qt_h if s.abs_cmd else buf).clamp(-p.umax, p.umax)
            if s.abs_cmd:
                u = qt + u
            d = s.model(feat_m(q, dq, buf, u, p.umax)) * s.ostd
            q, dq = q + d[:, :nj], (dq + d[:, nj:]).clamp(-20, 20)
            buf = torch.cat([buf[:, nj:], u], 1)
            e = (q - qt).abs().mean(1)
            err += e
            if t >= p.T - 50:
                fin += e
        return torch.nan_to_num(err / p.T, nan=1e9, posinf=1e9), torch.nan_to_num(fin / 50, nan=1e9, posinf=1e9), []


def learned_gravity_ff(wm, umax):
    """Człon wyprzedzający z NAUCZONEGO modelu: moment u*, przy którym model przewiduje zerowe przyspieszenie
    w spoczynku w celu (q = q*, dq = 0, historia akcji = u*). Model jest w tym punkcie prawie afiniczny względem u,
    więc u* wychodzi z jednego kroku Newtona na różnicach skończonych (nj + 1 ewaluacji modelu na cel).
    Wynik zależy tylko od celu, więc jest liczony raz na epizod (pamięć podręczna po tensorze celu)."""
    model, ostd, hist = wm["model"], wm["ostd"], wm["hist"]
    cache = {}

    @torch.no_grad()
    def accel(qt, u):  # przewidywana zmiana prędkości w spoczynku w celu
        z = torch.zeros_like(qt)
        return (model(feat_m(qt, z, u.repeat(1, hist), u, umax)) * ostd)[:, qt.shape[1]:]

    @torch.no_grad()
    def ff(qt):
        key = (qt.data_ptr(), tuple(qt.shape))
        if key not in cache:
            n, nj = qt.shape
            u = torch.zeros(n, nj)
            for _ in range(3):
                a0, d = accel(qt, u), 0.05 * umax
                Bm = torch.stack([(accel(qt, u + d * torch.eye(nj)[i]) - a0) / d for i in range(nj)], 2)  # (n, nj, nj)
                u = (u - torch.linalg.solve(Bm, a0.unsqueeze(2)).squeeze(2)).clamp(-umax, umax)
            cache.clear()
            cache[key] = u
        return cache[key]

    return ff


def grid_tune_pd(arm_like, gen, ff=None, n_tasks=10, kps=(1.0, 2.0, 4.0, 7.0, 12.0, 20.0, 35.0), kds=(0.05, 0.1, 0.2, 0.4, 0.8, 1.5)):
    """Strojenie PD ramienia 2-członowego siatką domkniętą (Kp1, Kp2, Kd1, Kd2), Ki = 0, na `n_tasks` zadaniach z `gen`.
    arm_like: prawdziwy obiekt albo ModelArm (wtedy bez żadnego prawdziwego epizodu). Zwraca (K, J_na_siatce, na_krawędzi)."""
    import itertools

    q0, qt = tasks(n_tasks, gen)
    grid = torch.tensor([(a, b, 0.0, 0.0, c, d) for a, b, c, d in itertools.product(kps, kps, kds, kds)])
    c = len(grid)
    J, _, _ = arm_like.rollout(pid(grid.repeat_interleave(n_tasks, 0), arm_like, ff), q0.repeat(c, 1), qt.repeat(c, 1), gen)
    J = J.view(c, n_tasks).mean(1)
    K = grid[J.argmin()]
    edge = bool(K[0] in (kps[0], kps[-1]) or K[1] in (kps[0], kps[-1]) or K[4] in (kds[0], kds[-1]) or K[5] in (kds[0], kds[-1]))
    return K, J.min().item(), edge


def grid_tune_pd_shared(arm_like, gen, ff=None, n_tasks=10, kps=(0.7, 1.0, 1.4, 2.0, 2.8, 4.0, 5.6), kds=(0.1, 0.15, 0.25, 0.4, 0.6, 0.8, 1.1)):
    """Strojenie PD o wzmocnieniach WSPÓLNYCH dla wszystkich stawów (ramiona o dowolnej liczbie stawów), siatka domknięta
    (Kp, Kd), Ki = 0. arm_like: prawdziwy obiekt albo ModelArm z ustawionymi nj i tasks. Zwraca (K (3, nj), J, na_krawędzi)."""
    import itertools

    from src.eval.controls_nd import pid_nd

    nj = arm_like.nj
    q0, qt = arm_like.tasks(n_tasks, gen)
    grid = list(itertools.product(kps, kds))
    K = torch.zeros(len(grid), 3, nj)
    for i, (kp, kd) in enumerate(grid):
        K[i, 0], K[i, 2] = kp, kd
    c = len(grid)
    J, _, _ = arm_like.rollout(pid_nd(K.repeat_interleave(n_tasks, 0), arm_like, ff), q0.repeat(c, 1), qt.repeat(c, 1), gen)
    J = J.view(c, n_tasks).mean(1)
    i = int(J.argmin())
    edge = grid[i][0] in (kps[0], kps[-1]) or grid[i][1] in (kds[0], kds[-1])
    return K[i], J[i].item(), edge
