"""Iteracja 2 (Robotyka, TYLKO symulacja): model świata + trening polityki w wyobraźni vs PID.

Obiekt: ramię 2-członowe w płaszczyźnie pionowej (grawitacja, tarcie lepkie i Coulomba, limit momentu),
opóźnienie aktuacji --delay kroków po 10 ms (domyślnie 50 ms), szum czujników. Epizod = 3 s (300 kroków).
Metryka J: średni |q - q*| [rad] po czasie i stawach na 30 stałych zadaniach testowych (niżej = lepiej).
Budżet danych metody i PID-50: 50 epizodów (150 s interakcji). Uruchamiać z katalogu projektu.
"""
import argparse, json, time
import torch, torch.nn as nn, torch.nn.functional as F

torch.set_num_threads(4)
ap = argparse.ArgumentParser()
ap.add_argument("--seeds", type=int, default=3)
ap.add_argument("--seed0", type=int, default=0)
ap.add_argument("--delay", type=int, default=5)
ap.add_argument("--hist", type=int, default=0, help="okno historii akcji widziane przez model i politykę; 0 = równe opóźnieniu")
ap.add_argument("--servo", type=int, default=0, help="1 = nieidealności taniego serwa: strefa martwa momentu, tarcie Stribecka, enkoder 12-bit, prędkość z różnicy pozycji")
ap.add_argument("--out", default="logs/iter02_arm.json")
a = ap.parse_args()

DT, SUB, T, UMAX, DELAY = 0.01, 5, 300, 1.5, a.delay
HIST = max(a.hist, DELAY)  # bufor: HIST ostatnich akcji, najstarsza pierwsza
L1, L2, M1, M2, IR, BV, TC = 0.12, 0.14, 0.25, 0.20, 0.01, 0.2, 0.03
LC1, LC2 = L1 / 2, L2 / 2
A_ = M1 * L1**2 / 12 + M2 * L2**2 / 12 + M1 * LC1**2 + M2 * (L1**2 + LC2**2) + IR
B_ = M2 * L1 * LC2
D_ = M2 * L2**2 / 12 + M2 * LC2**2 + IR
G1, G2 = (M1 * LC1 + M2 * L1) * 9.81, M2 * LC2 * 9.81
LO, HI = torch.tensor([0.2, -1.8]), torch.tensor([2.9, 1.8])
SERVO, DB, TS, ENC = a.servo, 0.08, 0.09, 2 * 3.141592653589793 / 4096  # strefa martwa [N·m], tarcie statyczne [N·m], rozdzielczość enkodera [rad]


def gravity(q):
    c12 = torch.cos(q[:, 0] + q[:, 1])
    return torch.stack([G1 * torch.cos(q[:, 0]) + G2 * c12, G2 * c12], 1)


def accel(q, dq, u):
    c2, s2 = torch.cos(q[:, 1]), torch.sin(q[:, 1])
    m11, m12, m22 = A_ + 2 * B_ * c2, D_ - IR + B_ * c2, D_
    h = torch.stack([-B_ * s2 * (2 * dq[:, 0] * dq[:, 1] + dq[:, 1] ** 2), B_ * s2 * dq[:, 0] ** 2], 1)
    if SERVO:  # strefa martwa momentu + tarcie Stribecka (szczyt TS przy prędkości bliskiej zera)
        u = torch.sign(u) * (u.abs() - DB).clamp(min=0)
        fr = BV * dq + torch.tanh(dq / 0.05) * (TC + (TS - TC) * torch.exp(-((dq / 0.1) ** 2)))
    else:
        fr = BV * dq + TC * torch.tanh(dq / 0.05)
    r = u - h - gravity(q) - fr
    det = m11 * m22 - m12**2
    return torch.stack([(m22 * r[:, 0] - m12 * r[:, 1]) / det, (m11 * r[:, 1] - m12 * r[:, 0]) / det], 1)


