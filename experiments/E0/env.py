"""E0 sandbox: 1-D slider in MuJoCo. Evaluator side knows the damping; the learner only ever receives an `Observation`."""
import dataclasses
import json
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE / "config.json").read_text())
E = CFG["env"]
ACTIONS = tuple(E["actions"])
XML = f"""<mujoco><option timestep="{E['dt_s']}" gravity="0 0 0" integrator="Euler"/>
<worldbody><body name="cart"><joint name="slide" type="slide" axis="1 0 0" limited="true" range="{-E['joint_limit_mm'] / 1e3} {E['joint_limit_mm'] / 1e3}" damping="1"/>
<geom type="box" size="0.01 0.01 0.01" mass="{E['mass_kg']}"/></body></worldbody><actuator><motor joint="slide" gear="1"/></actuator></mujoco>"""


@dataclasses.dataclass(frozen=True)
class Observation:
    """Everything a policy may see. No damping, mode, pair id, clock, seed or simulator state."""
    probe_u: float
    probe_dx_mm: float  # noisy outcome of the robot's own probe = "memory record"
    nuisance: float  # irrelevant number, independent of everything; needed so that the placebo test can fail
    goal_mm: float


class Slider:
    """Evaluator side. One call of `stage` = one interaction = one force pulse followed by a fixed wait."""

    def __init__(s):
        s.m = mujoco.MjModel.from_xml_string(XML); s.d = mujoco.MjData(s.m); s.n_stage = 0
        s.steps, s.pulse = round(E["stage_s"] / E["dt_s"]), round(E["pulse_s"] / E["dt_s"])

    def reset(s, x0_mm):
        mujoco.mj_resetData(s.m, s.d); s.d.qpos[0] = x0_mm / 1e3; mujoco.mj_forward(s.m, s.d)

    def state(s):
        """Full integration state (time, qpos, qvel, act, warmstart, ctrl, ...), used to prove that both branches restart identically."""
        spec = mujoco.mjtState.mjSTATE_INTEGRATION; v = np.empty(mujoco.mj_stateSize(s.m, spec)); mujoco.mj_getState(s.m, s.d, v, spec); return v

    def stage(s, b, u, x0_mm, trace=None):
        s.m.dof_damping[0] = b; s.reset(x0_mm); peak = abs(x0_mm)
        for i in range(s.steps):
            s.d.ctrl[0] = E["force_per_u_N"] * u if i < s.pulse else 0.0
            mujoco.mj_step(s.m, s.d); peak = max(peak, abs(s.d.qpos[0] * 1e3))
            if trace is not None:
                trace.append((s.d.time, s.d.qpos[0] * 1e3, s.d.qvel[0]))
        s.n_stage += 1
        return dict(dx_mm=float(s.d.qpos[0] * 1e3 - x0_mm), v_end=float(s.d.qvel[0]), peak_mm=float(peak), t_end=float(s.d.time), limit_contacts=int(s.d.nefc))


def success(dx_mm, goal_mm=E["goal_mm"]):
    return abs(dx_mm - goal_mm) <= E["tol_mm"]


def correct_action(b, goal_mm=E["goal_mm"]):
    """EVALUATOR ONLY: the action whose ideal outcome J/b hits the goal, or None."""
    ok = [u for u in ACTIONS if success(1e3 * E["force_per_u_N"] * u * E["pulse_s"] / b, goal_mm)]
    return ok[0] if len(ok) == 1 else None
