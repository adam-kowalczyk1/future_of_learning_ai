"""To samo 2-członowe ramię co src/sim/arm.py, ale liczone przez MuJoCo (niezależny silnik fizyki) — TYLKO symulacja.

Cel: sprawdzić, czy wyniki robotyki nie są artefaktem własnego symulatora. Jeden model MuJoCo zawiera `chunk`
niezależnych ramion (osobne drzewa kinematyczne, bez kolizji), więc krok fizyki dla całego wsadu to jedno
wywołanie mj_step. Różnice względem src/sim/arm.py: tarcie suche jako natywne `frictionloss` MuJoCo (więz,
prawdziwe przyleganie) zamiast tanh; integrator MuJoCo. Opóźnienie, szum czujników, strefa martwa i enkoder
są w opakowaniu, identycznie jak w arm.py. Interfejs rollout() jest taki sam jak w klasie Arm.
"""
import mujoco
import numpy as np
import torch

from src.sim.arm import Arm, ArmParams


def _mjcf(p: ArmParams, n: int) -> str:
    i1, i2 = p.m1 * p.l1**2 / 12, p.m2 * p.l2**2 / 12
    arms = "".join(
        f'<body pos="0 {k} 0"><joint name="a{k}"/><inertial pos="{p.l1/2} 0 0" mass="{p.m1}" diaginertia="1e-6 {i1} {i1}"/>'
        f'<body pos="{p.l1} 0 0"><joint name="b{k}"/><inertial pos="{p.l2/2} 0 0" mass="{p.m2}" diaginertia="1e-6 {i2} {i2}"/></body></body>'
        for k in range(n)
    )
    motors = "".join(f'<motor joint="a{k}"/><motor joint="b{k}"/>' for k in range(n))
    return (
        f'<mujoco><option timestep="{p.dt/p.sub}" gravity="0 0 -9.81" jacobian="sparse"/>'
        f'<default><joint type="hinge" axis="0 -1 0" armature="{p.ir}" damping="{p.bv}" frictionloss="{p.tc}"/></default>'
        f"<worldbody>{arms}</worldbody><actuator>{motors}</actuator></mujoco>"
    )


class MujocoArm(Arm):
    """Dziedziczy parametry i analityczną grawitację po Arm; dynamikę liczy MuJoCo."""

    def __init__(s, p: ArmParams | None = None, chunk: int = 512):
        super().__init__(p)
        s.chunk, s._models = chunk, {}

    def _model(s, n):
        if n not in s._models:
            s._models[n] = mujoco.MjModel.from_xml_string(_mjcf(s.p, n))
        return s._models[n]

    def rollout(s, ctrl, q0, qt, gen, hist=None, noise=0.0):
        p, n = s.p, q0.shape[0]
        H = hist or p.delay
        L = max(p.delay, H)
        sizes = [min(s.chunk, n - i) for i in range(0, n, s.chunk)]
        models = [s._model(k) for k in sizes]
        datas = [mujoco.MjData(m) for m in models]
        off = np.cumsum([0, *sizes])
        for d, a, b in zip(datas, off[:-1], off[1:]):
            d.qpos[:] = q0[a:b].double().numpy().reshape(-1)
        q, dq, eps, acts = q0.clone(), torch.zeros(n, 2), torch.zeros(n, 2), torch.zeros(n, L * 2)
        err, fin, rec, qprev = torch.zeros(n), torch.zeros(n), [], None
        for t in range(p.T):
            qo = q + p.noise * 0.002 * torch.randn(n, 2, generator=gen)
            dqo = dq + p.noise * 0.02 * torch.randn(n, 2, generator=gen)
            if p.servo:
                qo = torch.round(qo / p.enc) * p.enc
                dqo = (qo - qprev) / p.dt if t else torch.zeros(n, 2)
                qprev = qo
            buf = acts[:, -H * 2 :]
            u = ctrl(qo, dqo, qt, buf)
            if noise:
                eps = 0.9 * eps + noise * torch.randn(n, 2, generator=gen)
                u = u + eps
            u = u.clamp(-p.umax, p.umax)
            rec.append((qo, dqo, buf, u))
            applied = acts[:, (L - p.delay) * 2 : (L - p.delay) * 2 + 2]
            acts = torch.cat([acts[:, 2:], u], 1)
            if p.servo:
                applied = torch.sign(applied) * (applied.abs() - p.db).clamp(min=0)
            tau = applied.double().numpy()
            for m, d, a, b in zip(models, datas, off[:-1], off[1:]):
                d.ctrl[:] = tau[a:b].reshape(-1)
                mujoco.mj_step(m, d, p.sub)
            q = torch.from_numpy(np.concatenate([d.qpos for d in datas]).reshape(n, 2)).float()
            dq = torch.from_numpy(np.concatenate([d.qvel for d in datas]).reshape(n, 2)).float()
            e = (q - qt).abs().mean(1)
            err += e
            if t >= p.T - 50:
                fin += e
        return torch.nan_to_num(err / p.T, nan=1e9, posinf=1e9), torch.nan_to_num(fin / 50, nan=1e9, posinf=1e9), rec
