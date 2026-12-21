"""Niezależne sprawdzenie liczb W5c (dopisek 5c), tylko odczyt plików: błędy przeliczone z *_przewidywania.npz (nie z JSON), drugi bootstrap
innym kodem (rng 1, 20 000 losowań), oraz opisowe przedziały 95% mediany po robotach dla każdego ucznia i testu (ta sama metoda co analiza_w5c.boot).
  python sprawdzenie_w5c.py → logs/E28/w5c/sprawdzenie.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analiza_w5c import K, R, ROB, boot  # noqa: E402

UCZ, TES = ("W0", "W1", "W1_pomieszane", "W5c", "W5c_pomieszane"), ("T0", "T1", "T2", "T3")


def boot2(d, n=20000):
    r = np.random.default_rng(1); d = np.asarray(d); i = r.integers(0, len(d), (n, len(d))); return np.quantile(np.median(d[i], axis=1), [0.025, 0.975]).tolist()


def sprawdz(N):
    S = [s for s in ROB if (K / f"s{s}_n{N}_przewidywania.npz").exists()]; E, rozn = {}, 0.0
    for s in S:
        z = np.load(K / f"s{s}_n{N}_przewidywania.npz"); j = json.load(open(K / f"s{s}_n{N}.json"))["wyniki"]
        for u in UCZ:
            for t in TES:
                e = float(np.linalg.norm(z[f"{u}_{t}"] - z[f"prawda_{t}"], axis=1).mean()); E[s, u, t] = e; rozn = max(rozn, abs(e - j[u][t]["srednia"]))
    sr = lambda u, t: np.array([E[s, u, t] for s in S])
    d = sr("W5c", "T3") - sr("W1", "T3")
    return dict(N=N, roboty=S, max_roznica_npz_vs_json_px=rozn,
                E1c=dict(roznice=d.round(2).tolist(), mediana=float(np.median(d)), ci95_jak_analiza=boot(d), ci95_inny_kod=boot2(d), W5c_lepszy_u=int((d < 0).sum())),
                E3c=float(np.median(sr("W5c", "T3") / sr("W5c", "T0"))), E8c=float(np.median(sr("W5c", "T0") / sr("W0", "T0"))),
                E9c=float(np.median(sr("W5c_pomieszane", "T0") / sr("W0", "T0"))),
                stosunki_ci95=dict(E3c=boot(sr("W5c", "T3") / sr("W5c", "T0")), E8c=boot(sr("W5c", "T0") / sr("W0", "T0")), E9c=boot(sr("W5c_pomieszane", "T0") / sr("W0", "T0"))),
                mediana_i_ci95={u: {t: dict(mediana=float(np.median(sr(u, t))), ci95=boot(sr(u, t)), min=float(sr(u, t).min()), max=float(sr(u, t).max())) for t in TES} for u in UCZ},
                na_robota={str(s): {u: {t: round(E[s, u, t], 2) for t in TES} for u in UCZ} for s in S})


if __name__ == "__main__":
    w = dict(n1000=sprawdz(1000), n300=sprawdz(300)); (K / "sprawdzenie.json").write_text(json.dumps(w, ensure_ascii=False, indent=1))
    for q in w.values():
        print(q["N"], len(q["roboty"]), "max |npz−json|", q["max_roznica_npz_vs_json_px"], "E1c", q["E1c"]["mediana"], q["E1c"]["ci95_jak_analiza"], q["E1c"]["ci95_inny_kod"],
              "E3c", round(q["E3c"], 3), "E8c", round(q["E8c"], 3), "E9c", round(q["E9c"], 3))
