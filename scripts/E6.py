"""E6 (TYLKO symulacja) — wizja dwiema drogami: planista widzi obraz z kamery na nadgarstku co 1 s, szybka droga co klatkę
dostaje tylko położenie celu w obrazie i poprawia cel serwa (plans/E6.json).

Zadanie: utrzymać punkt narzędzia na ruchomym obiekcie widzianym tylko kamerą na nadgarstku. Obiekt = punkt narzędzia
w ruchomej konfiguracji q*(t); błąd = odległość punktu narzędzia od obiektu / SCALE. Kamera 16 × 16 pikseli, klatka co FR
kroków, dostępna LAT kroków po naświetleniu; wiadomość do serwa dociera po d krokach; wykonawca PD + grawitacja przy napędzie
(wzmocnienia z E5c) śledzi cel serwa = plan (K = 8 punktów, interpolacja) + poprawka szybkiej drogi.

Rodziny: PLAN (planista z pikselami), PLAN_PKT (planista z położeniami w obrazie), JEDEN (jedna sieć PLAN + szybka, częściej,
równe mnożenia na sekundę), SZYBKA (sama szybka droga), DWIE (PLAN zamrożony + szybka droga), KLAS (serwowanie wizyjne co
klatkę: detektor, stała głębokość, prędkość z 4 klatek, kinematyka odwrotna), KLAS_PLAN (klasyka co 1 s, sinusoida, opisowo).

Użycie (logs/E6/):
  E6.py ref   --body C1                                     próg po zmianie (KLAS) i sprawdzenie klasyki
  E6.py train --body C1 --learner PLAN --seed 0 --lr 1e-3 [--steps 2400 --evals 2400,4800 --tag E6 --no_eval]
  E6.py adapt --body C1 --learner DWIE --seed 0 --lr 1e-3
"""
import argparse
import importlib.util
import json
import math
import os
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("E5c", ROOT / "scripts" / "E5c.py")
E5c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E5c)
E5b, E2, mlp, n_params = E5c.E5b, E5c.E2, E5c.mlp, E5c.n_params

OUT = ROOT / "logs" / "E6"
FAMILIES = ("PLAN", "PLAN_PKT", "JEDEN", "SZYBKA", "DWIE", "KLAS", "KLAS_PLAN")
LEARNED = ("PLAN", "PLAN_PKT", "JEDEN", "SZYBKA", "DWIE")
M, K, FR, LAT, PIX, CLIP, CLIP_DT, SIG = 100, 8, 2, 2, 16, 8, 10, 1.0
BUDGET, UPDATES, FT_STEPS, CRIT, NOISE_SEED, CAM_ROT, FLIP_MEAN = 10, (1, 2, 3, 4, 6, 8), 200, 1.10, 4242, 15.0, 100
GX = torch.arange(PIX, dtype=torch.float32) - (PIX - 1) / 2
TABLE_Z, Q_SEED = 0.02, (0.0, -1.75, 1.95, 0.95, 0.0, 0.79)  # C2: wysokość punktu chwytu nad stołem; postawa „chwytak w dół”
NMOV = {"C1": 2, "C2": 3}  # stawy poruszające obiektem i używane przez kinematykę odwrotną klasyki (C2: ramię; nadgarstek i szczęka stałe)
FAR = torch.tensor(1e3)


# ---------- kamery i kinematyka ----------
def rot2(a):
    c, s = torch.cos(a), torch.sin(a)
    return torch.stack([torch.stack([c, -s], -1), torch.stack([s, c], -1)], -2)


class CamC1:
    """Ramię 2-członowe; kamera na końcu, patrzy prostopadle do płaszczyzny; obraz obrócony o q1 + q2."""
    L1, L2, HALF, SCALE, dim = 0.12, 0.14, 0.06, 0.26, 2

    def pose(s, q):
        a1, a12 = q[:, 0], q[:, 0] + q[:, 1]
        return torch.stack([s.L1 * torch.cos(a1) + s.L2 * torch.cos(a12), s.L1 * torch.sin(a1) + s.L2 * torch.sin(a12)], 1), a12

    def tool(s, q):
        return s.pose(q)[0]

    def project(s, q, p, rot=0.0):
        t, a = s.pose(q)
        rel = (rot2(-(a + math.radians(rot))) @ (p - t)[:, :, None])[:, :, 0]
        return rel * (PIX / 2) / s.HALF

    def unproject(s, q, uv):
        t, a = s.pose(q)
        return t + (rot2(a) @ (uv * s.HALF / (PIX / 2))[:, :, None])[:, :, 0]

    def ik(s, p, q_ref, lo, hi):
        """Analitycznie; gałąź łokcia jak w q_ref."""
        r2 = (p**2).sum(1)
        c2 = ((r2 - s.L1**2 - s.L2**2) / (2 * s.L1 * s.L2)).clamp(-1, 1)
        q2 = torch.where(q_ref[:, 1] >= 0, 1.0, -1.0) * torch.acos(c2)
        q1 = torch.atan2(p[:, 1], p[:, 0]) - torch.atan2(s.L2 * torch.sin(q2), s.L1 + s.L2 * torch.cos(q2))
        q1 = q1 + 2 * math.pi * torch.round((q_ref[:, 0] - q1) / (2 * math.pi))
        return torch.max(torch.min(torch.stack([q1, q2], 1), hi), lo)


