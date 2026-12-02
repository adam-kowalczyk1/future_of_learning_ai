"""SO-ARM100 (model z mujoco_menagerie: trs_so_arm100) w MuJoCo, z POZYCYJNYM interfejsem serw — TYLKO symulacja.

Akcja u ∈ [-umax, umax]^6 to przesunięcie komendy pozycji względem celu: cmd = clip(q* + u, zakres stawu).
u = 0 oznacza „wyślij cel wprost” — to, co robi każdy prosty skrypt sterujący. CAŁA komenda dociera do serwa
z opóźnieniem `delay` kroków; zanim dotrze pierwsza, serwo trzyma pozycję startową. Regulator wewnątrz serwa
(kp = 50, tłumienie krytyczne, limit 3,5 N·m), bezwładność wirnika 0,1 i tarcie suche 0,1 pochodzą z modelu
menagerie. Kolizje wyłączone (zadanie w przestrzeni stawów). Opóźnienie komendy i szum pomiaru w opakowaniu,
jak w src/sim/arm.py. Interfejs rollout() zgodny z klasą Arm; dodatkowo nj, lo, hi, tasks(), explore_ctrl().
"""
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np
import torch

XML = "data/dl_menagerie/repo/trs_so_arm100/so_arm100.xml"


@dataclass
class So100Params:
    delay: int = 5  # opóźnienie komendy [kroki po dt]
    noise: float = 1.0  # mnożnik szumu czujników (0,002 rad; 0,02 rad/s)
    dt: float = 0.01
    sub: int = 5  # kroki fizyki na krok sterowania (timestep modelu 0,002 s)
    T: int = 300
    umax: float = 1.0  # maksymalne przesunięcie komendy [rad]


class So100:
    nj = 6
    abs_cmd = True  # model świata i polityka pracują na komendach bezwzględnych (cel + przesunięcie)
    zero_init_policy = True  # polityka resztkowa startuje z odruchu „komenda = cel”

    torque = False  # True w podklasie So100Torque: akcja = znormalizowany moment zamiast komendy pozycji
    passive = None  # opcjonalnie f(qpos) -> (nj,): dodatkowy moment zależny od położenia, stały w obrębie kroku sterowania

    def _load(s, xml):
        return mujoco.MjModel.from_xml_path(xml)

    def __init__(s, p: So100Params | None = None, threads: int = 8, xml: str = XML):
        s.p = p or So100Params()
        s.m = s._load(xml)
        s.m.geom_contype[:], s.m.geom_conaffinity[:] = 0, 0
        assert abs(s.m.opt.timestep * s.p.sub - s.p.dt) < 1e-9
        rng = s.m.jnt_range
        mid, half = rng.mean(1), 0.45 * (rng[:, 1] - rng[:, 0])  # zadania w środkowych 90% zakresu każdego stawu
        s.lo, s.hi = torch.tensor(mid - half, dtype=torch.float32), torch.tensor(mid + half, dtype=torch.float32)
        s._rng, s._pool, s._threads = rng, ThreadPoolExecutor(threads), threads

    def tasks(s, n, gen):
        return s.lo + (s.hi - s.lo) * torch.rand(n, s.nj, generator=gen), s.lo + (s.hi - s.lo) * torch.rand(n, s.nj, generator=gen)

    def explore_ctrl(s, n, gen):
        """Eksploracja w rundzie 0: przesunięcie proporcjonalne do błędu z losowym wzmocnieniem 0..1,5 na staw."""
        kp = 1.5 * torch.rand(n, s.nj, generator=gen)
        return lambda q, dq, qt, buf: kp * (qt - q)

    def rollout(s, ctrl, q0, qt, gen, hist=None, noise=0.0):
        p, (n, nj) = s.p, q0.shape
        H = hist or p.delay
        L = max(p.delay, H)
        datas = [mujoco.MjData(s.m) for _ in range(n)]
        for d, x in zip(datas, q0.double().numpy()):
            d.qpos[:] = x
        chunks = [range(i, n, s._threads) for i in range(min(s._threads, n))]
        qt_np = qt.double().numpy()

        def step(idx, cmd):
            for i in idx:
                datas[i].ctrl[:] = cmd[i]
                if s.passive is not None:
                    datas[i].qfrc_applied[:] = s.passive(datas[i].qpos)
                mujoco.mj_step(s.m, datas[i], p.sub)

        q, dq, eps = q0.clone(), torch.zeros(n, nj), torch.zeros(n, nj)
        if s.torque:  # historia momentów; zanim dotrze pierwsza akcja, moment zerowy
            acts, pending = torch.zeros(n, L * nj), [np.zeros((n, nj))] * p.delay
        else:  # historia przesunięć; na starcie cel + przesunięcie = pozycja startowa („trzymaj pozycję”)
            acts, qt_h, pending = (q0 - qt).repeat(1, L), qt.repeat(1, H), [q0.double().numpy()] * p.delay
        err, fin, rec = torch.zeros(n), torch.zeros(n), []
        for t in range(p.T):
            qo = q + p.noise * 0.002 * torch.randn(n, nj, generator=gen)
            dqo = dq + p.noise * 0.02 * torch.randn(n, nj, generator=gen)
            buf = acts[:, -H * nj :]
            u = ctrl(qo, dqo, qt, buf)
            if noise:
                eps = 0.9 * eps + noise * torch.randn(n, nj, generator=gen)
                u = u + eps
            u = u.clamp(-p.umax, p.umax)
            if s.torque:
                rec.append((qo, dqo, buf, u))
                acts = torch.cat([acts[:, nj:], u], 1)
                pending.append(s.TAU_MAX * u.double().numpy())
            else:
                new_cmd = np.clip(qt_np + u.double().numpy(), s._rng[:, 0], s._rng[:, 1])
                sent = torch.from_numpy(new_cmd).float()
                rec.append((qo, dqo, buf + qt_h, sent))  # zapis dla modelu świata: komendy bezwzględne
                acts = torch.cat([acts[:, nj:], sent - qt], 1)
                pending.append(new_cmd)
            cmd = pending.pop(0)  # komenda wysłana `delay` kroków temu
            list(s._pool.map(lambda idx: step(idx, cmd), chunks))
            q = torch.from_numpy(np.stack([d.qpos for d in datas])).float()
            dq = torch.from_numpy(np.stack([d.qvel for d in datas])).float()
            e = (q - qt).abs().mean(1)
            err += e
            if t >= p.T - 50:
                fin += e
        return torch.nan_to_num(err / p.T, nan=1e9, posinf=1e9), torch.nan_to_num(fin / 50, nan=1e9, posinf=1e9), rec


