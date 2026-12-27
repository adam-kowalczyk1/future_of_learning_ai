"""E35, nauczyciel: dwa palce kręcą rysikiem jak na filmie użytkownika (fizyka MuJoCo, ruch okresowy szukany CEM od zera, bez sieci).
Układ dłoni: palce wzdłuż +y, obok siebie w x, rysik w szczelinie; oś stożka = z. Warianty: A – oba palce po 2 stawy, dłoń stoi; B – jeden palec stoi, drugi ma JEDEN staw (jak szczęka SO-101) i dłoń przesuwa się do 10 mm; C – jak B, ale dłoń stoi; D – dzisiejszy chwytak: palec tylko się otwiera i zamyka, dłoń przesuwa się do 10 mm bez obracania.
python palce.py ZIARNO SEKUNDY A|B|C GRAW(y-|y+|z-|z+|x-) [START.npy]"""
import os, sys, time
import mujoco, numpy as np
from mujoco import rollout

DT, T = .002, 2500; HL, PR = .1757 / 2, .00445; R, YS = .007, .070  # promień palca, odległość szczeliny od kostek
OS = {"x": 0, "y": 1, "z": 2}
STAWY = ["bx", "by", "bz", "f1", "s1", "l1", "f2", "s2", "l2"]; NA = len(STAWY); RA = NA  # baza dłoni ×3; każdy palec: zgięcie, rozstaw, wysunięcie
AMP = np.array([.01, .01, .01, .5, .25, .012, .5, .25, .012]); MASKA = {"A": [0, 0, 0] + [1] * 6, "B": [1, 1, 1, 0, 0, 0, 1, 0, 0], "C": [0, 0, 0, 0, 0, 0, 1, 0, 0], "D": [1, 1, 1, 0, 0, 0, 0, 1, 0]}


# tarcie poślizgu i opór skręcania w styku [m]. TWARDE=1: gładkie palce z twardego plastiku; domyślnie: miękka guma/skóra (z rachunku Hertza, zob. E35_PROJEKT.md)
TARCIE = ((.3, .6), (.00002, .0002)) if os.environ.get("TWARDE") == "1" else ((.45, .85), (.0003, .0012))


def model(ziarno, graw="y-", losuj=True, HL=HL):
    r = np.random.default_rng([35, ziarno]); u = (lambda a, b: r.uniform(a, b)) if losuj else (lambda a, b: (a + b) / 2)
    g = np.zeros(3); g[OS[graw[0]]] = 9.81 if graw[1] == "+" else -9.81; g += r.normal(size=3) * .3 * losuj; mu = u(*TARCIE[0])
    pal = "".join(f'''<body name="p{i}" pos="{s * .0125} 0 0"><joint name="f{i}" axis="1 0 0" armature="1e-4" damping=".01" range="-.9 .9"/><joint name="s{i}" axis="0 0 1" armature="1e-4" damping=".01" range="-.6 .6"/><joint name="l{i}" type="slide" axis="0 1 0" armature=".02" damping=".5"/>
      <geom name="g{i}" type="capsule" fromto="0 .005 0 0 .095 0" size="{R}" mass=".02" rgba="{k}"/></body>''' for i, s, k in ((1, -1, ".93 .72 .58 1"), (2, 1, ".93 .72 .58 1")))
    return mujoco.MjModel.from_xml_string(f'''<mujoco><option timestep="{DT}" gravity="{g[0]} {g[1]} {g[2]}" integrator="implicitfast" cone="elliptic" impratio="5"/>
    <default><geom condim="4" friction="{mu} {u(*TARCIE[1])} .0001" solref=".006 1" solimp=".95 .99 .0005"/></default>
    <worldbody><body name="dlon"><joint name="bx" type="slide" axis="1 0 0"/><joint name="by" type="slide" axis="0 1 0"/><joint name="bz" type="slide" axis="0 0 1"/><geom name="dl" type="box" size=".035 .035 .009" pos="0 -.036 0" mass=".3" rgba=".93 .72 .58 1"/>{pal}</body>
    <body name="rysik"><freejoint name="rysik"/><geom name="rys" type="capsule" size="{PR} {HL - PR}" mass="{.0207 * u(.85, 1.2)}" rgba="1 1 1 1"/></body></worldbody>
    <contact><exclude body1="p1" body2="p2"/><exclude body1="dlon" body2="p1"/><exclude body1="dlon" body2="p2"/></contact>
    <actuator>{"".join(f'<position joint="{n}" kp="4000" kv="90"/>' if n[0] in "bl" else f'<position joint="{n}" kp="{u(1.6, 2.4)}" kv=".05" forcerange="-1 1"/>' for n in STAWY)}</actuator></mujoco>''')