def quat_mat(w, x, y, z):
    return torch.tensor([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]], dtype=torch.float32)


def axis_rot(axis, a):
    """Obrót o kąt a (n,) wokół stałej osi jednostkowej (Rodrigues) → (n, 3, 3)."""
    k = torch.tensor(axis, dtype=torch.float32)
    Kx = torch.tensor([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]], dtype=torch.float32)
    s, c = torch.sin(a)[:, None, None], torch.cos(a)[:, None, None]
    return torch.eye(3) + s * Kx + (1 - c) * (Kx @ Kx)


class CamC2:
    """SO-ARM100: kinematyka z modelu MuJoCo (ciała Rotation_Pitch … Fixed_Jaw, każde z jednym zawiasem w początku układu).
    Punkt narzędzia między szczękami; kamera z boku stałej szczęki, oś optyczna na punkt narzędzia."""
    SCALE, dim, TOOL, CAM, FOV = 0.2, 3, (0.0, -0.085, 0.0), (0.035, -0.02, 0.0), 35.0

    def __init__(s, model):
        s.chain = []
        for b in range(2, 7):  # Rotation_Pitch, Upper_Arm, Lower_Arm, Wrist_Pitch_Roll, Fixed_Jaw; zawiasy 0..4
            j = [j for j in range(model.njnt) if model.jnt_bodyid[j] == b][0]
            assert abs(model.jnt_pos[j]).sum() == 0 and model.body_parentid[b] == b - 1
            s.chain.append((torch.tensor(model.body_pos[b], dtype=torch.float32), quat_mat(*model.body_quat[b]), tuple(float(x) for x in model.jnt_axis[j]), j))
        tool, cam = torch.tensor(s.TOOL), torch.tensor(s.CAM)
        z = (tool - cam) / (tool - cam).norm()
        x = torch.tensor([0.0, 0.0, 1.0])
        s.cam_loc, s.tool_loc, s.depth = cam, tool, float((tool - cam).norm())
        s.axes = torch.stack([x, torch.linalg.cross(z, x), z])  # wiersze: osie kamery w układzie szczęki
        s.f = (PIX / 2) / math.tan(math.radians(s.FOV))

    def frame(s, q):
        n = q.shape[0]
        R, p = torch.eye(3).expand(n, 3, 3), torch.zeros(n, 3)
        for pos, Rq, axis, j in s.chain:
            p = p + R @ pos
            R = R @ Rq @ axis_rot(axis, q[:, j])
        return p, R

    def tool(s, q):
        p, R = s.frame(q)
        return p + R @ s.tool_loc

    def project(s, q, p_obj, rot=0.0):
        p, R = s.frame(q)
        rel = (R.transpose(1, 2) @ (p_obj - p)[:, :, None])[:, :, 0] - s.cam_loc
        c = rel @ s.axes.T  # (n, 3) w układzie kamery
        uv = s.f * c[:, :2] / c[:, 2:3].clamp(min=1e-3)
        uv = (rot2(torch.tensor(-math.radians(rot))) @ uv[:, :, None])[:, :, 0]
        return torch.where(c[:, 2:3] > 0.02, uv, FAR)

    def unproject(s, q, uv):
        """Promień z kamery przecięty ze stołem z = TABLE_Z (stół skalibrowany); gdy promień nie trafia w stół — głębokość nominalna."""
        p, R = s.frame(q)
        c = p + R @ s.cam_loc
        ray = (R @ (torch.cat([uv / s.f, torch.ones(len(uv), 1)], 1) @ s.axes)[:, :, None])[:, :, 0]
        lam = torch.where(ray[:, 2] < -0.05, (TABLE_Z - c[:, 2]) / ray[:, 2].clamp(max=-0.05), torch.full_like(ray[:, 2], s.depth))
        return c + lam[:, None] * ray

    def ik(s, p_t, q_ref, lo, hi, iters=6, lam=0.02):
        """Tłumione najmniejsze kwadraty na stawach 0–2; nadgarstek i szczęka jak w q_ref (przy 4 stawach na 3 współrzędne
        rozwiązanie dryfowało w kierunku zerowym — wyrocznia z pełną wiedzą miała J 0,124 zamiast 0,017)."""
        q = q_ref.clone()
        for _ in range(iters):
            Jc = jac(s, q)[:, :, :3]
            e = p_t - s.tool(q)
            dq = Jc.transpose(1, 2) @ torch.linalg.solve(Jc @ Jc.transpose(1, 2) + lam**2 * torch.eye(3), e[:, :, None])
            q = torch.max(torch.min(torch.cat([q[:, :3] + dq[:, :, 0], q[:, 3:]], 1), hi), lo)
        return q


