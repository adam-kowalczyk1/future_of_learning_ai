"""E35, sonda (nie nauka i nie rozwiązanie): czy rysik da się w ogóle obracać MIĘDZY szczękami SO-101 samym machaniem ramienia?
Losowe przeszukiwanie (CEM) otwartych ruchów okresowych. Wynik: ile stopni rysik obrócił się względem chwytaka, zanim wypadł.
python czy_mozliwe.py ZIARNO SEKUNDY"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E34"))
import mujoco, numpy as np
from scena import KROK, PODKROKI, model
from swiat import SPEC, Swiat, S

zi, limit = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng([350, zi]); N, T = 128, 800; dt = KROK / PODKROKI; t = np.arange(T) * dt
baza = [model(9000 + 100 * zi + i, d415=True) for i in range(16)]; s = Swiat(N, zi, watki=1, modele=[baza[i % 16] for i in range(N)], bank=60)
# parametry: poza (lift, elbow, flex, roll), amplitudy ×4, fazy ×4, częstość, docisk po poluzowaniu, amplituda docisku, faza docisku, miejsce chwytu
mu = np.r_[-.6, .6, .3, 0, np.zeros(4), np.zeros(4), 1.4, .05, 0, 0, .04]; sd = np.r_[.4, .4, .6, 1.2, .5 * np.ones(4), 1.8 * np.ones(4), .5, .06, .04, 1.8, .03]; naj = (-1, None); hist = []; t0 = time.time()


def proba(P):
    n = len(P); u = np.zeros((n, T, s.m0.nu + 1 + 7)); st = np.zeros_like(s.stan); ok = np.ones(n, bool)
    for i, p in enumerate(P):
        q = np.clip(np.r_[0, p[:4], .25], s.lo + .05, s.hi - .05); a = np.r_[np.clip(p[16], -.075, .075), 1, 0, 0]; c, o, _, _, g = s._uklad(q, .045, a, 0); z = o; x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x) + 1e-9; R = np.stack([x, np.cross(z, x), z], 1); qr = np.zeros(4); mujoco.mju_mat2Quat(qr, R.ravel()); ok[i] = g[2] > .15
        # szczęka: zamykaj w modelu od szerokiego otwarcia aż do styku
        sz = .6
        while sz > -.15 and s._wolne(np.r_[q[:5], sz], c, qr, np.r_[2, 2, 2], np.r_[1, 0, 0, 0]): sz -= .02
        q[5] = sz + .02; f = np.zeros(s.m0.nq + s.m0.nv); f[s.qa] = q; f[s.ra:s.ra + 7] = np.r_[c, qr]; st[i, 1:1 + len(f)] = f
        w = 2 * np.pi * np.clip(p[12], .4, 3); e = np.clip((t - .5) / .5, 0, 1)[:, None]; u[i, :, :5] = q[:5]; u[i, :, 1:5] += e * np.clip(p[4:8], -1.2, 1.2) * np.sin(w * t[:, None] + p[8:12]); u[i, :, 5] = sz - np.where(t < .5, .3, np.clip(p[13] + p[14] * np.sin(w * t + p[15]), 0, .4))
    u[:, :, 7:10] = 2; u[:, :, 10] = 1  # dłoń daleko, nic nie trzyma rysika
    _, X = s.ro.rollout(s.m, s.d, st, u, control_spec=SPEC, nstep=T, skip_checks=False)
    g, R, p, o = X[..., 0:3], np.stack([X[..., 3:6], X[..., 6:9], X[..., 9:12]], -1), X[..., 12:15], X[..., 15:18]; oo = np.einsum("ntij,nti->ntj", R, o); d = g - p; odl = np.linalg.norm(d - np.clip((d * o).sum(-1), -.088, .088)[..., None] * o, axis=-1)
    kat = np.unwrap(np.arctan2(oo[..., 2], oo[..., 1]), axis=1); zly = (odl > .025) | (np.abs(oo[..., 0]) > .8) | ~np.isfinite(kat); ile = np.where(zly.any(1), zly.argmax(1), T); ob = np.array([np.abs(np.nan_to_num(k[100:max(j - 1, 101)]) - np.nan_to_num(k[100])).max() if j > 101 else 0 for k, j in zip(kat, ile)])
    return np.degrees(ob) * ok, ile * dt * ok


while time.time() - t0 < limit:
    P = mu + sd * r.normal(size=(N, len(mu))); ob, cz = proba(P); w = np.minimum(ob, 1440) * (.3 + .7 * (cz >= 3.99)); e = np.argsort(-w)[:16]; mu = .3 * mu + .7 * P[e].mean(0); sd = .3 * sd + .7 * P[e].std(0) + .01
    if w[e[0]] > naj[0]: naj = (w[e[0]], P[e[0]].copy())
    hist.append((round(ob[cz >= 3.99].max(initial=0)), round(ob.max()), round((cz >= 3.99).mean(), 2)))
print("ziarno", zi, "| pokolenia (max obrót utrzymanego do końca °, max obrót dowolnego °, ułamek utrzymanych):", *hist, sep="\n  ")
ob, cz = proba(np.repeat(naj[1][None], N, 0)); print("najlepszy ruch na 16 różnych fizykach: utrzymane", round((cz[:16] >= 3.99).mean(), 2), "obrót mediana", round(np.median(ob[:16])), "max", round(ob[:16].max())); np.save(f"logs/E35/sonda_{zi}.npy", naj[1])
