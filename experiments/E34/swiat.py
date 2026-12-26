"""E34: wiele światów naraz (mujoco.rollout, 5 wątków). Człowiek trzyma rysik i puszcza go, gdy poczuje pewny chwyt.

Sytuacje bierzemy od końca: losowa osiągalna poza chwytu wyznacza, gdzie jest rysik, więc każde zadanie da się wykonać.
`poziom` 0..1 mówi, jak daleko od tej pozy zaczyna ramię; `ruch` to najwyższa prędkość dłoni w m/s."""
import mujoco
import numpy as np
from mujoco import rollout

from scena import DL, KROK, PODKROKI, STAWY, model

S = mujoco.mjtState
SPEC = S.mjSTATE_CTRL | S.mjSTATE_EQ_ACTIVE | S.mjSTATE_MOCAP_POS | S.mjSTATE_MOCAP_QUAT
N_OBS, N_AKC, LIMIT = 39, 6, 120
GOTOWY = np.array([0.0, -0.9, 0.9, 0.5, 0.0, 0.9])


def _quat(R):
    q = np.zeros(4); mujoco.mju_mat2Quat(q, R.ravel()); return q


class Swiat:
    def __init__(s, n, ziarno=0, watki=5, modele=None, poziom=0.0, ruch=0.0, bank=4000):
        s.n, s.r = n, np.random.default_rng(ziarno); s.poziom, s.ruch, s.lmin = poziom, ruch, .5  # lmin = 1 w egzaminie: zawsze start z pozy gotowości
        s.m = modele or [model(1000 * ziarno + i) for i in range(n)]
        m = s.m0 = s.m[0]; s.d = [mujoco.MjData(m) for _ in range(watki)]; s.w = mujoco.MjData(m); s.ro = rollout.Rollout(nthread=watki)
        s.qa = np.array([m.joint(k).qposadr[0] for k in STAWY]); s.va = np.array([m.joint(k).dofadr[0] for k in STAWY]); s.ra = m.joint("rysik").qposadr[0]
        s.lo, s.hi = m.jnt_range[[m.joint(k).id for k in STAWY]].T; s.g_rys = m.geom("rysik").id
        s.tz = np.array([k.eq_data[0, 5] for k in s.m])  # o ile środek rysika jest dalej niż palce
        s.stan = np.zeros((n, mujoco.mj_stateSize(m, S.mjSTATE_FULLPHYSICS))); s.x = np.zeros((n, m.nsensordata))
        for a, k in dict(cel=6, dp=3, dq=4, vd=3, v0=3, akc=6, q=6, pp=3).items(): setattr(s, a, np.zeros((n, k)))
        for a in ("eq", "t", "chw", "trz", "udane", "vmax", "cierp", "nr"): setattr(s, a, np.zeros(n))
        s.cele = s._bank(bank); s.poz = np.zeros(n, int); s.reset(np.arange(n))

    # --- sytuacje
    def _uklad(s, q, eq_z, a, kat):
        """Rysik w chwycie pozy q (a: przesunięcie chwytu wzdłuż rysika i pochylenia), dłoń po zewnętrznej stronie."""
        w = s.w; w.qpos[s.qa] = q; mujoco.mj_kinematics(s.m0, w); g = w.site("chwyt").xpos.copy(); R = w.site("chwyt").xmat.reshape(3, 3).copy()
        o = a[1] * R[:, 1] + a[2] * R[:, 2] + a[3] * R[:, 0]; o /= np.linalg.norm(o); p = g - a[0] * o
        y = np.r_[g[:2], 0]; y = y - y @ o * o; y /= np.linalg.norm(y) + 1e-9; x = np.cross(y, o); y = np.cos(kat) * y + np.sin(kat) * x  # przedramię od robota na zewnątrz
        Rd = np.stack([np.cross(y, o), y, o], 1); return p, o, p - eq_z * o, _quat(Rd), g

    def _wolne(s, q, p, qr, dp, dq):
        w = s.w; w.qpos[s.qa] = q; w.qpos[s.ra:s.ra + 7] = np.r_[p, qr]; w.mocap_pos[0], w.mocap_quat[0] = dp, dq; mujoco.mj_kinematics(s.m0, w); mujoco.mj_comPos(s.m0, w); mujoco.mj_collision(s.m0, w); return w.ncon == 0

    def _bank(s, ile):
        out = []; r = s.r
        while len(out) < ile:
            q = r.uniform(s.lo, s.hi); q[0] = r.uniform(-1.2, 1.2); q[5] = r.uniform(.6, 1.1)
            a = [r.uniform(.01, .06), r.choice([-1, 1]), r.normal(0, .25), r.normal(0, .15)]; kat = r.uniform(-1.3, 1.3); z = r.uniform(.035, .055)
            p, o, dp, dq, g = s._uklad(q, z, a, kat); R = np.hypot(*g[:2])
            if not (.14 < R < .38 and .05 < g[2] < .36 and g[0] > .05 and dp[2] > .05 and min(p[2] - abs(o[2]) * DL / 2, 9) > .015 and np.hypot(*dp[:2]) > R - .03): continue
            if s._wolne(q, p, dq, dp, dq): out.append(np.r_[q, z, a, kat])
        return np.array(out)

    def reset(s, idx):
        r = s.r
        for i in idx:
            while True:
                c = s.cele[r.integers(len(s.cele))]; q1, z, a, kat = c[:6], c[6], c[7:11], c[11]
                p, o, dp, dq, _ = s._uklad(q1, z, a, kat); l = r.uniform(s.lmin * s.poziom, s.poziom); dom = GOTOWY + r.normal(0, .25, 6); dom[0] = r.uniform(-1, 1)
                ok = False
                for _ in range(8):
                    q0 = (1 - l) * q1 + l * dom + r.normal(0, .1 + .1 * l, 6); q0[5] = r.uniform(.6, 1.2); q0 = np.clip(q0, s.lo + .02, s.hi - .02)
                    if s._wolne(q0, p, dq, dp, dq): ok = True; break
                if ok: break
            m = s.m[i]; m.eq_data[0, 3:6] = [0, 0, z]; s.tz[i] = z
            f = np.zeros(m.nq + m.nv); f[s.qa] = q0; f[s.ra:s.ra + 7] = np.r_[p, dq]; s.stan[i] = 0; s.stan[i, 1:1 + len(f)] = f
            s.cel[i], s.dp[i], s.dq[i], s.q[i], s.pp[i] = q0, dp, dq, q0, p; s.eq[i] = 1; s.akc[i] = 0; s.t[i] = s.chw[i] = s.trz[i] = s.udane[i] = 0
            s.vmax[i] = r.uniform(.35, 1.05); s.cierp[i] = r.integers(2, 6); s.v0[i] = 0; s.vd[i] = 0
            mujoco.mj_setState(m, s.w, s.stan[i], S.mjSTATE_FULLPHYSICS); s.w.mocap_pos[0], s.w.mocap_quat[0] = dp, dq; mujoco.mj_forward(m, s.w); s.x[i] = s.w.sensordata
        s._cechy()

    # --- odczyty
    def _cechy(s):
        x = s.x; s.g = x[:, 0:3]; s.R = np.stack([x[:, 3:6], x[:, 6:9], x[:, 9:12]], 2); s.p, s.o = x[:, 12:15], x[:, 15:18]
        a, b = -s.tz + .045, np.full(s.n, DL / 2 - .016); w = np.clip(((s.g - s.p) * s.o).sum(1), a, b); w = np.where(s.eq > 0, w, np.clip(((s.g - s.p) * s.o).sum(1), -b, b))
        s.wek = np.einsum("nij,ni->nj", s.R, s.p + w[:, None] * s.o - s.g); s.osg = np.einsum("nij,ni->nj", s.R, s.o); s.odl = np.linalg.norm(s.wek, axis=1)
        s.k1, s.k2 = x[:, 21] > 0, x[:, 25] > 0; s.oba = s.k1 & s.k2 & (s.odl < .05)

    def obs(s):
        dl = np.einsum("nij,ni->nj", s.R, s.dp - s.g); vr = np.einsum("nij,ni->nj", s.R, s.p - s.pp) / KROK
        return np.concatenate([s.q, (s.cel - s.q) * 4, s.wek * 10, np.clip(s.wek * 50, -2, 2), s.osg, dl * 5, vr * 5, s.g * 4, s.R[:, :, 2], s.R[:, 2, :1], np.stack([s.k1, s.k2, 1 - s.eq, s.trz / 10, s.vmax], 1)], 1).astype(np.float32)

    # --- krok
    def krok(s, akc):
        n = s.n; akc = np.clip(akc, -1, 1); v = np.repeat(s.vmax[:, None], 6, 1) * KROK; v[:, 5] *= 1.5
        luz = np.array([.3, .3, .3, .3, .3, .5]); s.cel = np.clip(np.clip(s.cel + akc * v, s.q - luz, s.q + luz), s.lo, s.hi)
        # dłoń: spokojny ruch w stronę losowo zmienianej prędkości i lekkie drżenie; po puszczeniu odsuwa się wzdłuż przedramienia
        zm = s.r.random(n) < .1; kier = s.r.normal(size=(n, 3)); kier /= np.linalg.norm(kier, axis=1, keepdims=True); s.v0[zm] = (kier * s.r.uniform(0, 1, (n, 1)) * s.ruch)[zm]
        s.vd += .3 * (s.v0 - s.vd); yd = np.stack([2 * (s.dq[:, 1] * s.dq[:, 2] - s.dq[:, 0] * s.dq[:, 3]), 1 - 2 * (s.dq[:, 1] ** 2 + s.dq[:, 3] ** 2), 2 * (s.dq[:, 2] * s.dq[:, 3] + s.dq[:, 0] * s.dq[:, 1])], 1)
        dp0 = s.dp.copy(); ruch = np.where(s.eq[:, None] > 0, s.vd * KROK + s.r.normal(0, .0004, (n, 3)), yd * .015 * (s.trz[:, None] < 15)); nowe = s.dp + ruch
        rr = np.hypot(nowe[:, 0], nowe[:, 1]); zle = (s.eq > 0) & ((rr < .13) | (rr > .42) | (nowe[:, 2] < .05) | (nowe[:, 2] > .40)); s.v0[zle] *= -1; s.vd[zle] = 0; s.dp = np.where(zle[:, None], s.dp, nowe)
        a = np.linspace(1 / PODKROKI, 1, PODKROKI)[None, :, None]
        u = np.concatenate([np.repeat(s.cel[:, None], PODKROKI, 1), np.repeat(s.eq[:, None, None], PODKROKI, 1), dp0[:, None] * (1 - a) + s.dp[:, None] * a, np.repeat(s.dq[:, None], PODKROKI, 1)], 2)
        st, x = s.ro.rollout(s.m, s.d, s.stan, u, control_spec=SPEC, nstep=PODKROKI, skip_checks=False)
        s.stan = st[:, -1].copy(); s.pp = s.p.copy(); s.x = x[:, -1].copy(); s.q = s.stan[:, 1 + s.qa]; s.t += 1; pop = s.odl; s._cechy()
        sila = np.minimum(np.linalg.norm(s.x[:, 22:25], axis=1), np.linalg.norm(s.x[:, 26:29], axis=1)); pewny = s.oba & (sila > .4)
        s.chw = np.where(pewny, s.chw + 1, 0); pusc = (s.eq > 0) & (s.chw >= s.cierp); s.eq[pusc] = 0
        s.trz = np.where((s.eq == 0) & s.oba & ~pusc, s.trz + 1, 0); nowy = (s.trz >= 10) & (s.udane == 0); s.udane[nowy] = 1
        dlon = np.linalg.norm(s.x[:, 30:33], axis=1) * (s.x[:, 29] > 0); stol = s.x[:, 33] > 0
        upadl = (s.eq == 0) & ~s.oba & ((s.p[:, 2] < .04) | (s.odl > .08)); zly = ~np.isfinite(s.stan).all(1) | (np.abs(s.stan) > 1e3).any(1) | (np.abs(s.stan[:, 0] - s.t * KROK) > .01)  # po wybuchu MuJoCo po cichu zeruje świat i zegar
        uderz = dlon > 2  # człowiek cofa rękę: próba skończona
        ust = 1 - np.abs(s.osg[:, 1]); blisko = np.exp(-s.odl / .03)
        rew = .3 * np.exp(-s.odl / .08) + .3 * blisko * (1 - ust) + .3 * s.oba + 1.2 * (s.trz > 0) - 1.5 * np.clip(dlon, 0, 1) - .1 * stol - .02 * (akc ** 2).sum(1) - .06 * ((akc - s.akc) ** 2).sum(1) - 5 * upadl - 5 * uderz
        s.zle = getattr(s, 'zle', 0) + int(zly.sum()); s.akc = akc; kon = upadl | zly | uderz; uc = (s.t >= LIMIT) | (s.trz >= 25)
        info = dict(udane=s.udane.copy(), koniec=kon | uc, upadl=upadl, dlon=uderz)
        o2 = np.nan_to_num(s.obs(), nan=0, posinf=0, neginf=0); f = np.flatnonzero(kon | uc)
        if len(f): s.reset(f)
        return np.nan_to_num(rew).astype(np.float32), kon.astype(np.float32), o2, info


