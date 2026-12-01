"""ZAMROŻONE kontrole i ewaluator dla ramion o dowolnej liczbie stawów (dodane przy Iteracji 17).
Nie edytować: sumy kontrolne w src/eval/FROZEN.sha256.

Obiekt musi mieć: nj, p (dt, umax, T), tasks(n, gen), rollout(ctrl, q0, qt, gen, hist, noise).
Regulator PID na staw: u = Kp·e + Ki·∫e − Kd·dq, K o kształcie (n, 3, nj), anty-windup jak w controls.py.
Kontrole: „wprost” (u = 0), PID strojony 50 epizodami, PID strojony losowym przeszukiwaniem z zadanym budżetem.
Metryka: J = średni |q − q*| po czasie i stawach na 30 zadaniach (ziarno 9999), szum ze stałego ziarna 4242.
"""
import torch

TEST_SEED, NOISE_SEED, N_TEST = 9999, 4242, 30
K_LO, K_HI = torch.tensor([0.01, 0.01, 0.001]).log(), torch.tensor([5.0, 30.0, 0.5]).log()  # Kp [-], Ki [1/s], Kd [s]


def pid_nd(K, arm, ff=None):
    dt, umax = arm.p.dt, arm.p.umax
    kp, ki, kd = K[:, 0], K[:, 1], K[:, 2]
    I = torch.zeros_like(kp)

    def ctrl(q, dq, qt, buf):
        nonlocal I
        e = qt - q
        ui = (ki * (I + e * dt)).clamp(-umax, umax)
        I = torch.where(ki > 0, ui / ki.clamp(min=1e-9), I)
        u = kp * e + ui - kd * dq
        return u + ff(qt) if ff else u

    return ctrl


def direct(arm):
    """Odruch: komenda = cel, zero przesunięcia."""
    return lambda q, dq, qt, buf: torch.zeros_like(q)


def sample_K_nd(n, nj, gen):
    return (K_LO[None, :, None] + (K_HI - K_LO)[None, :, None] * torch.rand(n, 3, nj, generator=gen)).exp()


def eval_K_nd(arm, K, q0, qt, gen):
    c, m = K.shape[0], q0.shape[0]
    J, _, _ = arm.rollout(pid_nd(K.repeat_interleave(m, 0), arm), q0.repeat(c, 1), qt.repeat(c, 1), gen)
    return J.view(c, m).mean(1)


def tune_pid_search_nd(arm, gen, n_cand, n_tasks, rounds=(), n_pert=0):
    """n_cand losowych kandydatów × n_tasks zadań, potem dla każdego sigma z `rounds`: n_pert perturbacji najlepszego.
    Liczba epizodów = (n_cand + len(rounds)·n_pert)·n_tasks."""
    q0, qt = arm.tasks(n_tasks, gen)
    K = sample_K_nd(n_cand, arm.nj, gen)
    J = eval_K_nd(arm, K, q0, qt, gen)
    best, bj = K[J.argmin()], J.min()
    for sig in rounds:
        K = best * (sig * torch.randn(n_pert, 3, arm.nj, generator=gen)).exp()
        J = eval_K_nd(arm, K, q0, qt, gen)
        if J.min() < bj:
            best, bj = K[J.argmin()], J.min()
    return best


def tune_pid_50_nd(arm, gen):
    """Budżet 50 epizodów: 6 losowych × 5 zadań + 4 perturbacje najlepszego (sigma 0,5) × 5 zadań."""
    return tune_pid_search_nd(arm, gen, 6, 5, rounds=(0.5,), n_pert=4)


def test_J_nd(arm, make_ctrl, hist=None):
    q0, qt = arm.tasks(N_TEST, torch.Generator().manual_seed(TEST_SEED))
    J, fin, _ = arm.rollout(make_ctrl(), q0, qt, torch.Generator().manual_seed(NOISE_SEED), hist=hist)
    return round(J.mean().item(), 4), round(fin.mean().item(), 4)
