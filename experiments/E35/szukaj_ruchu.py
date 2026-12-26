"""E35: szukanie (CEM) okresowego ruchu ramienia, przy którym końce rysika zataczają kółka, a rysik zostaje w szczękach. Bez sieci; fizyka MuJoCo.
Kąt liczony wokół pionu, tylko gdy odchylenie od pionu wynosi 12–85°. python szukaj_ruchu.py ZIARNO SEKUNDY [PUNKT_STARTOWY.npy]: z punktem startowym dopracowuje na próbach po 10 s (równy stożek, nieruchomy środek, szybciej)"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E34"))
import mujoco, numpy as np
from mujoco import rollout
from scena import DL, KROK, PODKROKI, STAWY, model
from swiat import SPEC, S

dt = KROK / PODKROKI; T = 1000; t = np.arange(T) * dt; NF = 12
Q0 = np.array([.02, -1.16, .63, .53, -1.52])
# parametry: poza ×5, amplitudy 1. harmonicznej ×5, fazy ×5, amplitudy 2. ×5, fazy ×5, częstość, docisk, amplituda docisku, faza
MU = np.r_[Q0, .02, .4, .55, .65, .55, 0, 0, np.pi, 0, np.pi / 2, np.zeros(5), np.zeros(5), 1.0, .4, 0, 0]; SD = np.r_[.1, .25, .25, .25, .1, .15, .2, .3, .3, .25, 1., .8, .8, .8, .8, .08 * np.ones(5), 1.8 * np.ones(5), .35, .2, .08, 1.8]


class Proba:
    def __init__(s, fizyki, watki=1):
        s.m = fizyki; m = s.m0 = fizyki[0]; s.d = [mujoco.MjData(m) for _ in range(watki)]; s.w = mujoco.MjData(m); s.ro = rollout.Rollout(nthread=watki); s.qa = np.array([m.joint(n).qposadr[0] for n in STAWY]); s.ra = m.joint("rysik").qposadr[0]; s.lo, s.hi = m.jnt_range[[m.joint(n).id for n in STAWY]].T; s.rys, s.szcz = m.geom("rysik").id, m.body("moving_jaw_so101_v1").id

    def start(s, q5):
        m, d = s.m0, s.w; q = np.r_[q5, .3]; sz = .3
        while sz > -.15:
            q[5] = sz; d.qpos[s.qa] = q; mujoco.mj_kinematics(m, d); c = d.site("chwyt"); R = c.xmat.reshape(3, 3); M = np.stack([R[:, 0], np.cross(R[:, 1], R[:, 0]), R[:, 1]], 1); u = np.zeros(4); mujoco.mju_mat2Quat(u, M.ravel()); d.qpos[s.ra:s.ra + 7] = np.r_[c.xpos - .010 * R[:, 2] + .003 * R[:, 0], u]; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_collision(m, d)
            if any(s.rys in (k.geom1, k.geom2) and s.szcz in (m.geom_bodyid[k.geom1], m.geom_bodyid[k.geom2]) for k in d.contact[:d.ncon]): break
            sz -= .02
        q[5] = sz + .01; return np.r_[q, d.qpos[s.ra:s.ra + 7]], sz

    def ruch(s, P, tt):
        w = 2 * np.pi * np.clip(P[25], .3, 4); e = np.clip((tt - .4) / 1.0, 0, 1)[:, None]; return P[:5] + e * (P[5:10] * np.sin(w * tt[:, None] + P[10:15]) + P[15:20] * np.sin(2 * w * tt[:, None] + P[20:25]))

    def __call__(s, P, idx, TT=T):
        n = len(P); tt = np.arange(TT) * dt; st = np.zeros((n, mujoco.mj_stateSize(s.m0, S.mjSTATE_FULLPHYSICS))); u = np.zeros((n, TT, s.m0.nu + 8))
        for i, p in enumerate(P): q, sz = s.start(np.clip(p[:5], s.lo[:5], s.hi[:5])); st[i, 1 + s.qa] = q[:6]; st[i, 1 + s.ra:1 + s.ra + 7] = q[6:]; w = 2 * np.pi * np.clip(p[25], .3, 4); u[i, :, :5] = np.clip(s.ruch(p, tt), s.lo[:5], s.hi[:5]); u[i, :, 5] = sz - np.clip(p[26] + p[27] * np.sin(w * tt + p[28]) * (tt > .5), -.35, .8)
        u[:, :, 7:10] = 2; u[:, :, 10] = 1; Z, X = s.ro.rollout([s.m[j] for j in idx], s.d, st, u, control_spec=SPEC, nstep=TT, skip_checks=False)
        g, p, o = X[..., 0:3], X[..., 12:15], X[..., 15:18]; d = g - p; odl = np.linalg.norm(d - np.clip((d * o).sum(-1), -.088, .088)[..., None] * o, axis=-1)
        styk = np.maximum(X[..., 21] > 0, X[..., 25] > 0); k = max(1, int(.25 / dt)); cs = np.cumsum(np.pad(styk, ((0, 0), (k, 0))), 1); luz = (cs[:, k:] - cs[:, :-k]) == 0; luz[:, :k] = False
        zly = (odl > .03) | luz | ~np.isfinite(odl); ile = np.where(zly.any(1), zly.argmax(1), TT); kat = np.degrees(np.arccos(np.clip(np.abs(o[..., 2]), 0, 1))); f = np.unwrap(np.nan_to_num(np.arctan2(o[..., 1], o[..., 0])), axis=1); df = np.diff(f, axis=1); df *= ((kat > 12) & (kat < 85))[:, 1:] & (np.arange(1, TT)[None] < ile[:, None]); srodek = np.nan_to_num(np.std(p, axis=1)).sum(-1)
        s.nier = np.array([np.std(k[300:max(j, 302)]) for k, j in zip(kat, ile)]); s.maxkat = np.array([k[300:max(j, 302)].max() for k, j in zip(kat, ile)]); return df.sum(1) / 2 / np.pi, ile * dt, srodek, Z


if __name__ == "__main__":
    zi, limit = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng([351, zi]); N = 128; pr = Proba([model(9000 + 100 * zi + i, d415=True) for i in range(NF)]); mu, sd = MU.copy(), SD.copy(); t0 = time.time(); g = 0; naj = (-9, None)
    if len(sys.argv) > 3: mu = np.load(sys.argv[3]); sd = SD * .2; N = 80
    while time.time() - t0 < limit:
        P = mu + sd * r.normal(size=(N, len(mu))); P[0] = mu; TT = 2000 if len(sys.argv) > 3 else T; ob, cz, sr, _ = pr(P, r.integers(NF, size=N), TT); trzyma = cz >= TT * dt - .01; w = np.minimum(np.abs(ob), 12) * (.4 + .6 * trzyma) + .3 * cz / 5 if TT == T else np.minimum(np.abs(ob) / 10, 2.5) * (.2 + .8 * trzyma) - .02 * pr.nier - 5 * np.minimum(sr, .2) - .01 * np.maximum(pr.maxkat - 60, 0); e = np.argsort(-w)[:20]; mu = .25 * mu + .75 * P[e].mean(0); sd = .25 * sd + .75 * P[e].std(0) + .005; g += 1
        if g % 4 == 1: print(f"pok. {g}: najlepszy {abs(ob[e[0]]):.2f} obr, {cz[e[0]]:.1f} s | czołówka {np.abs(ob[e]).mean():.2f} obr | utrzymane {trzyma.mean():.2f} | nierówność {pr.nier[e].mean():.0f}°, środek {sr[e].mean() * 1000:.0f} mm", flush=True)
    np.save(f"logs/E35/{'dop' if len(sys.argv) > 3 else 'ruch'}_{zi}.npy", mu); tst = Proba([model(990000 + i, d415=True) for i in range(16)]); ob, cz, sr, _ = tst(np.repeat(mu[None], 16, 0), np.arange(16)); print(f"ziarno {zi}, NOWE fizyki (16): utrzymane {(cz >= T * dt - .01).mean():.2f}, obroty mediana {np.median(np.abs(ob)):.2f}, wszystkie {np.abs(ob).round(1).tolist()}, częstość {mu[25]:.2f}/s, docisk {mu[26]:.2f}")
