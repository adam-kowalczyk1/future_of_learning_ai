"""Phase G, exploratory: attempts to break the main result with the frozen weights of the final run. python redteam.py [raw|pilot] -> redteam.json"""
import csv
import json
import sys

import numpy as np
import torch

import models as M
import run as R
from env import ACTIONS, CFG, E, HERE, Observation, Slider, correct_action, success

torch.set_num_threads(1); D = HERE / (sys.argv[1] if len(sys.argv) > 1 else "raw"); seeds = CFG["pilot_seeds"] if D.name == "pilot" else CFG["eval"]["seeds"]; S, o = Slider(), {}; n = CFG["eval"]["pairs_per_seed"]


def load(seed):
    w, r = torch.load(D / f"weights_s{seed}.pt"), {}
    for k, kw in (("M0", dict(memory=False)), ("M1", {}), ("M1-Q", dict(kind="reward"))):
        m = M.Learned(seed, **kw); m.net.load_state_dict(w[k]); r[k] = m
    return r


ms = {s: load(s) for s in seeds}; P = {s: R.make_pairs(S, s, n) for s in seeds}; acc = lambda f, cases, goal=None: float(np.mean([ACTIONS[f(q["obs"])] == correct_action(q["b"], q["obs"].goal_mm) for q in cases])); flat = lambda p: [q for br in p for q in br]
mean = lambda f: [float(np.mean([f(s) for s in seeds])), *[float(x([f(s) for s in seeds])) for x in (np.min, np.max)]]  # mean, worst seed, best seed


def ridge_cv(X, y):
    """Can the damping be decoded linearly? 5-fold accuracy, folds keep pairs together."""
    X = np.column_stack([np.ones(len(X)), (X - X.mean(0)) / (X.std(0) + 1e-12)]); f = np.arange(len(X)) // 2 % 5; h = np.empty(len(X))
    for k in range(5):
        a = f != k; h[~a] = X[~a] @ np.linalg.solve(X[a].T @ X[a] + 1e-2 * np.eye(X.shape[1]), X[a].T @ y[a])
    return float(np.mean((h > 0) == (y > 0)))


C = [q for s in seeds for q in flat(P[s])]; y = np.array([1.0 if q["b"] == 1.0 else -1.0 for q in C]); ids = np.array([[q["seed"], q["pair"], q["x2"], q["obs"].nuisance, q["obs"].goal_mm, q["obs"].probe_u] for q in C]); st = np.array([q["state"] for q in C])
nr = []  # what would leak if the simulator were not reset between probe and decision
for q in C:
    S.stage(q["b"], E["probe_u"], q["x2"]); nr.append([S.d.qpos[0], S.d.qvel[0], S.d.time])
o["decode_damping"] = dict(from_ids_start_nuisance=ridge_cv(ids, y), from_full_state_after_reset=ridge_cv(st, y), state_identical_within_pairs=bool(all(np.array_equal(a["state"], b["state"]) for s in seeds for a, b in P[s])), WITHOUT_RESET_position_velocity_clock=ridge_cv(np.array(nr), y), from_probe_record=ridge_cv(np.array([[q["obs"].probe_dx_mm] for q in C]), y))
o["clock_values_at_decision"] = sorted({float(q["state"][0]) for q in C})
# order of evaluation
r = np.random.default_rng(1)
o["order_changes_decisions"] = int(sum(ms[s]["M1"](q["obs"]) != d for s in seeds for q, d in (lambda c: [(c[i], dict((id(x), ms[s]["M1"](x["obs"])) for x in c)[id(c[i])]) for i in r.permutation(len(c))])(flat(P[s]))))
# other random generators and fresh start positions
def other(gen):
    c = []
    for s in seeds:
        for j in range(n):
            q = np.random.Generator(gen(10_000 + 100 * s + j)); x, z, nu = q.uniform(-5, 5), q.normal(), q.uniform()
            for b in R.DAMP:
                c.append((s, dict(b=b, obs=Observation(E["probe_u"], S.stage(b, E["probe_u"], x)["dx_mm"] + CFG["noise_sigma_mm"] * z, float(nu), E["goal_mm"]))))
    return float(np.mean([ACTIONS[ms[s]["M1"](q["obs"])] == correct_action(q["b"]) for s, q in c]))
o["M1_accuracy_other_generators"] = {g.__name__: other(g) for g in (np.random.Philox, np.random.MT19937)}
# train/test overlap: exact copies and distance to the nearest training record
ex, di = 0, []
for s in seeds:
    tr = np.array([q["obs"].probe_dx_mm for q in R.collect(S, s, CFG["train"]["episodes"])]); te = np.array([q["obs"].probe_dx_mm for q in flat(P[s])]); d = np.abs(te[:, None] - tr).min(1); ex += int((d == 0).sum()); di += d.tolist()