def jac(cam, q, h=1e-4):
    p0 = cam.tool(q)
    return torch.stack([(cam.tool(q + h * torch.eye(q.shape[1])[j]) - p0) / h for j in range(q.shape[1])], 2)


_CAMS = {}


def cam_of(body):
    if body.name not in _CAMS:
        _CAMS[body.name] = CamC1() if body.name == "C1" else CamC2(body.sim.m)
    return _CAMS[body.name]


# ---------- obraz i detektor ----------
def render(uv, gen=None, noise=0.02):
    """Jasny punkt (Gauss σ = 1 px) na ciemnym tle; wiersze = v, kolumny = u; uv daleko → pusty obraz."""
    ey = torch.exp(-((GX[None] - uv[:, 1:2]) ** 2) / (2 * SIG**2))
    ex = torch.exp(-((GX[None] - uv[:, 0:1]) ** 2) / (2 * SIG**2))
    img = ey[:, :, None] * ex[:, None, :]
    if gen is not None:
        img = img + noise * torch.randn(img.shape, generator=gen)
    return img


def detect(img):
    """Środek jasności powyżej połowy maksimum; brak obiektu, gdy maksimum < 0,3 → (0, 0) i flaga 0."""
    m = img.flatten(1).amax(1)
    w = (img - 0.5 * m[:, None, None]).clamp(min=0)
    s = w.sum((1, 2)) + 1e-6
    uv = torch.stack([(w.sum(1) * GX).sum(1) / s, (w.sum(2) * GX).sum(1) / s], 1)
    found = (m > 0.3).float()
    return uv * found[:, None], found


# ---------- zadania ----------
def phase_fn(f, gen, flips, T=420, pre=120, mean=FLIP_MEAN, dt=0.01):
    """Faza ruchu φ(t) (n, 1): ω·t, albo ze zmianami kierunku w losowych chwilach (średnio co `mean` kroków; pozycja ciągła)."""
    w = 2 * math.pi * f  # (n, 1)
    if not flips:
        return lambda t: w * t * dt
    s = 1.0 - 2.0 * ((torch.rand(f.shape[0], T + pre, generator=gen) < 1.0 / mean).cumsum(1) % 2).float()
    phase = w * dt * (s.cumsum(1) - s[:, :pre].sum(1, keepdim=True))
    return lambda t: phase[:, min(max(t + pre, 0), T + pre - 1)][:, None]


def make_task(body, n, gen, A_scale, f, flips, T):
    """C1: obiekt = punkt narzędzia w konfiguracji q*(t) (sinus na oba stawy; ruch w płaszczyźnie ramienia), start q*(0) ± 0,1.
    C2: obiekt na stole (z = TABLE_Z), sinus w x i y wokół środka w zasięgu; start z kinematyki odwrotnej (stawy 0–2) z
    postawy „chwytak w dół” do punktu ± 1,5 cm nad obiektem, nadgarstek losowy w 0,7–1,2 rad."""
    lo, hi, nj, cam = body.lo, body.hi, body.nj, cam_of(body)
    phi = phase_fn(f, gen, flips, T=T)
    if body.name == "C1":
        A = A_scale * torch.ones(n, nj)
        c = lo + A + (hi - lo - 2 * A) * torch.rand(n, nj, generator=gen)
        ph = 2 * math.pi * torch.rand(n, nj, generator=gen)
        obj = lambda t: cam.tool(c + A * torch.sin(ph + phi(t)))
        q0 = ((c + A * torch.sin(ph)) + 0.1 * (2 * torch.rand(n, nj, generator=gen) - 1)).clamp(lo, hi)
        return q0, obj
    m = 4 * n  # kandydaci: start przyjęty, gdy kinematyka odwrotna trafia (< 5 mm), kamera patrzy w dół i widzi obiekt
    ctr = torch.stack([0.24 * torch.rand(m, generator=gen) - 0.12, -0.12 - 0.12 * torch.rand(m, generator=gen)], 1)
    A = (A_scale.repeat(4, 1) if torch.is_tensor(A_scale) else torch.full((m, 1), A_scale)) * torch.ones(m, 2)
    ph = 2 * math.pi * torch.rand(m, 2, generator=gen)
    seed_q = torch.tensor(Q_SEED).expand(m, 6).clone()
    seed_q[:, 3] = 0.7 + 0.5 * torch.rand(m, generator=gen)
    seed_q[:, 4] = 0.6 * torch.rand(m, generator=gen) - 0.3
    p0 = torch.cat([ctr + A * torch.sin(ph), torch.full((m, 1), TABLE_Z)], 1)
    start = p0 + torch.cat([0.03 * torch.rand(m, 2, generator=gen) - 0.015, 0.015 * torch.rand(m, 1, generator=gen)], 1)
    q0 = cam.ik(start, seed_q, lo, hi, iters=30)
    _, R = cam.frame(q0)
    ok = ((cam.tool(q0) - start).norm(dim=1) < 0.005) & (-(R @ cam.axes[2])[:, 2] > 0.5) & (cam.project(q0, p0).abs().amax(1) < 6)
    idx = torch.cat([torch.nonzero(ok)[:, 0], torch.nonzero(~ok)[:, 0]])[:n]
    assert ok[idx].float().mean() > 0.95, ok.float().mean()
    ctr, A, ph = ctr[idx], A[idx], ph[idx]
    obj = lambda t: torch.cat([ctr + A * torch.sin(ph + phi(t)), torch.full((n, 1), TABLE_Z)], 1)
    return q0[idx], obj