class So100Torque(So100):
    """To samo ramię i te same parametry mechaniczne, ale BEZ regulatora w serwie: akcja u ∈ [-1, 1]^6 to moment
    znormalizowany limitem 3,5 N·m, opóźniony o `delay` kroków. Służy do oddzielenia pytania o liczbę stopni
    swobody od pytania o gotową pętlę wewnętrzną (interfejs pozycyjny)."""

    torque, abs_cmd, zero_init_policy, TAU_MAX = True, False, False, 3.5

    def _load(s, xml):
        txt = Path(xml).read_text()
        txt = txt.replace('meshdir="assets/"', f'meshdir="{Path(xml).resolve().parent / "assets"}/"')
        txt, n_def = re.subn(r'<position kp="50" dampratio="1" forcerange="-3.5 3.5"/>', f'<motor ctrlrange="-{s.TAU_MAX} {s.TAU_MAX}"/>', txt)
        txt, n_act = re.subn(r'<position (class="\w+" name="\w+" joint="\w+") inheritrange="1"/>', r"<motor \1/>", txt)
        assert n_def == 1 and n_act == 6, (n_def, n_act)
        return mujoco.MjModel.from_xml_string(txt)

    def explore_ctrl(s, n, gen):
        kp, kd = 0.2 + 1.8 * torch.rand(n, s.nj, generator=gen), 0.02 + 0.18 * torch.rand(n, s.nj, generator=gen)
        return lambda q, dq, qt, buf: kp * (qt - q) - kd * dq

    def gravity_ff(s, qt):
        """Znormalizowany moment grawitacji w celu, z PRAWDZIWEGO modelu (kontrola „pełna wiedza o obiekcie”)."""
        d, out = mujoco.MjData(s.m), []
        for x in qt.double().numpy():
            d.qpos[:], d.qvel[:] = x, 0
            mujoco.mj_forward(s.m, d)
            out.append(d.qfrc_bias.copy())
        return torch.tensor(np.stack(out), dtype=torch.float32) / s.TAU_MAX
