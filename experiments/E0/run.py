"""E0 runner. python run.py pilot | final
Separate random streams: 1 = training, 2 = held-out test pairs, 3 = policy C0, 4 = shuffling, 5 = placebo values, 9 = validation pairs for learning curves.
'final' refuses to start unless code and config match FROZEN.sha256."""
import csv
import hashlib
import json
import sys
import time

import numpy as np
import torch

import models as M
from env import ACTIONS, CFG, E, HERE, Observation, Slider, correct_action, success

FROZEN = ["config.json", "env.py", "models.py", "run.py", "analyze.py"]
torch.set_num_threads(1)
DAMP = tuple(E["damping_Ns_m"])


def sha():
    return {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in FROZEN}


def collect(S, seed, episodes):
    """Robot's own experience: hidden world by coin flip, obligatory probe, then a uniformly random action. Returns only what the robot could log."""
    out = []
    for k in range(episodes):
        r = np.random.default_rng([seed, 1, k]); b = DAMP[r.integers(2)]; x1, x2 = r.uniform(-1, 1, 2) * E["start_jitter_mm"]; n1, n2 = r.normal(0, CFG["noise_sigma_mm"], 2); i = int(r.integers(len(ACTIONS)))
        p = S.stage(b, E["probe_u"], x1); obs = Observation(E["probe_u"], p["dx_mm"] + n1, float(r.uniform()), E["goal_mm"]); a = S.stage(b, ACTIONS[i], x2); y = a["dx_mm"] + n2
        out.append(dict(obs=obs, u=ACTIONS[i], dx_obs_mm=y, hit=bool(success(y))))
    return out


def make_pairs(S, seed, n, stream=2, sigma=None, damp=DAMP, goal=None):
    """Two physical branches per pair. Everything except the damping is the same: start positions, noise draws, nuisance value, clock, full simulator state after reset."""
    P = []
    for j in range(n):
        r = np.random.default_rng([seed, stream, j]); x1, x2 = r.uniform(-1, 1, 2) * E["start_jitter_mm"]; z, zr = r.normal(0, 1, 2); nu = float(r.uniform()); sg = CFG["noise_sigma_mm"] if sigma is None else sigma; br = []
        for b in damp:
            p = S.stage(b, E["probe_u"], x1); S.reset(x2); st = S.state()
            br.append(dict(seed=seed, pair=j, b=b, x2=x2, probe_true=p["dx_mm"], probe_peak=p["peak_mm"], obs=Observation(E["probe_u"], p["dx_mm"] + sg * z, nu, E["goal_mm"] if goal is None else goal), remeasured=p["dx_mm"] + sg * zr, state=st))
        assert all(np.array_equal(br[0]["state"], q["state"]) for q in br), "branches differ before the decision"
        P.append(br)
    return P


def replace(o, **k):
    return Observation(**{**o.__dict__, **k})


def evaluate(S, seed, pairs, policies):
    """→ decision rows (one per variant and physical branch) and intervention rows (one per policy and branch)."""
    rows, iv = [], []; C = [q for br in pairs for q in br]; perm = np.random.default_rng([seed, 4]).permutation(len(C)); rp = np.random.default_rng([seed, 5])
    nu2 = rp.uniform(size=len(C))

    def act(name, q, i, rec):
        a = S.stage(q["b"], ACTIONS[i], q["x2"])
        rows.append(dict(seed=seed, pair=q["pair"], b=q["b"], variant=name, probe_true_mm=q["probe_true"], record_used_mm=rec, action=ACTIONS[i], dx_mm=a["dx_mm"], success=int(success(a["dx_mm"], q["obs"].goal_mm)), peak_mm=max(a["peak_mm"], q["probe_peak"]), safety_violation=int(max(a["peak_mm"], q["probe_peak"]) > E["safe_mm"] or a["limit_contacts"] > 0)))
    for name, f in policies.items():
        base = [f(q["obs"]) for q in C]
        for k, q in enumerate(C):
            act(name, q, base[k], q["obs"].probe_dx_mm); don = C[k ^ 1]  # the other physical branch of the same pair
            o_cf, o_p, o_r, o_s = replace(q["obs"], probe_dx_mm=don["obs"].probe_dx_mm), replace(q["obs"], nuisance=float(nu2[k])), replace(q["obs"], probe_dx_mm=q["remeasured"]), replace(q["obs"], probe_dx_mm=C[perm[k]]["obs"].probe_dx_mm)
            i_cf, i_p, i_r, i_s = f(o_cf), f(o_p), f(o_r), f(o_s)
            iv.append(dict(seed=seed, pair=q["pair"], b=q["b"], policy=name, action=ACTIONS[base[k]], action_cf=ACTIONS[i_cf], action_placebo=ACTIONS[i_p], action_remeasured=ACTIONS[i_r], cf_changed=int(i_cf != base[k]), cf_correct_change=int(i_cf != base[k] and ACTIONS[i_cf] == correct_action(don["b"], q["obs"].goal_mm)), placebo_changed=int(i_p != base[k]), remeasured_changed=int(i_r != base[k])))
            if name in ("M1", "M1-Q", "C2"):
                act(name + "-S", q, i_s, o_s.probe_dx_mm); act(name + "-CF", q, i_cf, o_cf.probe_dx_mm); act(name + "-P", q, i_p, o_p.probe_dx_mm)
    return rows, iv