def tasks(n, gen):
    return LO + (HI - LO) * torch.rand(n, 2, generator=gen), LO + (HI - LO) * torch.rand(n, 2, generator=gen)


def rollout(ctrl, q0, qt, gen, noise=0.0):
    """ctrl(q_obs, dq_obs, qt, buf_flat) -> u. Zwraca J na epizod, błąd z ostatnich 0,5 s, zapis obserwacji."""
    n = q0.shape[0]
    q, dq, buf, eps = q0.clone(), torch.zeros(n, 2), torch.zeros(n, HIST * 2), torch.zeros(n, 2)
    err, fin, rec = torch.zeros(n), torch.zeros(n), []
    for t in range(T):
        qo = q + 0.002 * torch.randn(n, 2, generator=gen)
        dqo = dq + 0.02 * torch.randn(n, 2, generator=gen)
        if SERVO:  # enkoder 12-bit; prędkość z różnicy kolejnych odczytów
            qo = torch.round(qo / ENC) * ENC
            dqo = (qo - qprev) / DT if t else torch.zeros(n, 2)
            qprev = qo
        u = ctrl(qo, dqo, qt, buf)
        if noise:
            eps = 0.9 * eps + noise * torch.randn(n, 2, generator=gen)
            u = u + eps
        u = u.clamp(-UMAX, UMAX)
        rec.append((qo, dqo, buf, u))
        applied = buf[:, (HIST - DELAY) * 2 : (HIST - DELAY) * 2 + 2]  # moment zadany DELAY kroków temu
        buf = torch.cat([buf[:, 2:], u], 1)
        for _ in range(SUB):
            dq = (dq + DT / SUB * accel(q, dq, applied)).clamp(-100, 100)
            q = q + DT / SUB * dq
        e = (q - qt).abs().mean(1)
        err += e
        if t >= T - 50:
            fin += e
    return torch.nan_to_num(err / T, nan=1e9, posinf=1e9), torch.nan_to_num(fin / 50, nan=1e9, posinf=1e9), rec


# ---------- PID (kontrola negatywna) ----------
def pid(K, ff=None):
    """K: (n,6) = Kp1,Kp2,Ki1,Ki2,Kd1,Kd2; anty-windup przez obcięcie członu całkującego do limitu momentu."""
    I = torch.zeros(K.shape[0], 2)

    def ctrl(q, dq, qt, buf):
        nonlocal I
        e = qt - q
        ui = (K[:, 2:4] * (I + e * DT)).clamp(-UMAX, UMAX)
        I = torch.where(K[:, 2:4] > 0, ui / K[:, 2:4].clamp(min=1e-9), I)
        u = K[:, 0:2] * e + ui - K[:, 4:6] * dq
        return u + ff(qt) if ff else u

    return ctrl


K_LO, K_HI = torch.tensor([0.3, 0.3, 0.1, 0.1, 0.01, 0.01]).log(), torch.tensor([40.0, 40, 60, 60, 3, 3]).log()


def sample_K(n, gen):
    return (K_LO + (K_HI - K_LO) * torch.rand(n, 6, generator=gen)).exp()


def eval_K(K, q0, qt, gen, ff=None):
    c, m = K.shape[0], q0.shape[0]
    J, _, _ = rollout(pid(K.repeat_interleave(m, 0), ff), q0.repeat(c, 1), qt.repeat(c, 1), gen)
    return J.view(c, m).mean(1)


def tune_pid_50(gen):
    """Budżet 50 epizodów: 6 losowych kandydatów × 5 zadań, potem 4 perturbacje najlepszego × 5 zadań."""
    q0, qt = tasks(5, gen)
    K1 = sample_K(6, gen)
    J1 = eval_K(K1, q0, qt, gen)
    K2 = K1[J1.argmin()] * (0.5 * torch.randn(4, 6, generator=gen)).exp()
    J2 = eval_K(K2, q0, qt, gen)
    K, J = torch.cat([K1, K2]), torch.cat([J1, J2])
    return K[J.argmin()]