def tasks_e6(body, n, seed, f=0.5, kind="moving"):
    g = torch.Generator().manual_seed(seed)
    A = 0.0 if kind == "static" else (0.4 if body.name == "C1" else 0.04)
    return make_task(body, n, g, A, torch.full((n, 1), f), kind == "flips", 420)


def batch_tasks_e6(body, B, gen, f_lo=0.2, f_hi=1.0, p_mov=0.5, flips=False):
    mov = (torch.rand(B, 1, generator=gen) < p_mov).float()
    A = mov * (0.5 if body.name == "C1" else 0.06) * torch.rand(B, 1, generator=gen)
    q0, obj = make_task(body, B, gen, A, f_lo + (f_hi - f_lo) * torch.rand(B, 1, generator=gen), flips, M + 20)
    return q0, 0.1 * torch.randn(B, body.nj, generator=gen), obj


# ---------- rodziny ----------
def state_in(q, dq):
    return torch.cat([torch.sin(q), torch.cos(q), dq / 5], 1)


class Plan(nn.Module):
    """Planista: 8 klatek co 100 ms (piksele) + stan → K punktów (przesunięcia od bieżącego q). Co Mp kroków."""
    kind, fast = "PLAN", None

    def __init__(s, body, width=64, Mp=M):
        super().__init__()
        s.nj, s.Mp = body.nj, Mp
        s.net = mlp(s.n_in(body), width, K * body.nj)
        nn.init.zeros_(s.net[-1].weight)
        nn.init.zeros_(s.net[-1].bias)

    def n_in(s, body):
        return CLIP * PIX * PIX + 3 * body.nj

    def feats(s, imgs, kps, found):
        return imgs.flatten(1)

    def plan(s, q, dq, imgs, kps, found):
        return q[:, None] + s.net(torch.cat([s.feats(imgs, kps, found), state_in(q, dq)], 1)).view(-1, K, s.nj)


class PlanPkt(Plan):
    kind = "PLAN_PKT"

    def n_in(s, body):
        return 3 * CLIP + 3 * body.nj

    def feats(s, imgs, kps, found):
        return torch.cat([kps.flatten(1) / (PIX / 2), found], 1)


class Fast(nn.Module):
    """Szybka droga: położenie celu w obrazie (bieżąca i poprzednia klatka, flagi) + stan + (cel z planu − q) → poprawka Δq."""

    def __init__(s, nj, width=32):
        super().__init__()
        s.net = mlp(6 + 4 * nj, width, nj)
        nn.init.zeros_(s.net[-1].weight)
        nn.init.zeros_(s.net[-1].bias)

    def forward(s, k1, k0, f1, f0, q, dq, qr):
        return s.net(torch.cat([k1 / (PIX / 2), k0 / (PIX / 2), f1[:, None], f0[:, None], state_in(q, dq), qr - q], 1))


class Dwie(nn.Module):
    kind = "DWIE"

    def __init__(s, body):
        super().__init__()
        s.planner, s.fast, s.Mp = Plan(body), Fast(body.nj), M

    def plan(s, *a):
        return s.planner.plan(*a)


class Szybka(nn.Module):
    kind, Mp = "SZYBKA", None

    def __init__(s, body):
        super().__init__()
        s.fast = Fast(body.nj)