# parametry: dla 9 stawów [środek, ampl. 1, faza 1, ampl. 2, faza 2] (amplitudy jako ułamek AMP), potem częstość, kąt stożka na starcie, przesunięcie rysika wzdłuż osi, sprzężenie rozstawu ze zgięciem palca 2
K = 5 * NA; H, PI = .142 / .5, np.pi  # punkt startowy z geometrii: oba palce okrążają rysik (promień R + PR) w przeciwfazie
MU = np.r_[np.zeros(15), 0, -H, 0, 0, 0, -.09, 0, 0, .16, PI / 2, np.zeros(5), 0, H, 0, 0, 0, .09, 0, 0, -.16, PI / 2, np.zeros(5), 2.1, 1.0, -.035, 0]
SD = np.r_[np.tile([0, .3, 2, .1, 2], 3), np.tile([.03, .08, .3, .05, 1, .03, .08, 1, .08, .4, 0, .3, 2, .2, 2], 2), .5, .15, .01, .1]
LOT = True  # start z rysikiem już w ruchu; False = start z bezruchu, napęd narasta


def cele(P, tt, war):
    M = np.array(MASKA[war]) * AMP; w = 2 * PI * np.clip(P[:, K], .5, 6)[:, None]; e = np.ones((1, len(tt))) if LOT else np.clip((tt - .1) / .5, 0, 1)[None]; U = np.zeros((len(P), len(tt), NA))
    for j in range(NA): p = P[:, 5 * j:5 * j + 5, None]; U[:, :, j] = p[:, 0] * (j > 2) + e * M[j] * (np.clip(p[:, 1], -1.2, 1.2) * np.sin(w * tt + p[:, 2]) + np.clip(p[:, 3], -.6, .6) * np.sin(2 * w * tt + p[:, 4]))
    if war in "BC": U[:, :, 7] += P[:, K + 3:K + 4] * (U[:, :, 6] - P[:, 30:31])
    return U


class Proba:
    def __init__(s, fizyki, watki=1): s.m = fizyki; s.d = [mujoco.MjData(fizyki[0]) for _ in range(watki)]; s.ro = rollout.Rollout(nthread=watki)

    def start(s, P, war):
        U0 = cele(P, np.zeros(1), war)[:, 0]; m = s.m[0]; st = np.zeros((len(P), 1 + m.nq + m.nv)); a = np.clip(P[:, K + 1], .4, 1.45); o = np.stack([0 * a, np.sin(a), np.cos(a)], 1); st[:, 1:1 + NA] = U0
        st[:, 1 + RA + 1] = YS; st[:, 1 + RA + 2] = YS * np.sin((U0[:, 3] + U0[:, 6]) / 2); st[:, 1 + RA:1 + RA + 3] += np.clip(P[:, K + 2], -.06, .06)[:, None] * o; st[:, 1 + RA + 3] = np.cos(-a / 2); st[:, 1 + RA + 4] = np.sin(-a / 2)
        if LOT: w = 2 * PI * np.clip(P[:, K], .5, 6); v = 1 + m.nq + NA; c, z = np.cos(a), np.sin(a); st[:, v + 4] = -w * z; st[:, v:v + 3] = 0  # prędkość kątowa w układzie rysika: precesja bez obrotu wokół własnej osi
        return st

    def __call__(s, P, idx, war, TT=T):
        tt = np.arange(TT) * DT; U = cele(P, tt, war); Z, _ = s.ro.rollout([s.m[j] for j in idx], s.d, s.start(P, war), U, nstep=TT, skip_checks=False); return Z, *ocena(Z, TT)