def tune_pid_oracle(gen, ff=None):
    """Bez limitu danych: 4000 losowych × 10 zadań + 3 rundy po 500 perturbacji najlepszego (55 000 epizodów)."""
    q0, qt = tasks(10, gen)
    K = sample_K(4000, gen)
    J = eval_K(K, q0, qt, gen, ff)
    best, bj = K[J.argmin()], J.min()
    for sig in (0.3, 0.15, 0.07):
        K = best * (sig * torch.randn(500, 6, generator=gen)).exp()
        J = eval_K(K, q0, qt, gen, ff)
        if J.min() < bj:
            best, bj = K[J.argmin()], J.min()
    return best


# ---------- model świata + polityka w wyobraźni ----------
def mlp(i, h, o):
    return nn.Sequential(nn.Linear(i, h), nn.SiLU(), nn.Linear(h, h), nn.SiLU(), nn.Linear(h, o))


def feat_m(q, dq, buf, u):
    return torch.cat([torch.sin(q), torch.cos(q), dq / 5, buf / UMAX, u / UMAX], 1)


def feat_p(q, dq, qt, buf):
    return torch.cat([torch.sin(q), torch.cos(q), dq / 5, torch.sin(qt), torch.cos(qt), qt - q, buf / UMAX], 1)


def policy_ctrl(pi):
    def ctrl(q, dq, qt, buf):
        with torch.no_grad():
            return UMAX * torch.tanh(pi(feat_p(q, dq, qt, buf)))

    return ctrl


def to_data(rec, D):
    qo, dqo, buf, u = (torch.stack([r[i] for r in rec]) for i in range(4))  # (T, n, ·)
    new = {"q": qo[:-1], "dq": dqo[:-1], "buf": buf[:-1], "u": u[:-1], "y": torch.cat([qo[1:] - qo[:-1], dqo[1:] - dqo[:-1]], 2)}
    new = {k: v.reshape(-1, v.shape[-1]) for k, v in new.items()}
    return new if D is None else {k: torch.cat([D[k], new[k]]) for k in new}


def fit_model(model, D, gen, steps=1500, B=512):
    ostd = D["y"].std(0) + 1e-6
    opt = torch.optim.Adam(model.parameters(), 1e-3)
    for _ in range(steps):
        i = torch.randint(0, len(D["q"]), (B,), generator=gen)
        loss = F.mse_loss(model(feat_m(D["q"][i], D["dq"][i], D["buf"][i], D["u"][i])), D["y"][i] / ostd)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return ostd, loss.item()


def train_policy(pi, model, ostd, D, gen, steps=600, B=256, H=60):
    opt = torch.optim.Adam(pi.parameters(), 1e-3)
    for p in model.parameters():
        p.requires_grad_(False)
    for _ in range(steps):
        i = torch.randint(0, len(D["q"]), (B,), generator=gen)
        q, dq, buf = D["q"][i], D["dq"][i], D["buf"][i]
        qt = LO + (HI - LO) * torch.rand(B, 2, generator=gen)
        hold = torch.rand(B, generator=gen) < 0.3  # 30% startów: cel tuż obok, żeby uczyć utrzymywania pozycji
        qt = torch.where(hold[:, None], q + 0.05 * torch.randn(B, 2, generator=gen), qt)
        loss, up = 0.0, buf[:, -2:]
        for _ in range(H):
            u = UMAX * torch.tanh(pi(feat_p(q, dq, qt, buf)))
            d = model(feat_m(q, dq, buf, u)) * ostd
            q, dq = q + d[:, :2], (dq + d[:, 2:]).clamp(-20, 20)
            buf = torch.cat([buf[:, 2:], u], 1)
            loss = loss + F.smooth_l1_loss(q, qt, beta=0.05) + 1e-3 * (u / UMAX).pow(2).mean() + 1e-2 * ((u - up) / UMAX).pow(2).mean()
            up = u
        opt.zero_grad()
        (loss / H).backward()
        nn.utils.clip_grad_norm_(pi.parameters(), 1.0)
        opt.step()
    for p in model.parameters():
        p.requires_grad_(True)


