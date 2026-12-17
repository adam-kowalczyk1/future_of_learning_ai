"""Independent re-derivation of the ODE pilot (the original E0_pilot_ODE.zip was not available). Closed form of m x'' = F(t) - b x'."""
import numpy as np

from env import ACTIONS, E


def displacement_mm(b, u, t=np.inf):
    m, F, tp = E["mass_kg"], E["force_per_u_N"] * u, E["pulse_s"]; k = b / m
    v = F / b * (1 - np.exp(-k * tp)); x = F / b * (tp - (1 - np.exp(-k * tp)) / k)
    return 1e3 * (x + v / k * (1 - (np.exp(-k * (t - tp)) if np.isfinite(t) else 0.0)))


if __name__ == "__main__":
    for u in ACTIONS:
        print(u, {b: round(float(displacement_mm(b, u)), 6) for b in (4.0, 1.0)}, "J/b:", {b: round(1e3 * E["force_per_u_N"] * u * E["pulse_s"] / b, 6) for b in (4.0, 1.0)})
    # the pilot table, recomputed on the closed form: 256 pairs, 1 mm noise
    r = np.random.default_rng(0); n = 256; z = r.normal(0, 1, n); D_ = np.array([4.0, 1.0]); rec = np.array([displacement_mm(b, 0.5) for b in D_])[None] + z[:, None]; A = np.array(ACTIONS)
    choose = lambda x: A[np.abs(x[..., None] * A / 0.5 - 40).argmin(-1)]; hit = lambda a: np.abs(np.array([[displacement_mm(b, u) for b, u in zip(D_, q)] for q in a]) - 40) <= 4
    a = choose(rec); sh = choose(rec.ravel()[r.permutation(2 * n)].reshape(n, 2)); cf = choose(rec[:, ::-1])
    print("estimator cases/pairs", hit(a).mean(), hit(a).all(1).mean(), "| shuffled cases", hit(sh).mean(), "pairs", hit(sh).all(1).mean(), "| constant cases", hit(np.ones((n, 2))).mean(), "pairs", hit(np.ones((n, 2))).all(1).mean(), "| correct change after swap", (cf == a[:, ::-1]).mean(), "| change after re-measuring", (choose(rec - z[:, None] + r.normal(0, 1, (n, 1))) != a).mean())
