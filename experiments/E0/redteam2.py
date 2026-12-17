"""Exploratory, written AFTER the final test: is it the amount or the variety of experience that fixes the unseen world b = 2? Same network, 256 episodes, only worlds b = 1 and 4."""
import json

import numpy as np
import torch

import models as M
import run as R
from env import ACTIONS, CFG, E, HERE, Observation, Slider

torch.set_num_threads(1); S, o = Slider(), []
for s in CFG["eval"]["seeds"]:
    m = M.Learned(s).fit(R.collect(S, s, 256)); dx = S.stage(2.0, 0.5, 0.0)["dx_mm"]; r = np.random.default_rng([s, 8, 0]); o.append(float(np.mean([ACTIONS[m(Observation(0.5, dx + r.normal(0, CFG["noise_sigma_mm"]), float(r.uniform()), E["goal_mm"]))] == 0.5 for _ in range(32)])))
(HERE / "raw/redteam2.json").write_text(json.dumps(dict(narrow_256_episodes_world_b2=o))); print(o, np.mean(o))