Q0E, QTE = tasks(30, torch.Generator().manual_seed(9999))


def test(ctrl_fn):
    J, fin, _ = rollout(ctrl_fn(), Q0E, QTE, torch.Generator().manual_seed(4242))
    return round(J.mean().item(), 4), round(fin.mean().item(), 4)


def run_wm(seed):
    gen = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    model, pi = mlp(8 + 2 * HIST, 128, 4), mlp(12 + 2 * HIST, 64, 2)
    D, t_fit, curve = None, 0.0, []
    for rnd in range(5):  # 5 rund × 10 epizodów = 50 epizodów
        q0, qt = tasks(10, gen)
        if rnd == 0:  # eksploracja: PD o losowych wzmocnieniach + szum
            Kx = torch.cat([1 + 7 * torch.rand(10, 2, generator=gen), torch.zeros(10, 2), 0.05 + 0.25 * torch.rand(10, 2, generator=gen)], 1)
            _, _, rec = rollout(pid(Kx), q0, qt, gen, noise=0.15)
        else:
            _, _, rec = rollout(policy_ctrl(pi), q0, qt, gen, noise=0.05)
        D = to_data(rec, D)
        t0 = time.time()
        ostd, mloss = fit_model(model, D, gen)
        train_policy(pi, model, ostd, D, gen)
        t_fit += time.time() - t0
        J, fin = test(lambda: policy_ctrl(pi))
        curve.append({"epizody": 10 * (rnd + 1), "J": J, "J_konc": fin, "model_mse": round(mloss, 4)})
        print(f"  WM seed {seed} po {10*(rnd+1)} epizodach: J={J} J_konc={fin} model_mse={mloss:.4f}", flush=True)
    return curve, round(t_fit, 1)


if __name__ == "__main__":
    out = {"delay_ms": DELAY * 10, "pid50": [], "wm": [], "wm_train_s": []}
    t0 = time.time()
    g = torch.Generator().manual_seed(777)
    Ko, Kg = tune_pid_oracle(g), tune_pid_oracle(g, ff=gravity)
    out["pid_oracle"], out["pd_gravcomp_oracle"] = test(lambda: pid(Ko.repeat(30, 1))), test(lambda: pid(Kg.repeat(30, 1), gravity))
    out["pid_oracle_K"], out["pd_gravcomp_oracle_K"] = [round(x, 3) for x in Ko.tolist()], [round(x, 3) for x in Kg.tolist()]
    print(f"PID-oracle J,J_konc={out['pid_oracle']}  PID+komp.grawitacji-oracle={out['pd_gravcomp_oracle']}  ({time.time()-t0:.0f}s)", flush=True)
    for s in range(a.seeds):
        K = tune_pid_50(torch.Generator().manual_seed(100 + a.seed0 + s))
        out["pid50"].append(test(lambda: pid(K.repeat(30, 1))))
        print(f"PID-50 seed {s}: J,J_konc={out['pid50'][-1]}", flush=True)
    for s in range(a.seeds):
        curve, tf = run_wm(a.seed0 + s)
        out["wm"].append(curve)
        out["wm_train_s"].append(tf)
    out["macs_polityka"] = (12 + 2 * HIST) * 64 + 64 * 64 + 64 * 2
    out["macs_model"] = (8 + 2 * HIST) * 128 + 128 * 128 + 128 * 4
    json.dump(out, open(a.out, "w"), indent=1)
    print("WYNIK", json.dumps({"pid_oracle": out["pid_oracle"], "pd_gravcomp_oracle": out["pd_gravcomp_oracle"], "pid50": out["pid50"],
                               "wm_50ep": [c[-1]["J"] for c in out["wm"]], "wm_train_s": out["wm_train_s"]}))