def train(seed, data):
    return {"M0": M.Learned(seed, memory=False).fit(data), "M1": M.Learned(seed).fit(data), "M1-Q": M.Learned(seed, kind="reward").fit(data)}


def controls(seed):
    return {"C0": M.c0_random(np.random.default_rng([seed, 3])), "C1": M.c1_constant(), "C2": M.c2_analytic, "C3": M.c3_threshold}


def both(S, seed, f, pairs):
    """Share of pairs with both decisions right (evaluator's key), without extra simulation."""
    return float(np.mean([all(ACTIONS[f(q["obs"])] == correct_action(q["b"]) for q in br) for br in pairs]))


def save(f, rows):
    with open(f, "w", newline="") as h:
        w = csv.DictWriter(h, rows[0]); w.writeheader(); w.writerows(rows)


def main(mode):
    out = HERE / ("pilot" if mode == "pilot" else "raw"); out.mkdir(exist_ok=True); t0, S = time.time(), Slider()
    if mode == "final":
        want = dict(reversed(l.split()) for l in (HERE / "FROZEN.sha256").read_text().splitlines()); assert want == sha(), "code or config differs from the frozen protocol"
        assert not (out / "decisions.csv").exists(), "final test already run; results are not overwritten"
    seeds = CFG["pilot_seeds"] if mode == "pilot" else CFG["eval"]["seeds"]; D, I, K, Ls, Tr = [], [], [], [], []
    for seed in seeds:
        data = collect(S, seed, max(CFG["curve_episodes"])); val = make_pairs(S, seed, 32, stream=9)
        for n in CFG["curve_episodes"]:
            for nm, m in train(seed, data[:n]).items():
                K.append(dict(seed=seed, episodes=n, interactions=2 * n, model=nm, pairs_both_correct=both(S, seed, m, val)))
        for k, q in enumerate(data):
            Tr.append(dict(seed=seed, episode=k, probe_u=q["obs"].probe_u, probe_dx_obs_mm=q["obs"].probe_dx_mm, nuisance=q["obs"].nuisance, action=q["u"], dx_obs_mm=q["dx_obs_mm"], hit=int(q["hit"])))
        if CFG["train"]["episodes"]:
            ms = train(seed, data[: CFG["train"]["episodes"]]); Ls += [dict(seed=seed, model=nm, step=k, mse=v) for nm, m in ms.items() for k, v in m.loss]
            torch.save({k: v.net.state_dict() for k, v in ms.items()}, out / f"weights_s{seed}.pt"); n0 = S.n_stage
            d, i = evaluate(S, seed, make_pairs(S, seed, CFG["eval"]["pairs_per_seed"]), {**controls(seed), **ms}); D += d; I += i; print(f"seed {seed}: {S.n_stage - n0} physical stages, {time.time() - t0:.0f} s", flush=True)
    save(out / "learning_curve.csv", K); save(out / "training_transitions.csv", Tr)
    if D:
        save(out / "decisions.csv", D); save(out / "interventions.csv", I); save(out / "loss.csv", Ls)
    import platform
    import mujoco
    (out / "run_info.json").write_text(json.dumps(dict(mode=mode, seconds=time.time() - t0, physical_stages=S.n_stage, sha=sha(), python=platform.python_version(), machine=platform.platform(), mujoco=mujoco.__version__, torch=torch.__version__, numpy=np.__version__, time=time.strftime("%Y-%m-%d %H:%M:%S")), indent=1))
    for n in CFG["curve_episodes"]:
        print(n, {nm: [q["pairs_both_correct"] for q in K if q["episodes"] == n and q["model"] == nm] for nm in ("M0", "M1", "M1-Q")})


if __name__ == "__main__":
    main(sys.argv[1])
