"""E31: samoocena modelu śledzenia: pokrycie i błąd zależnie od progu własnej pewności; ponowne odnalezienie = punkt zgubiony (> 20 px), a później znów ≤ 10 px."""
import sys
import numpy as np
import ocena as O
for m, d in O.wczytaj(sys.argv[1]).items():
    X = {c: O.cechy(Z) for c, Z in d.items()}; J = lambda k: np.concatenate([x[k] for x in X.values()]); e, w, v = np.linalg.norm(J("p") - J("uv"), axis=1), J("w"), J("vis"); zg = od = 0
    for x in X.values():
        q = np.linalg.norm(x["p"] - x["uv"], axis=1); z = np.flatnonzero(q > 20)
        if len(z) and z[0] + 1 < len(q): zg += 1; od += bool((q[z[0] + 1:] <= 10).any())
    print(f"{m:12s} nagrań {len(X)} | " + " | ".join(f"≥{t}: pokr. {np.mean(w >= t):.2f} med {np.median(e[w >= t]) if (w >= t).any() else np.nan:.1f} p90 {np.percentile(e[w >= t], 90) if (w >= t).any() else np.nan:.0f} >10px {np.mean(e[w >= t] > 10) if (w >= t).any() else np.nan:.2f}" for t in (0, .1, .3, .5, .7, .9)) + f" | zgubione {zg}, odzyskane {od}")