def jeden_shape(body):
    """Szerokość i rytm JEDEN: parametry ≈ PLAN + szybka droga, mnożenia na sekundę równe (parametry × wywołania)."""
    P, Fa = n_params(Plan(body)), n_params(Fast(body.nj))
    w = min(range(48, 97), key=lambda w: abs(n_params(Plan(body, w)) - (P + Fa)))
    Jp = n_params(Plan(body, w))
    return w, round(Jp / (P / M + Fa / FR)), {"PLAN": P, "SZYBKA": Fa, "JEDEN": Jp}


class Klas:
    """Serwowanie wizyjne co klatkę: położenie obiektu w bazie (stała głębokość, kinematyka w chwili klatki), prędkość
    z prostej przez 4 ostatnie klatki, przewidywanie na chwilę przyłożenia, kinematyka odwrotna, prędkość przez J⁺."""
    kind, Mp, fast = "KLAS", None, None

    def __init__(s, body, n=4):  # n = liczba klatek do prędkości (E6: 4; E6b stroi ją osobno dla opóźnienia klatki)
        s.cam, s.lo, s.hi, s.nik, s.n = cam_of(body), body.lo, body.hi, NMOV[body.name], n
        tau = -FR * torch.arange(n, dtype=torch.float32) * 0.01
        s.pinv = torch.linalg.pinv(torch.stack([torch.ones(n), tau], 1))  # (2, n)

    def msg(s, hist, t, t_a, d, q_start):
        P = torch.stack(hist[-s.n:][::-1], 1) if len(hist) >= s.n else torch.stack([hist[-1]] * s.n, 1)  # (partia, n, dim), [0] najnowsze
        coef = torch.einsum("pc,ncj->npj", s.pinv, P)
        v = coef[:, 1]
        pp = coef[:, 0] + v * (t + d - t_a) * 0.01
        qr = s.cam.ik(pp, q_start, s.lo, s.hi)
        J = jac(s.cam, qr)[:, :, : s.nik]
        vr = (J.transpose(1, 2) @ torch.linalg.solve(J @ J.transpose(1, 2) + 1e-4 * torch.eye(J.shape[1]), v[:, :, None]))[:, :, 0]
        return qr, torch.cat([vr, torch.zeros(len(qr), qr.shape[1] - s.nik)], 1)


class KlasPlan:
    """Klasyka co 1 s: dopasowanie sinusoidy (E5c.KlasSin) do 8 położeń obiektu w bazie, 8 punktów przez kinematykę odwrotną."""
    kind, fast = "KLAS_PLAN", None

    def __init__(s, body):
        s.cam, s.lo, s.hi, s.sin, s.Mp = cam_of(body), body.lo, body.hi, E5c.KlasSin(K), M

    def plan_pos(s, P, d):
        return s.sin.plan(None, None, P, M, d + LAT)  # (n, K, dim); klip[0] z chwili t_k − LAT

    def to_joints(s, pp, q_hold):
        out, q = [], q_hold
        for j in range(K):
            q = s.cam.ik(pp[:, j], q, s.lo, s.hi)
            out.append(q)
        return torch.stack(out, 1)


def make(family, body, seed):
    if family == "KLAS":
        return Klas(body)
    if family == "KLAS_PLAN":
        return KlasPlan(body)
    torch.manual_seed(60_000 + 97 * seed + FAMILIES.index(family))
    if family == "PLAN":
        return Plan(body)
    if family == "PLAN_PKT":
        return PlanPkt(body)
    if family == "JEDEN":
        w, Mj, _ = jeden_shape(body)
        L = Plan(body, w, Mj)
        L.kind = "JEDEN"
        return L
    if family == "SZYBKA":
        return Szybka(body)
    return Dwie(body)