def ocena(Z, TT):
    q = Z[..., 1:1 + NA + 7]; k = q[..., RA + 3:RA + 7]; o = np.stack([2 * (k[..., 1] * k[..., 3] + k[..., 0] * k[..., 2]), 2 * (k[..., 2] * k[..., 3] - k[..., 0] * k[..., 1]), 1 - 2 * (k[..., 1] ** 2 + k[..., 2] ** 2)], -1)
    sz = q[..., :3].copy(); sz[..., 1] += YS; sz[..., 2] += YS * np.sin((q[..., 3] + q[..., 6]) / 2); g = sz - q[..., RA:RA + 3]; odl = np.linalg.norm(g - np.clip((g * o).sum(-1), -HL, HL)[..., None] * o, axis=-1)
    zly = ~(odl < .028); ile = np.where(zly.any(1), zly.argmax(1), TT); kat = np.degrees(np.arccos(np.clip(np.abs(o[..., 2]), 0, 1))); zn = np.sign(o[..., 2]); f = np.unwrap(np.nan_to_num(np.arctan2(o[..., 1], o[..., 0])), axis=1); df = np.diff(f, axis=1)
    df *= ((kat > 20) & (kat < 89))[:, 1:] & (np.arange(1, TT)[None] < ile[:, None]); os_ = (g * o).sum(-1); sr = np.array([np.ptp(p[:max(i, 2)]) for p, i in zip(os_, ile)]); return df.sum(1) / 2 / np.pi, ile * DT, np.nan_to_num(sr, nan=9.), kat, f


if __name__ == "__main__":
    zi, limit, war, graw = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]; r = np.random.default_rng([352, zi]); N = 200; NF = 12; pr = Proba([model(100 * zi + i, graw) for i in range(NF)]); mu, sd = MU.copy(), SD.copy(); t0 = time.time(); g = 0; TT = 500
    if len(sys.argv) > 5: mu = np.load(sys.argv[5]); sd = SD * .25; TT = 1000
    while time.time() - t0 < limit:
        P = mu + sd * r.normal(size=(N, len(mu))) * (3 if g == 0 and len(sys.argv) < 6 else 1); P[0] = mu; Z, ob, cz, sr, kat, _ = pr(P, r.integers(NF, size=N), war, TT); tr = cz >= TT * DT - .01
        w = np.minimum(np.abs(ob), 20) * (.4 + .6 * tr) + .6 * cz / (TT * DT) - 15 * np.minimum(sr, .1); e = np.argsort(-w)[:25]; mu = .2 * mu + .8 * P[e].mean(0); sd = .2 * sd + .8 * P[e].std(0) + .004; g += 1
        if g % 12 == 1: print(f"{war}{graw} pok. {g} {time.time() - t0:.0f}s: najl. {abs(ob[e[0]]):.1f} obr {cz[e[0]]:.1f}s | czołówka {np.abs(ob[e]).mean():.2f} obr, {cz[e].mean():.1f}s, ślizg {sr[e].mean() * 1000:.0f} mm | utrzymane {tr.mean():.2f} | {mu[K]:.2f}/s, próba {TT * DT:.0f} s", flush=True)
        if TT < T and tr[e].mean() > .9 and np.abs(ob[e]).mean() > 1.5 * TT * DT: TT = min(TT + 500, T); sd = np.maximum(sd, SD * .15)
    np.save(f"logs/E35/palce_{war}_{graw}_{zi}.npy", mu); Z, ob, cz, sr, kat, _ = Proba([model(900000 + i, graw) for i in range(24)])(np.repeat(mu[None], 24, 0), np.arange(24), war); print(f"KONIEC {war}{graw}: 24 NOWE fizyki: utrzymane {(cz >= T * DT - .01).sum()}, obroty mediana {np.median(np.abs(ob)):.1f} na 5 s, {np.abs(ob).round(1).tolist()}")
