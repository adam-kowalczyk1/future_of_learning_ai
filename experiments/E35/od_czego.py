"""E35: od czego zależy udane kręcenie. python od_czego.py WAR CHWYT_MM MALA.npy [DUZA.pt]  (ziarna robocze)"""
import sys, numpy as np, torch, nauczyciel_palce as N, ewolucja as E
war, W = sys.argv[1], np.load(sys.argv[3]); N.CEL_A = float(sys.argv[2]) / 1000; duza = len(sys.argv) > 4; n = 256
if duza: p = torch.load(sys.argv[4], map_location="cpu", weights_only=False); ak = N.Aktor(len(N.STER[war])); ak.load_state_dict(p["akt"])
for lot in (1., 0.):
    sw = N.Swiat(n, 960, war, bank=n, lot=lot, watki=2, baza=6_000_000); sw.idx[:] = np.arange(n); sw.W = W; z = np.ones(n, bool); ob = np.zeros(n); pol = np.zeros(n)
    for t in range(250):
        a = np.zeros((n, len(N.STER[war])))
        if duza:
            with torch.no_grad(): a = ak(torch.as_tensor(sw.obs()), False)[0].numpy()
        _, up, i = sw.krok(a); z &= ~up; ob += i["obr"] * z
        if t == 124: pol = ob.copy()
    F = np.array([sw.m[j].geom("rys").friction for j in sw.idx]); k2 = np.array([sw.m[j].actuator_gainprm[6, 0] for j in sw.idx]); m = np.array([sw.m[j].body("rysik").mass[0] for j in sw.idx]); v = (ob - pol) / 2.5
    print(f"{'rozpędzony' if lot else 'z bezruchu'}: trzyma {z.mean():.2f}, obr/s w drugiej połowie mediana {np.median(v):.2f}, ≥1 obr/s {(z & (v >= 1)).mean():.2f}")
    for nz, x in (("tarcie", F[:, 0]), ("opór skręcania mm", F[:, 1] * 1000), ("siła palca", k2), ("masa g", m * 1000)):
        q = np.quantile(x, [0, 1 / 3, 2 / 3, 1]); print(f"   {nz}: " + " | ".join(f"{a:.2f}–{b:.2f}: obr/s {np.mean(v[g]):.2f}, trzyma {z[g].mean():.2f}" for a, b in zip(q, q[1:]) for g in [(x >= a) & (x <= b)]))