# ---------- pętla ----------
def rollout(L, body, plant, q, dq, tgt, T, d, ex, gen=None, noise=0.0, train=False, rot=0.0, freeze=False, kp_override=None,
            kp_rec=None):
    """Wspólna pętla. Klatka z chwili t_c (co FR kroków, także sprzed epizodu, ramię w q0) jest dostępna w t_c + LAT.
    Wiadomości (plan, poprawka, cel klasyki) docierają do napędu po d krokach; przed pierwszą napęd daje 0."""
    kp, kd, grav, umax = ex
    cam, n, nj = cam_of(body), q.shape[0], q.shape[1]
    pgen = None if gen is None else torch.Generator().manual_seed(int(torch.randint(0, 2**31, (1,), generator=gen)))
    frames = {}  # t_c → (img, kp, found, q_obs)

    def capture(tc, qq, qo):
        uv = cam.project(qq, tgt(tc), rot)
        img = render(uv, pgen)
        k_, f_ = detect(img)
        if kp_rec is not None:
            kp_rec[tc] = (k_.detach(), f_.detach())
        if kp_override is not None:
            k_, f_ = kp_override[tc]
        frames[tc] = (img, k_, f_, qo)

    for tc in range(((-LAT - CLIP_DT * (CLIP - 1)) // FR - 1) * FR, 0, FR):  # wielokrotności FR (FR = 2, LAT = 2: od −74 jak w biegu głównym)
        capture(tc, q, q)
    plans, corrs, klas, hist = [], [], [], []
    frozen, err, loss, up, q_init = None, torch.zeros(n), 0.0, None, q.clone()
    planner = getattr(L, "Mp", None)
    for t in range(T):
        if gen is not None:
            qo, dqo = q + noise * 0.002 * torch.randn(n, nj, generator=gen), dq + noise * 0.02 * torch.randn(n, nj, generator=gen)
        else:
            qo, dqo = q, dq
        if t % FR == 0:
            capture(t, q, qo)
        t_a = ((t - LAT) // FR) * FR  # najnowsza dostępna klatka
        if planner is not None and t % planner == 0:
            ts = [round((t_a - CLIP_DT * i) / FR) * FR for i in range(CLIP)]  # najbliższa istniejąca klatka; przy FR = 2 bez zmian
            if L.kind == "KLAS_PLAN":
                P = torch.stack([cam.unproject(frames[x][3], frames[x][1]) for x in ts], 1)
                W = L.to_joints(L.plan_pos(P, d), torch.cat([qo[:, :3], q_init[:, 3:]], 1))
            else:
                W = L.plan(qo, dqo, torch.stack([frames[x][0] for x in ts], 1), torch.stack([frames[x][1] for x in ts], 1),
                           torch.stack([frames[x][2] for x in ts], 1))
            plans.append((t, W))
            frozen = frames[t_a]
        new_frame = (t - LAT) % FR == 0
        if new_frame and L.kind == "KLAS":
            _, k1, f1, qc = frames[t_a]
            p_est = cam.unproject(qc, k1)
            hist.append(p_est if not hist else torch.where(f1[:, None] > 0, p_est, hist[-1]))
            q_start = q_init if not klas else torch.cat([klas[-1][1][:, :3], q_init[:, 3:]], 1)  # C2: nadgarstek i szczęka jak na starcie
            klas.append((t, *L.msg(hist, t, t_a, d, q_start)))
        if new_frame and getattr(L, "fast", None) is not None:
            (_, k1, f1, _), (_, k0, f0, _) = frames[t_a], frames[t_a - FR]
            if freeze and frozen is not None:
                k1, f1, k0, f0 = frozen[1], frozen[2], frozen[1], frozen[2]
            if plans:
                ts_, W = plans[-1]
                qr_next, _ = E5c.reference(W, t + d - ts_, planner, d)
                base = None
            else:
                qr_next, base = qo, qo
            zn = (frames[t_a][3], float(t - t_a)) if getattr(L, "znacznik", False) else ()  # E6b: kąty stawów z chwili klatki i wiek klatki
            corrs.append((t, base, L.fast(k1, k0, f1, f0, qo, dqo, qr_next, *zn)))
        # napęd: najnowsze wiadomości, które już dotarły
        qr = vr = None
        arrived = [p for p in plans if p[0] + d <= t]
        if arrived:
            ts_, W = arrived[-1]
            qr, vr = E5c.reference(W, t - ts_, planner, d)
        ca = [c for c in corrs if c[0] + d <= t]
        if ca:
            ts_, base, delta = ca[-1]
            if base is not None:
                qr, vr = base + delta, torch.zeros_like(delta)
            elif qr is not None:
                qr = qr + delta
        ka = [k for k in klas if k[0] + d <= t]
        if ka:
            ts_, qk, vk = ka[-1]
            qr, vr = qk + vk * (t - ts_ - d) * 0.01, vk
        if qr is None:
            u = torch.zeros(n, nj)
        else:
            u = (kp * (qr - qo) + kd * (vr - dqo) + grav(qr)).clamp(-umax, umax)
        q, dq = plant(q, dq, u)
        e = (cam.tool(q) - tgt(t + 1)) / cam.SCALE
        err = err + e.norm(dim=1)
        if train:
            loss = loss + F.smooth_l1_loss(e, torch.zeros_like(e), beta=0.05)
            if up is not None:
                loss = loss + 1e-2 * ((u - up) / umax).pow(2).mean()
            up = u
    return torch.nan_to_num(err / T, nan=1e9, posinf=1e9), loss / T


def J_of(L, body, world, task, ex, **kw):
    q0, tgt = task
    with torch.no_grad():
        J, _ = rollout(L, body, body.plant(world, q0), q0, torch.zeros_like(q0), tgt, world.p.T, world.p.delay, ex,
                       gen=torch.Generator().manual_seed(NOISE_SEED), noise=world.p.noise, **kw)
    return J


def trainable(L):
    if L.kind == "DWIE":  # etap szybki: planista zamrożony (jak OSOBNO w E5b)
        for p in L.planner.parameters():
            p.requires_grad_(False)
    return [p for p in L.parameters() if p.requires_grad]


def train_e6(L, body, plants, steps, lr, gen, ex, params=None, B=256, ckpt=None, evals=(), on_eval=None, val=None, before=None, **task_kw):
    params, val = (trainable(L) if params is None else params), ({} if val is None else val)
    opt, start = torch.optim.Adam(params, lr), 0
    if ckpt is not None and ckpt.exists():
        c = torch.load(ckpt)
        L.load_state_dict(c["model"])
        opt.load_state_dict(c["opt"])
        gen.set_state(c["gen"])
        start, _ = c["step"], val.update(c["val"])
    for i in range(start, steps):
        if before is not None:  # E6b: np. losowanie opóźnienia klatki przed krokiem uczenia
            before(gen)
        arm = plants[torch.randint(0, len(plants), (), generator=gen).item()]
        q, dq, tgt = batch_tasks_e6(body, B, gen, **task_kw)
        _, loss = rollout(L, body, body.plant(arm), q, dq, tgt, M + 10, body.delay_of(arm), ex, gen=gen, train=True)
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


def eval_set(L, body, ex, extra=False):
    """J w zakresie opóźnień 4–6 (tarcia C1) na obiekcie ruchomym (główna) i nieruchomym (kontrola); kamera obrócona o 15°
    (d = 5); dla DWIE kanał przecięty i atrapy."""
    res = {}
    mov, sta = tasks_e6(body, 30, 9998), tasks_e6(body, 30, 9997, kind="static")
    for d in (4, 5, 6):
        for b in body.frics:
            w = body.world(d, b)
            key = f"d{d}_b{b}"
            res[key + "_moving"] = round(J_of(L, body, w, mov, ex).mean().item(), 5)
            res[key + "_static"] = round(J_of(L, body, w, sta, ex).mean().item(), 5)
            if extra:
                res[key + "_moving_przeciety"] = round(J_of(L, body, w, mov, ex, freeze=True).mean().item(), 5)
                rec = {}
                q0, tg = mov
                other = (q0.roll(1, 0), lambda t: tg(t).roll(1, 0))
                J_of(L, body, w, other, ex, kp_rec=rec)
                res[key + "_moving_atrapy"] = round(J_of(L, body, w, mov, ex, kp_override=rec).mean().item(), 5)
    res["d5_obrot15_moving"] = round(J_of(L, body, body.world(5, 1.0), mov, ex, rot=CAM_ROT).mean().item(), 5)
    return res


def adapt(L, body, ex, seed, lr, thr):
    """Zmiana: obiekt zmienia kierunek ruchu (średnio co 1 s). Próby: epizody 3 s w prawdziwym świecie (d = 5); po próbach
    z UPDATES dostrajanie 200 kroków na ruchu ze zmianami kierunku w modelu (C1 symulator, C2 model świata); KLAS bez zmian."""
    world, task = body.world(5, 1.0), tasks_e6(body, 30, 9998, kind="flips")
    gen = torch.Generator().manual_seed(81_000 + 31 * seed)
    curve = [round(J_of(L, body, world, task, ex).mean().item(), 5)]
    for trial in range(1, BUDGET + 1):
        q0, tgt = tasks_e6(body, 1, 91_000 + 97 * seed + trial, kind="flips")
        with torch.no_grad():
            rollout(L, body, body.plant(world, q0), q0, torch.zeros_like(q0), tgt, world.p.T, 5, ex, gen=gen, noise=world.p.noise)
        if trial in UPDATES and L.kind in LEARNED:
            plant = E5b.WMPlant(body.wm, 5) if body.name == "C2" else world
            train_e6(L, body, [plant], FT_STEPS, lr, gen, ex, params=[p for p in L.parameters()], p_mov=1.0, flips=True)
        curve.append(round(J_of(L, body, world, task, ex).mean().item(), 5))
    return {"curve": curve, "proby_do_kryterium": E2.trials_after(curve, thr), "prog": thr}


def executor(body):
    k = json.load(open(ROOT / "logs" / "E5c" / f"ref_{body.name}_M{M}.json"))  # wzmocnienia wykonawcy z E5c (te same dla wszystkich)
    return k["kp"], k["kd"], E5c.gravity_c(body), body.umax


# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ref", "train", "adapt"])
    ap.add_argument("--body", default="C1")
    ap.add_argument("--learner", default="PLAN")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--steps", type=int, default=2400)
    ap.add_argument("--evals", default="")
    ap.add_argument("--tag", default="E6")
    ap.add_argument("--no_eval", action="store_true")
    ap.add_argument("--plan_tag", default=None)
    a = ap.parse_args()
    torch.set_num_threads(1)
    OUT.mkdir(parents=True, exist_ok=True)
    body, t0 = E5b.body_of(a.body, a.seed), time.perf_counter()
    ex = executor(body)
    if a.cmd == "ref":  # przed pilotem: klasyka na celu ruchomym i próg po zmianie
        f = OUT / f"ref_{a.body}.json"
        if f.exists():
            return
        L, w = Klas(body), body.world(5, 1.0)
        out = {"J_KLAS_ruchomy": J_of(L, body, w, tasks_e6(body, 30, 9998), ex).mean().item(),
               "J_KLAS_po_zmianie": J_of(L, body, w, tasks_e6(body, 30, 9998, kind="flips"), ex).mean().item(),
               "J_KLAS_PLAN_ruchomy": J_of(KlasPlan(body), body, w, tasks_e6(body, 30, 9998), ex).mean().item(),
               "jeden": jeden_shape(body)}
        out = {k: (round(v, 5) if isinstance(v, float) else v) for k, v in out.items()} | {"prog": round(CRIT * out["J_KLAS_po_zmianie"], 5)}
        json.dump(out, open(f, "w"), indent=1)
        print(a.body, out, flush=True)
        return
    stem = f"{a.tag}_{a.body}_{a.learner}_s{a.seed}"
    if a.cmd == "train":
        f = OUT / f"{stem}.json"
        if f.exists():
            return
        L = make(a.learner, body, a.seed)
        out = {"learner": a.learner, "body": a.body, "seed": a.seed, "lr": a.lr, "steps": a.steps}
        validate = lambda: round(sum(J_of(L, body, body.world(5, 1.0), t, ex).mean().item()
                                     for t in (tasks_e6(body, 30, 4321), tasks_e6(body, 30, 4322, kind="static"))) / 2, 5)
        if a.learner in LEARNED:
            if a.learner == "DWIE":  # planista z PLAN tego samego ziarna (bieg główny lub strojenia)
                L.planner.load_state_dict(torch.load(OUT / f"{a.plan_tag or a.tag}_{a.body}_PLAN_s{a.seed}.pt"))
            gen = torch.Generator().manual_seed(1000 * a.seed + FAMILIES.index(a.learner))
            ck, val = OUT / f"ckpt_{stem}.pt", {}
            train_e6(L, body, body.train_plants(a.seed), a.steps, a.lr, gen, ex, ckpt=ck,
                     evals=tuple(int(x) for x in a.evals.split(",") if x), on_eval=validate, val=val)
            out |= {"params": n_params(L), "Mp": getattr(L, "Mp", None), "J_walidacja_po_krokach": val,
                    "koszt_z_gory": {"kroki_treningu": a.steps, "partia": 256, "horyzont": M + 10, "kroki_symulacji": a.steps * 256 * (M + 10),
                                     "epizody_eksploracji_prawdziwe": E5b.BodyC2.N_EXPLORE if a.body == "C2" else 0,
                                     "uwaga": "DWIE: doliczyć koszt PLAN tego samego ziarna (etap 1)" if a.learner == "DWIE" else ""}}
            torch.save(L.state_dict(), OUT / f"{stem}.pt")
        out["J_walidacja"] = validate()
        if not a.no_eval:
            out["oceny"] = eval_set(L, body, ex, extra=a.learner == "DWIE")
        out["czas_s"] = round(time.perf_counter() - t0, 1)
        json.dump(out, open(f, "w"), indent=1)
        (OUT / f"ckpt_{stem}.pt").unlink(missing_ok=True)
        print(stem, out["J_walidacja"], out["czas_s"], flush=True)
        return
    f = OUT / f"adapt_{stem}.json"
    if f.exists():
        return
    L = make(a.learner, body, a.seed)
    if a.learner in LEARNED:
        L.load_state_dict(torch.load(OUT / f"{stem}.pt"))
    r = adapt(L, body, ex, a.seed, a.lr, json.load(open(OUT / f"ref_{a.body}.json"))["prog"])
    json.dump({"learner": a.learner, "body": a.body, "seed": a.seed} | r | {"czas_s": round(time.perf_counter() - t0, 1)}, open(f, "w"), indent=1)
    print("adapt", stem, r["proby_do_kryterium"], r["curve"][:3], flush=True)


if __name__ == "__main__":
    main()
