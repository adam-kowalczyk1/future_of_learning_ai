"""E35: jak `szukaj_ruchu.py`, ale nadgarstek ma się ruszać jak najmniej, a rysik kręcić sam w szczękach (uwaga użytkownika z 26.12).
Kółka liczone wokół średniego kierunku rysika, tylko przy odchyleniu 20–85°. python szukaj_spokojny.py ZIARNO SEKUNDY START(A|B|C|D)"""
from szukaj_ruchu import *


def miary(pr, Z, cz, TT):
    nq = pr.m0.nq; q = Z[..., 1:1 + nq]; k = q[..., pr.ra + 3:pr.ra + 7]; k = k / (np.linalg.norm(k, axis=-1, keepdims=True) + 1e-9); a, b, c, d = np.moveaxis(k, -1, 0); o = np.stack([2 * (b * d + a * c), 2 * (c * d - a * b), 1 - 2 * (b * b + c * c)], -1)
    od = int(2 / dt); n = len(Z); R = {x: np.zeros(n) for x in ("obr", "kat", "nier", "nadg", "reszta")}
    for i in range(n):
        j = int(cz[i] / dt) - 1
        if j < od + 100 or not np.isfinite(Z[i, :j]).all(): R["nadg"][i] = 90; continue
        x = o[i, od:j:2]; s = x.mean(0); s /= np.linalg.norm(s) + 1e-9; e1 = np.cross(s, [.3, .5, .8]); e1 /= np.linalg.norm(e1); e2 = np.cross(s, e1); kat = np.degrees(np.arccos(np.clip(x @ s, -1, 1))); f = np.unwrap(np.arctan2(x @ e2, x @ e1)); df = np.diff(f) * ((kat > 20) & (kat < 85))[1:]
        R["obr"][i] = abs(df.sum()) / 2 / np.pi / ((TT - od) * dt); R["kat"][i] = np.median(kat); R["nier"][i] = kat.std(); w = np.degrees(np.ptp(q[i, od:j][:, pr.qa], axis=0)); R["nadg"][i] = w[4]; R["reszta"][i] = w[:4].sum()
    return R


def ocena(R, trzyma): return np.minimum(R["obr"], 2.5) * (.2 + .8 * trzyma) - .01 * np.minimum(R["nier"], 40) - .012 * R["nadg"] - .002 * np.minimum(R["reszta"], 300)


if __name__ == "__main__":
    zi, limit, st = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; r = np.random.default_rng([352, zi]); N, TT = 112, 1400; pr = Proba([model(9000 + 100 * zi + i, d415=True) for i in range(NF)]); sd = SD.copy(); mu = np.load("logs/E35/ruch_2.npy") if st == "A" else MU.copy()
    if st == "A": mu[9] *= .3; mu[19] *= .3; sd *= .6
    else: mu[5:10] = [.1, .2, .2, .3, .1]; mu[4] = dict(B=0, C=0, D=-1.52)[st]; mu[3] = dict(B=.5, C=-.7, D=1.5)[st]; mu[25] = 1.8; mu[26] = .05; sd[5:10] = .2; sd[25] = .8
    t0 = time.time(); g = 0
    while time.time() - t0 < limit:
        P = mu + sd * r.normal(size=(N, len(mu))); P[0] = mu; _, cz, _, Z = pr(P, r.integers(NF, size=N), TT); tr = cz >= TT * dt - .01; R = miary(pr, Z, cz, TT); w = ocena(R, tr); e = np.argsort(-w)[:16]; mu = .25 * mu + .75 * P[e].mean(0); sd = .25 * sd + .75 * P[e].std(0) + .006; g += 1
        if g % 4 == 1: print(f"{st} pok. {g}: ocena {w[e].mean():.2f} | obr/s {R['obr'][e].mean():.2f}, stożek {R['kat'][e].mean():.0f}°, nadgarstek {R['nadg'][e].mean():.0f}°, reszta {R['reszta'][e].mean():.0f}°, trzyma {tr.mean():.2f}", flush=True)
    np.save(f"logs/E35/spok_{st}_{zi}.npy", mu); tst = Proba([model(990000 + i, d415=True) for i in range(12)]); _, cz, _, Z = tst(np.repeat(mu[None], 12, 0), np.arange(12), 2000); R = miary(tst, Z, cz, 2000); print(f"{st} NOWE (12, 10 s): trzyma {(cz >= 9.98).mean():.2f}, obr/s {np.median(R['obr']):.2f}, stożek {np.median(R['kat']):.0f}°, zakres nadgarstka {np.median(R['nadg']):.0f}°, reszta {np.median(R['reszta']):.0f}°, częstość {mu[25]:.2f}, docisk {mu[26]:.2f}±{abs(mu[27]):.2f}")
