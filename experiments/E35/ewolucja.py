"""E35: jednowarstwowa sieć (cechy stanu rysika → ruch palców), wagi szukane ewolucją (CEM). Odpowiada na pytanie, czy reagując na rysik da się podtrzymać obrót; najlepsza ma być przykładem dla SAC.
python ewolucja.py ZIARNO MINUTY CHWYT_MM A|C|J [START.npy [dlugie]]  → logs/E35/ewo_WAR_CHWYT_ZIARNO.npy"""
import sys, time
import nauczyciel_palce as N, numpy as np


def cechy(sw):
    q, v, o, do, g, a, odl = sw.czytaj(); si = np.hypot(o[:, 0], o[:, 1]) + 1e-6; k = np.clip(si / .3, 0, 1); c, s = o[:, 0] / si * k, o[:, 1] / si * k; w = np.clip((o[:, 0] * do[:, 1] - o[:, 1] * do[:, 0]) / si ** 2, -25, 25) / 12
    p = (g - a[:, None] * o) * 100; return np.stack([np.ones(sw.n), c, s, c * c - s * s, 2 * c * s, si - .8, (si - .8) * c, (si - .8) * s, (w - 1) * k, (w - 1) * c, (w - 1) * s, p[:, 0], p[:, 1], p[:, 2], (a - N.CEL_A) * 50, (a - N.CEL_A) * 25 * c, (a - N.CEL_A) * 25 * s, q[:, 2] * 50], 1)  # trzy ostatnie: ruch zależny od zsunięcia się rysika i wysokość chwytaka


NF = 18
def ruch(W, f): return np.clip(np.einsum("nij,nj->ni", W, f[:, :W.shape[2]]), -1, 1)  # W [n, stawy, cechy]


def start(war):
    M = np.zeros((4, NF)); M[0, 1], M[2, 1] = .32, -.32; M[1, 0], M[3, 0] = -.12, .12; M[1, 2], M[3, 2] = .25, -.25  # palce okrążają rysik w przeciwfazie (geometria z palce.py)
    D = np.zeros((3, NF)); D[0, 2], D[1, 1] = .4, -.4; return np.vstack([D, M])[[{0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 6: 5, 7: 6}[j] for j in N.STER[war]]]  # dłoń wyprzedza rysik o ćwierć obrotu, jak przy hula-hoop


def przejazd(sw, W, T):
    sw.reset(np.arange(sw.n)); z = np.ones(sw.n, bool); ob, cz, ma, ob2, zs, nz = (np.zeros(sw.n) for _ in range(6))
    for t in range(T): _, up, i = sw.krok(ruch(W, cechy(sw))); z &= ~up; ob += i["obr"] * z; ob2 += i["obr"] * z * (t >= T // 2); ma += np.sin(np.radians(np.minimum(i["nach"], 90))) ** 2 * z; cz += z; zs += i["da"] * z * (t > 50); nz += z * (t > 50)
    sw.zsuw = zs / np.maximum(nz * N.KROK, .2); sw.ok = z & (ob2 >= (T - T // 2) * N.KROK); return ob, cz / T, ma / T  # ok: jak w sprawdzianie, trzyma i ≥1 obr/s w drugiej połowie


def main():
    zi, minuty, ch, war = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; N.CEL_A = ch / 1000; DL = len(sys.argv) > 6; P, K = (150, 3) if DL else (200, 2); sw = N.Swiat(P * K, 40 + zi, war, bank=128, lot=1., watki=1); r = np.random.default_rng(zi)
    mu = np.load(sys.argv[5]) if len(sys.argv) > 5 else start(war); mu = np.pad(mu, ((0, 0), (0, NF - mu.shape[1]))); sd = np.full(mu.shape, .12); sd[:, :3] = .2; sd *= .6 if DL else .3 if len(sys.argv) > 5 else 1; sw.zs = .03 if DL else 0; TM = 500 if len(sys.argv) > 5 else 250; T = 500 if DL else 150 if len(sys.argv) > 5 else 50; t0 = time.time(); g = 0; plik = f"logs/E35/ewo_{war}_{ch:.0f}_{zi}.npy"
    while time.time() - t0 < minuty * 60:
        W = mu + sd * r.normal(size=(P, *mu.shape)); W[0] = mu; ob, cz, ma = (x.reshape(K, P).mean(0) for x in przejazd(sw, np.tile(W, (K, 1, 1)), T)); w = ob + .5 * cz + .5 * ma * cz + (5 * sw.ok.reshape(K, P).mean(0) - np.clip(sw.zsuw, -5, 10).reshape(K, P).mean(0) if DL else 0); e = np.argsort(-w)[:25]; mu = .3 * mu + .7 * W[e].mean(0); sd = .3 * sd + .7 * W[e].std(0) + .006; g += 1
        if g % 10 == 1: print(f"{war}{ch:.0f}/{zi} {(time.time() - t0) / 60:.1f} min pok. {g}, próba {T * N.KROK:.0f} s: czołówka {ob[e].mean():.2f} obr, trzyma {cz[e].mean():.2f} zsuwanie {sw.zsuw.reshape(K, P).mean(0)[e].mean():+.1f} mm/s | wszystkie {ob.mean():.2f} obr, {cz.mean():.2f}", flush=True); np.save(plik, mu)
        if T < TM and cz[e].mean() > .9 and ob[e].mean() > 1.0 * T * N.KROK: T += 50; sd = np.maximum(sd, .03)
        if T >= 150: sw.lot = .7  # później także start z bezruchu
    np.save(plik, mu); n = 128
    for lot in (1., 0.): sw = N.Swiat(n, 900 + zi, war, bank=128, lot=lot, watki=2, baza=5_000_000); ob, cz, _ = przejazd(sw, np.repeat(mu[None], n, 0), TM); print(f"KONIEC {war}{ch:.0f}/{zi}, 128 NOWYCH fizyk, {TM * N.KROK:.0f} s, {'rozpędzony' if lot else 'z bezruchu'}: utrzymane {(cz >= 1).mean():.2f}, obroty mediana {np.median(ob):.2f}, 90% {np.percentile(ob, 90):.2f}, utrzymane i ≥5 obr {((cz >= 1) & (ob >= 5)).mean():.2f}, jak w sprawdzianie {sw.ok.mean():.2f}, zsuwanie {np.median(sw.zsuw):+.1f} mm/s", flush=True)


if __name__ == "__main__": main()