o["train_test"] = dict(exact_copies=ex, median_distance_to_nearest_training_record_mm=float(np.median(di)), max_mm=float(np.max(di)))
# does anything but the record matter? training with records shuffled between episodes; training with flipped reward
def retrain(s, how):
    d = R.collect(S, s, CFG["train"]["episodes"])
    if how == "shuffled":
        p = np.random.default_rng([s, 6]).permutation(len(d)); d = [dict(q, obs=R.replace(q["obs"], probe_dx_mm=d[k]["obs"].probe_dx_mm)) for q, k in zip(d, p)]
    if how == "flipped reward":
        d = [dict(q, hit=not q["hit"]) for q in d]
    return M.Learned(s).fit(d)
o["M1_trained_on_shuffled_memory_pairs"] = mean(lambda s: R.both(S, s, retrain(s, "shuffled"), P[s]))
o["M1_weights_unchanged_when_reward_is_flipped"] = bool(all(torch.equal(a, b) for s in seeds[:2] for a, b in zip(retrain(s, "flipped reward").net.parameters(), ms[s]["M1"].net.parameters())))
o["agreement_with_threshold_rule"] = {k: mean(lambda s: np.mean([ms[s][k](q["obs"]) == M.c3_threshold(q["obs"]) for q in flat(P[s])])) for k in ("M1", "M1-Q")}
# 2000 shufflings instead of one
dec = {s: np.array([[ms[s]["M1"](q["obs"]), ACTIONS.index(correct_action(q["b"]))] for q in flat(P[s])]) for s in seeds}; adv = [np.mean([(dec[s][:, 0] == dec[s][:, 1]).mean() - (dec[s][r.permutation(2 * n), 0] == dec[s][:, 1]).mean() for s in seeds]) for _ in range(2000)]
o["advantage_over_2000_shufflings"] = [float(np.mean(adv)), float(np.min(adv)), float(np.max(adv))]
# law or two memorised cases? worlds, goals and probe commands never met in training
wide = {}
for s in seeds:  # diagnostic learner: same network, more varied own experience (damping log-uniform 1..4, probe any of three commands)
    d = []
    for k in range(256):
        q = np.random.default_rng([s, 7, k]); b = float(np.exp(q.uniform(0, np.log(4)))); u1, u2 = ACTIONS[q.integers(3)], ACTIONS[q.integers(3)]; e1, e2 = q.normal(0, CFG["noise_sigma_mm"], 2); d.append(dict(obs=Observation(u1, S.stage(b, u1, 0.0)["dx_mm"] + e1, float(q.uniform()), E["goal_mm"]), u=u2, dx_obs_mm=S.stage(b, u2, 0.0)["dx_mm"] + e2, hit=False))
    wide[s] = M.Learned(s).fit(d)
pol = {"C2": lambda s: M.c2_analytic, "C3": lambda s: M.c3_threshold, "M1": lambda s: ms[s]["M1"], "M1-Q": lambda s: ms[s]["M1-Q"], "M1 wide experience, 256 episodes": lambda s: wide[s]}
def cases(s, spec, sigma=None, u1=None):
    c = []
    for j in range(n):
        q = np.random.default_rng([s, 8, j]); z, nu = q.normal(), float(q.uniform())
        for b, goal in spec:
            u = u1 or E["probe_u"]; c.append(dict(b=b, obs=Observation(u, S.stage(b, u, 0.0)["dx_mm"] + (CFG["noise_sigma_mm"] if sigma is None else sigma) * z, nu, goal)))
    return c
T = {"new world b=2 (right answer 0.50)": ([(2.0, 40.0)], {}), "new goals: 20 mm in b=4, 80 mm in b=1 (right answer 0.50)": ([(4.0, 20.0), (1.0, 80.0)], {}), "new probe command 0.25": ([(1.0, 40.0), (4.0, 40.0)], dict(u1=0.25)), "new probe command 1.00": ([(1.0, 40.0), (4.0, 40.0)], dict(u1=1.0))}
o["transfer"] = {t: {k: mean(lambda s: acc(f(s), cases(s, a, **kw))) for k, f in pol.items()} for t, (a, kw) in T.items()}
o["noise_sweep_case_accuracy"] = {sg: {k: mean(lambda s: acc(f(s), cases(s, [(1.0, 40.0), (4.0, 40.0)], sigma=sg)))[0] for k, f in pol.items()} for sg in (0, 1, 5, 10, 20, 40)}
# independent recount from the raw file, without numpy and without analyze.py
rows = list(csv.DictReader(open(D / "decisions.csv"))); ok = {}
for q in rows:
    ok.setdefault(q["variant"], {}).setdefault((q["seed"], q["pair"]), []).append(abs(float(q["dx_mm"]) - 40.0) <= 4.0)
o["recount"] = {v: dict(cases=sum(map(sum, p.values())) / sum(map(len, p.values())), pairs=sum(all(x) and len(x) == 2 for x in p.values()) / len(p), n_pairs=len(p)) for v, p in ok.items()}
(D / "redteam.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o, indent=1))