if __name__ == "__main__":
    import time
    t = time.time(); s = Swiat(64, 0, poziom=0.0); print("budowa", round(time.time() - t, 1), "s, obs", s.obs().shape); assert s.obs().shape[1] == N_OBS
    # próba prawdy: gdy ramię już stoi w pozie chwytu, zwykłe zaciśnięcie ma utrzymać rysik po puszczeniu
    s.reset(np.arange(64))
    for i in range(64):
        c = s.cele[i]; p, o, dp, dq, _ = s._uklad(c[:6], c[6], c[7:11], c[11]); m = s.m[i]; m.eq_data[0, 5] = c[6]; s.tz[i] = c[6]; f = np.zeros(m.nq + m.nv); f[s.qa] = c[:6]; f[s.ra:s.ra + 7] = np.r_[p, dq]; s.stan[i] = 0; s.stan[i, 1:1 + len(f)] = f; s.cel[i], s.q[i], s.dp[i], s.dq[i] = c[:6], c[:6], dp, dq; s.t[i] = 0
    ud, pu = np.zeros(64), np.zeros(64); a = np.zeros((64, 6)); a[:, 5] = -1
    for k in range(40):
        rew, kon, o2, inf = s.krok(a); ud = np.maximum(ud, inf["udane"]); pu = np.maximum(pu, s.eq == 0)
    print("zaciśnięcie w gotowej pozie: puszczone", pu.mean(), "utrzymane 1 s", ud.mean())
    s = Swiat(512, 1, bank=1000); t = time.time()
    for k in range(40): s.krok(s.r.uniform(-1, 1, (512, 6)))
    print("decyzji/s", round(512 * 40 / (time.time() - t)))
