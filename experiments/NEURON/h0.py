"""H0: niezależne sprawdzenie matematyki z research_notes/neuron/ITERACJA_01.md (3.1–3.5) i tanie próby protokołów H1–H3.
Ciała: SO-ARM100 z experiments/E27/cialo.py (tylko import, nic nie zmieniamy) i SO-101 z data/so101_tabletop.
Ziarna robotów 900–911: celowo NIE 0–11 z E27, żeby nie podglądać danych, na których zespół ma liczyć H1/H2.
  OMP_NUM_THREADS=1 python experiments/NEURON/h0.py A   # kinematyka, reguła 3.3, uwarunkowanie, lock-in, statystyka
  OMP_NUM_THREADS=1 python experiments/NEURON/h0.py B   # tanie próby H1 i H2 (dane jak dzieciństwo E27.1, bez dynamiki)
  python experiments/NEURON/h0.py scal                  # → logs/NEURON/h0/wynik.json"""
import itertools
import json
import sys
from pathlib import Path

import mujoco
import numpy as np

KORZEN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KORZEN / "experiments/E27"))
from cialo import Cialo  # noqa: E402
from egzamin import PUD, dziura, klucz, ruch  # noqa: E402

OUT = KORZEN / "logs/NEURON/h0"
ZIARNA = range(900, 912)
SO101 = KORZEN / "data/so101_tabletop/robotstudio_so101/so101.xml"


class Rob:
    """Czubek jako funkcja prawdziwych kątów stawów (kolejność stawów = kolejność łańcucha) + mapowanie kanałów u_i = znak_i·q[perm_i] + off_i."""

    def __init__(s, seed=None, so101=False):
        if so101:
            s.m = mujoco.MjModel.from_xml_path(str(SO101)); s.d = mujoco.MjData(s.m); sid = mujoco.mj_name2id(s.m, mujoco.mjtObj.mjOBJ_SITE, "gripperframe")
            s._tip = lambda: s.d.site_xpos[sid].copy(); r = np.random.default_rng(7)
            s.perm, s.znak, s.off = r.permutation(6), r.choice([-1.0, 1.0], 6), r.uniform(-0.2, 0.2, 6)
            s.mid, s.half = s.m.jnt_range[:6].mean(1), 0.95 * np.diff(s.m.jnt_range[:6], axis=1)[:, 0] / 2
        else:
            c = s.c = Cialo(seed); s.m, s.d = c.m, mujoco.MjData(c.m); s._tip = lambda: c._znaczniki(s.d)[3]
            s.perm, s.znak, s.off, s.mid, s.half = c.perm, c.znak, c.off, c.mid, c.half
        s.lo, s.hi = s.m.jnt_range[:6, 0], s.m.jnt_range[:6, 1]

    def tip(s, q):
        s.d.qpos[:6] = q; mujoco.mj_kinematics(s.m, s.d); return s._tip()

    def osie(s, q):
        s.d.qpos[:6] = q; mujoco.mj_kinematics(s.m, s.d); return s.d.xaxis[:6].copy()

    def q_z_u(s, u):
        q = np.zeros(6); q[s.perm] = s.znak * (u - s.off); return q

    def u_z_q(s, q):
        return s.znak * q[s.perm] + s.off

    def q_z_c(s, c):  # polecenie [-1,1] → kąty (jak Cialo.cel, bez zmian ciała)
        q = np.zeros(6); q[s.perm] = s.mid[s.perm] + s.znak * s.half[s.perm] * c; return q

    def kolejnosc(s):  # kanały od podstawy
        return list(np.argsort(s.perm))


def phi(U):
    return np.stack([np.ones_like(U), np.cos(U), np.sin(U)], -1)


def cechy(U):
    """⊗_j φ(u_j): [N, 3^n], pierwszy kanał najwolniejszy."""
    P = phi(U); F = np.ones((len(U), 1))
    for j in range(U.shape[1]):
        F = (F[:, :, None] * P[:, j, None, :]).reshape(len(U), -1)
    return F


def rzad(M, tol=1e-9):
    s = np.linalg.svd(M, compute_uv=False); return int((s > tol * s[0]).sum())


# ---------- 3.3: pochodne i reguła ----------
def pochodne(R, u, h1=1e-5, h2=1e-3):
    f = lambda v: R.tip(R.q_z_u(v)); n = len(u); I = np.eye(n); J = np.zeros((n, 3)); H = np.zeros((n, n, 3)); f0 = f(u)
    for i in range(n):
        J[i] = (f(u + h1 * I[i]) - f(u - h1 * I[i])) / (2 * h1); H[i, i] = (f(u + h2 * I[i]) - 2 * f0 + f(u - h2 * I[i])) / h2**2
        for j in range(i + 1, n):
            H[i, j] = H[j, i] = (f(u + h2 * (I[i] + I[j])) - f(u + h2 * (I[i] - I[j])) - f(u - h2 * (I[i] - I[j])) + f(u - h2 * (I[i] + I[j]))) / (4 * h2**2)
    return J, H


def regula(J, H, prog=0.01, wariant="os"):
    """Reguła z 3.3. → aktywne kanały, kolejność (od podstawy), decyzje par {(i,j): i przed j}, marginesy względne.
    wariant="norma" (propozycja recenzenta): wcześniejszy przegub tylko obraca J_j, więc d|J_j|/dq_i = J_j·H_ij/|J_j| = 0; bez osi i bez dzielenia przez |J_i|²."""
    nJ = np.linalg.norm(J, axis=1); akt = [i for i in range(len(J)) if nJ[i] >= prog * nJ.mean()]
    w = {i: np.cross(J[i], H[i, i]) / nJ[i] ** 2 for i in akt}; przed, marg = {}, {}
    for i, j in itertools.combinations(akt, 2):
        if wariant == "norma":
            d1, d2 = abs(J[j] @ H[i, j]) / nJ[j], abs(J[i] @ H[i, j]) / nJ[i]; przed[(i, j)] = d1 < d2; marg[(i, j)] = float(abs(d1 - d2) / (np.linalg.norm(H[i, j]) + 1e-12)); continue
        a, b = np.cross(w[i], J[j]), np.cross(w[j], J[i]); d1, d2 = np.linalg.norm(H[i, j] - a), np.linalg.norm(H[i, j] - b)
        przed[(i, j)] = d1 < d2; marg[(i, j)] = float(np.linalg.norm(a - b) / (np.linalg.norm(H[i, j]) + 1e-12))
    wyg = {i: sum((przed[(min(i, j), max(i, j))] == (i < j)) for j in akt if j != i) for i in akt}
    return akt, sorted(akt, key=lambda i: -wyg[i]), przed, marg


def ocen_regule(R, akt, kol, przed):
    prawda = [i for i in R.kolejnosc() if i in akt]; poz = {ch: k for k, ch in enumerate(R.kolejnosc())}
    dobre = sum(przed[p] == (poz[p[0]] < poz[p[1]]) for p in przed)
    sz = int(np.flatnonzero(R.perm == 5)[0]); ramie = [i for i in R.kolejnosc() if i != sz]  # H2 ocenia kolejność 5 przegubów ramienia
    zle_r = sum(przed[p] != (poz[p[0]] < poz[p[1]]) for p in przed if sz not in p)
    zle_stawy = sorted({tuple(sorted((int(R.perm[p[0]]), int(R.perm[p[1]])))) for p in przed if sz not in p and przed[p] != (poz[p[0]] < poz[p[1]])})
    return dict(zle_pary_stawy=zle_stawy, dokladna=kol == prawda, dokladna_ramie=[i for i in kol if i != sz] == ramie, pary_zle_ramie=int(zle_r), pary_dobre=int(dobre), pary=len(przed), aktywne=[int(a) for a in akt], szczeka_odrzucona=bool(sz not in akt))


# ---------- część A ----------
def k31(R, n=3000, seed=0):
    r = np.random.default_rng(seed); Q = r.uniform(R.lo, R.hi, (n, 6)); Y = np.array([R.tip(q) for q in Q]); out = {}
    U = R.znak * Q[:, R.perm] + R.off; F = cechy(U); W = np.linalg.lstsq(F, Y, rcond=None)[0]; out["reszta_max_mm"] = float(1e3 * np.abs(F @ W - Y).max())
    sz = int(np.flatnonzero(R.perm == 5)[0]); Wt = W.T.reshape([3] + [3] * 6); idx = [slice(None)] * 7; idx[1 + sz] = slice(1, 3)
    out["wagi_szczeki_max"] = float(np.abs(Wt[tuple(idx)]).max()); out["wagi_max"] = float(np.abs(W).max())
    for nazwa, k in (("skala_1.1", 1.1), ("stopnie", 180 / np.pi), ("tiki_4096", 4096 / (2 * np.pi))):  # kontrprzykład: nieznana skala odczytu
        Fk = cechy(k * U); out[f"reszta_max_mm_{nazwa}"] = float(1e3 * np.abs(Fk @ np.linalg.lstsq(Fk, Y, rcond=None)[0] - Y).max())
    C = r.uniform(-1, 1, (n, 6)); Qc = np.array([np.clip(R.q_z_c(c), R.lo, R.hi) for c in C]); Yc = np.array([R.tip(q) for q in Qc]); Fc = cechy(C)
    out["reszta_max_mm_polecenia_c"] = float(1e3 * np.abs(Fc @ np.linalg.lstsq(Fc, Yc, rcond=None)[0] - Yc).max())
    return out


def rzedy_tt(R, n=2000, seed=1):
    """W w kolejności łańcucha (staw 0..4, szczęka stała). Rzędy rozwinięć dla wszystkich podziałów."""
    r = np.random.default_rng(seed); Q = r.uniform(R.lo, R.hi, (n, 6)); Q[:, 5] = 0; Y = np.array([R.tip(q) for q in Q]); F = cechy(Q[:, :5])
    W = np.linalg.lstsq(F, Y, rcond=None)[0].T.reshape([3] + [3] * 5); wyn = {}
    for k in range(1, 5):
        for S in itertools.combinations(range(5), k):
            reszta = [j for j in range(5) if j not in S]
            A = np.transpose(W, [0] + [1 + j for j in S] + [1 + j for j in reszta]).reshape(3 * 3**k, -1)  # {wyjście, S} | reszta
            B = np.transpose(W, [1 + j for j in S] + [0] + [1 + j for j in reszta]).reshape(3**k, -1)  # S | {wyjście, reszta}
            wyn["".join(map(str, S))] = dict(wyjscie_z_S=rzad(A), wyjscie_z_reszta=rzad(B), ciagly_od_podstawy=S == tuple(range(k)))
    zle_niskie = sorted(S for S, v in wyn.items() if v["wyjscie_z_S"] <= 4 and not v["ciagly_od_podstawy"])
    return dict(rzedy=wyn, niezgodne_z_lancuchem_a_rzad_le_4=zle_niskie)


def uwarunkowanie(R, seed=2, N=1000):
    out = {}
    def krzyw(a):
        v = np.random.default_rng(0).uniform(-a, a, 200000); X = np.c_[np.ones_like(v), np.sin(v)]; c = np.cos(v); return float(np.std(c - X @ np.linalg.lstsq(X, c, rcond=None)[0]))
    out["std_krzywizny_pudlo_0.5rad"] = krzyw(0.5); out["std_u2_pudlo_0.5rad"] = float(np.std(np.random.default_rng(0).uniform(-0.5, 0.5, 200000) ** 2))
    pol = 0.5 * R.half[:5]; out["polszerokosc_pudla_rad_staw"] = pol.tolist(); s = [krzyw(a) for a in pol]; out["std_krzywizny_staw"] = s
    out["iloczyn_5_dokument"] = out["std_krzywizny_pudlo_0.5rad"] ** 5; out["iloczyn_5_prawdziwe_pudlo"] = float(np.prod(s))
    r = np.random.default_rng(seed); C = r.uniform(-PUD, PUD, (N, 6)); U = np.array([R.u_z_q(R.q_z_c(c)) for c in C])
    def T3():
        x = r.uniform(-0.95, 0.95, 6)
        while np.abs(x).max() < 0.65:
            x = r.uniform(-0.95, 0.95, 6)
        return x
    U0 = np.array([R.u_z_q(R.q_z_c(c)) for c in r.uniform(-PUD, PUD, (300, 6))]); U3 = np.array([R.u_z_q(R.q_z_c(T3())) for _ in range(300)])
    for nazwa, k in (("6kanalow", 6), ("5ramie", 5)):
        ch = list(range(6)) if k == 6 else [i for i in range(6) if R.perm[i] != 5]; F = cechy(U[:, ch])
        _, sv, Vt = np.linalg.svd(F, full_matrices=False); lev = lambda V: np.linalg.norm((cechy(V[:, ch]) @ Vt.T) / sv, axis=1)
        out[nazwa] = dict(cech=F.shape[1], smin_przez_sqrtN=float(sv[-1] / np.sqrt(N)), smax_przez_sqrtN=float(sv[0] / np.sqrt(N)), std_najgorszego_wspolczynnika_przy_sigma_1=float(1 / sv[-1]),
                          ols_std_pred_mm_T0_mediana=float(np.median(lev(U0))), ols_std_pred_mm_T3_mediana=float(np.median(lev(U3))), ols_std_pred_mm_T3_p95=float(np.percentile(lev(U3), 95)))
    return out  # std przewidywania OLS w mm przy σ = 1 mm na współrzędną (dźwignia √(φᵀ(FᵀF)⁻¹φ))


def k33(R, ile_poz=200, seed=3):
    out = {}; u0 = R.u_z_q(R.q_z_c(np.zeros(6))); J, H = pochodne(R, u0)
    q0 = R.q_z_c(np.zeros(6)); osie = R.osie(q0)[R.perm] * R.znak[:, None]; nJ = np.linalg.norm(J, axis=1); poz = {ch: k for k, ch in enumerate(R.kolejnosc())}
    bl_os = [float(np.linalg.norm(np.cross(J[i], H[i, i]) / nJ[i] ** 2 - osie[i])) for i in range(6) if nJ[i] > 1e-6]
    bl_H = []
    for i, j in itertools.permutations(range(6), 2):
        if poz[i] < poz[j]:
            bl_H.append(float(np.linalg.norm(H[i, j] - np.cross(osie[i], J[j]))))
    out["blad_wzoru_osi_max"] = max(bl_os); out["blad_wzoru_Hij_max_m"] = max(bl_H); out["blad_wzoru_Hii_max_m"] = float(max(np.linalg.norm(H[i, i] - np.cross(osie[i], J[i])) for i in range(6)))
    out["J_mm_na_rad_od_podstawy"] = [float(1e3 * nJ[i]) for i in R.kolejnosc()]
    akt, kol, przed, marg = regula(J, H); out["srodek"] = ocen_regule(R, akt, kol, przed); out["srodek"]["margines_min"] = min(marg.values())
    przed2 = regula(J * -1, H)[2]; out["znaki_odwrocone_te_same_decyzje"] = przed2 == przed  # wszystkie znaki naraz
    s = np.ones(6); s[[0, 2]] = -1; out["znaki_kanalow_0_2_odwrocone_te_same_decyzje"] = regula(J * s[:, None], H * (s[:, None] * s[None, :])[..., None])[2] == przed
    # „kto zmienia mój generator, jest przede mną”: symetria H_ij = H_ji, wpływ późniejszego przegubu na generator wcześniejszego
    b, l = R.kolejnosc()[0], R.kolejnosc()[2]; out["hebb_dJ_podstawy_po_lokciu_wzgl"] = float(np.linalg.norm(H[l, b]) / nJ[b]); out["hebb_dJ_lokcia_po_podstawie_wzgl"] = float(np.linalg.norm(H[b, l]) / nJ[l])
    for war in ("os", "norma"):
        r = np.random.default_rng(seed); ok, pary, zle, mm = 0, 0, 0, []
        for _ in range(ile_poz):
            u = R.u_z_q(R.q_z_c(r.uniform(-PUD, PUD, 6))); J, H = pochodne(R, u); akt, kol, przed, marg = regula(J, H, wariant=war); o = ocen_regule(R, akt, kol, przed)
            ok += o["dokladna"]; pary += o["pary"]; zle += o["pary"] - o["pary_dobre"]; mm.append(min(marg.values()))
        out["losowe_pozy" + ("" if war == "os" else "_norma")] = dict(poz=ile_poz, dokladna=ok, pary_zle=zle, pary=pary, margines_min=float(min(mm)), margines_p05=float(np.percentile(mm, 5)))
    return out


def kontrprzyklad_osie_przeciete():
    """Dwa przeguby o osiach przecinających się w 0: z (pierwszy), x (drugi); czubek na prostej ω1×ω2 = y. Obie hipotezy dają ten sam H12."""
    def rot(w, t):
        K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
    z, x, p0 = np.array([0, 0, 1.0]), np.array([1.0, 0, 0]), np.array([0, 0.2, 0])
    f = lambda q: rot(z, q[0]) @ rot(x, q[1]) @ p0; h = 1e-4; I = np.eye(2)
    J = np.array([(f(h * I[i]) - f(-h * I[i])) / (2 * h) for i in range(2)]); H = np.zeros((2, 2, 3))
    for i in range(2):
        for j in range(2):
            H[i, j] = (f(h * (I[i] + I[j])) - f(h * (I[i] - I[j])) - f(-h * (I[i] - I[j])) + f(-h * (I[i] + I[j]))) / (4 * h * h)
    w = [np.cross(J[i], H[i, i]) / (J[i] @ J[i]) for i in range(2)]
    return dict(H12=np.round(H[0, 1], 9).tolist(), kand_1_przed_2=np.round(np.cross(w[0], J[1]), 9).tolist(), kand_2_przed_1=np.round(np.cross(w[1], J[0]), 9).tolist())


def lockin(seeds=ZIARNA, poz=3, T=20.0, fs=50.0, sig=0.003, amp=0.02):
    """Drganie poleceń na symulowanym SO-ARM100 (dynamika MuJoCo z E27). Opóźnienie 0,4 s jako PRAWDZIWE opóźnienie transportowe (FIFO), bo E27 ma tylko przełączenie w obrębie interakcji."""
    F = np.array([0.5, 0.7, 1.1, 1.3, 1.7, 1.9]); KR = 0.002; n = int(T / KR); co = int(1 / (fs * KR)); t = np.arange(0, n, co) * KR; out = dict(czestotliwosci=F.tolist(), wyniki=[])

    def bieg(c, c0, war, nseed):
        m = c.m; d = mujoco.MjData(m); m.body_mass[:] = c._mass0; wz = np.ones(6)
        if war == "masa":
            m.body_mass[c.bid["Fixed_Jaw"]] += 0.3
        if war == "wzmocnienie":
            wz[c.kanal_lokcia] = 0.8
        cel = lambda x: _cel(c, x, wz); A = amp / c.half[c.perm]; opoz = int(0.4 / KR) if war == "opoznienie" else 0
        d.qpos[:6] = cel(c0); d.ctrl[:] = d.qpos[:6]
        for _ in range(500):
            mujoco.mj_step(m, d)
        hist = [cel(c0)] * opoz; E = []  # FIFO: polecenie dociera do serwa po `opoz` krokach
        for k in range(n):
            hist.append(cel(c0 + A * np.sin(2 * np.pi * F * k * KR))); d.ctrl[:] = hist.pop(0)
            mujoco.mj_step(m, d)
            if k % co == 0:
                E.append(c.znak * d.qpos[c.perm] + c.off)
        m.body_mass[:] = c._mass0; E = np.array(E); X = A * np.sin(2 * np.pi * F * t[:, None]); return E, X

    def demod(E, X):
        ez = np.exp(-2j * np.pi * F * t[:, None]); return ((E - E.mean(0)) * ez).mean(0) * 2, (X * ez).mean(0) * 2

    rr = np.random.default_rng(5)
    for seed in seeds:
        c = Cialo(seed)
        for p in range(poz):
            c0 = rr.uniform(-0.4, 0.4, 6); H = {}
            for war in ("brak", "wzmocnienie", "opoznienie", "masa"):
                E, X = bieg(c, c0, war, seed); Ye, Xe = demod(E, X); H[war] = (Ye, Xe, E, X)
            Y0, X0, E0, Xs = H["brak"]; H0 = Y0 / X0; w = 2 * np.pi * F; j = c.kanal_lokcia; z = {}
            z["opoznienie_wlasne_s"] = (-np.angle(H0) / w).tolist()
            Hd = H["opoznienie"][0] / H["opoznienie"][1]; z["opoznienie_bezwzgl_s"] = (-np.angle(Hd) / w).tolist(); z["opoznienie_roznica_s"] = (-np.angle(Hd / H0) / w).tolist()
            Hg = H["wzmocnienie"][0] / H["wzmocnienie"][1]; z["wzm_stosunek_lokiec"] = float(abs(Hg[j]) / abs(H0[j])); z["wzm_stosunek_inne_max_odchyl"] = float(np.delete(np.abs(np.abs(Hg) / np.abs(H0) - 1), j).max())
            Hm = H["masa"][0] / H["masa"][1]; z["masa_zmiana_modulu_wzgl"] = (np.abs(Hm) / np.abs(H0) - 1).tolist(); z["masa_zmiana_fazy_rad"] = np.angle(Hm / H0).tolist()
            ph = []  # Monte Carlo szumu enkodera na tym samym przebiegu
            for _ in range(200):
                ph.append(np.angle(demod(E0 + rr.normal(0, sig, E0.shape), Xs)[0] / Y0))
            z["faza_std_mc"] = np.std(ph, 0).tolist(); z["faza_std_wzor"] = (sig / (np.abs(Y0) * np.sqrt(len(t) / 2))).tolist(); z["amplituda_odp_rad"] = np.abs(Y0).tolist(); z["seed"] = seed
            out["wyniki"].append(z)
    W = out["wyniki"]; agg = lambda k: np.array([z[k] for z in W])
    out["podsumowanie"] = dict(
        opoznienie_wlasne_mediana_s=np.median(agg("opoznienie_wlasne_s"), 0).tolist(), opoznienie_roznica_mediana_s=np.median(agg("opoznienie_roznica_s"), 0).tolist(),
        opoznienie_roznica_min_s=agg("opoznienie_roznica_s").min(0).tolist(), opoznienie_bezwzgl_mediana_s=np.median(agg("opoznienie_bezwzgl_s"), 0).tolist(),
        wzm_stosunek_lokiec_mediana=float(np.median(agg("wzm_stosunek_lokiec"))), wzm_stosunek_lokiec_zakres=[float(agg("wzm_stosunek_lokiec").min()), float(agg("wzm_stosunek_lokiec").max())],
        masa_zmiana_modulu_mediana=np.median(agg("masa_zmiana_modulu_wzgl"), 0).tolist(), masa_zmiana_fazy_mediana=np.median(agg("masa_zmiana_fazy_rad"), 0).tolist(),
        faza_std_mc_mediana=np.median(agg("faza_std_mc"), 0).tolist(), faza_std_wzor_mediana=np.median(agg("faza_std_wzor"), 0).tolist(), amplituda_odp_mediana=np.median(agg("amplituda_odp_rad"), 0).tolist())
    return out


def _cel(c, x, wz):
    q = np.zeros(6); q[c.perm] = c.mid[c.perm] + c.znak * c.half[c.perm] * wz * np.clip(x, -1, 1); return q


def statystyka(n=400000, seed=4):
    r = np.random.default_rng(seed); out = {}
    e = (r.normal(size=n) + 1j * r.normal(size=n)) / np.sqrt(2); S = np.abs(e) ** 2  # E|ε|² = 1
    S3 = (r.normal(size=(n, 3)) ** 2).sum(1) / 3  # H4: |ε|²/(3σ²)
    for t in (3.0, np.log(20), np.log(100)):
        out[f"t={t:.2f}"] = dict(teoria_exp=float(np.exp(-t)), zespolony=float((S > t).mean()), zespolony_sigma2_na_skladowa=float((2 * S > t).mean()), rzeczywisty_3D=float((S3 > t).mean()))
    for k in (30,):  # wariancja z k sąsiadów (k·3 kwadratów) zamiast znanej
        v = r.chisquare(3 * k, n) / (3 * k); out[f"3D_wariancja_z_k{k}_P(S>3)"] = float(((r.normal(size=(n, 3)) ** 2).sum(1) / 3 / v > 3).mean())
    # CUSUM na (S−1) bez dryfu: odsetek fałszywych alarmów rośnie z horyzontem przy stałym progu
    m = 20000; S3t = (r.normal(size=(m, 400, 3)) ** 2).sum(2) / 3; G = np.zeros(m); pierwszy = np.full(m, 10**9)
    for k in range(400):
        G = np.maximum(0, G + S3t[:, k] - 1); pierwszy = np.where((G > 6) & (pierwszy > k), k, pierwszy)
    out["cusum_S-1_prog6_FA_do"] = {str(h): float((pierwszy < h).mean()) for h in (25, 100, 400)}
    return out


def czesc_A():
    W = {}
    R = [Rob(s) for s in ZIARNA]; R101 = Rob(so101=True)
    W["k31"] = {"SO-ARM100": [k31(r) for r in R[:3]], "SO-101": k31(R101)}; print("3.1", W["k31"]["SO-101"], flush=True)
    W["tt"] = {"SO-ARM100_s900": rzedy_tt(R[0]), "SO-101": rzedy_tt(R101)}; print("tt", W["tt"]["SO-101"]["niezgodne_z_lancuchem_a_rzad_le_4"], flush=True)
    W["uwarunkowanie"] = {"SO-ARM100": [uwarunkowanie(r) for r in R[:3]], "SO-101": uwarunkowanie(R101)}; print("uw", W["uwarunkowanie"]["SO-101"], flush=True)
    W["k33"] = {"SO-ARM100": [k33(r, 100) for r in R], "SO-101": k33(R101, 300)}; W["k33"]["kontrprzyklad_osie_przeciete"] = kontrprzyklad_osie_przeciete()
    k = W["k33"]["SO-ARM100"]; W["k33"]["podsumowanie_SO-ARM100"] = dict(srodek_dokladna=sum(x["srodek"]["dokladna"] for x in k), szczeka_odrzucona=sum(x["srodek"]["szczeka_odrzucona"] for x in k),
        losowe_dokladna=sum(x["losowe_pozy"]["dokladna"] for x in k), losowe_dokladna_norma=sum(x["losowe_pozy_norma"]["dokladna"] for x in k), margines_min_norma=min(x["losowe_pozy_norma"]["margines_min"] for x in k), losowe_poz=sum(x["losowe_pozy"]["poz"] for x in k), blad_osi_max=max(x["blad_wzoru_osi_max"] for x in k), blad_Hij_max=max(x["blad_wzoru_Hij_max_m"] for x in k),
        margines_min=min(x["losowe_pozy"]["margines_min"] for x in k)); print("3.3", W["k33"]["podsumowanie_SO-ARM100"], W["k33"]["SO-101"]["losowe_pozy"], flush=True)
    W["k35"] = statystyka(); print("3.5", W["k35"], flush=True)
    W["k34"] = lockin(); print("3.4", W["k34"]["podsumowanie"], flush=True)
    json.dump(W, open(OUT / "A.json", "w"), indent=1, default=float)


# ---------- część B: tanie próby H1 i H2 ----------
def dane(R, N, seed, szum=True):
    """Jak dzieciństwo E27.1 (1–2 kanały na ruch, pudełko ±0,5, bez dziury, warstwa bezpieczeństwa), ale statycznie: e = prawdziwe kąty celu."""
    r = np.random.default_rng([seed, 1]); k = klucz(R.c); cc = np.zeros(6); E, Y = [], []
    while len(E) < N:
        x = ruch(r, cc, r.integers(1, 3), PUD, k)
        if not R.c.bezpieczne(x):
            continue
        cc = x; q = R.q_z_c(x); E.append(R.u_z_q(q) + (r.normal(0, 0.003, 6) if szum else 0)); Y.append(R.tip(q) + (r.normal(0, 0.001, 3) if szum else 0))
    return np.array(E), np.array(Y)


def testy(R, seed, n=300):
    r = np.random.default_rng([seed, 2]); k = klucz(R.c); out = {}

    def poza():
        x = r.uniform(-0.95, 0.95, 6)
        while np.abs(x).max() < 0.65:
            x = r.uniform(-0.95, 0.95, 6)
        return x
    for nazwa, gen in (("T0", lambda: ruch(r, ruch(r, np.zeros(6), 6, PUD, k), r.integers(1, 3), PUD, k)), ("T3", poza)):
        E, Y, Yp, Ep = [], [], [], []
        while len(E) < n:
            x = gen()
            if not R.c.bezpieczne(x):
                continue
            q = R.q_z_c(x); E.append(R.u_z_q(q) + r.normal(0, 0.003, 6)); Yp.append(R.tip(q)); Y.append(Yp[-1] + r.normal(0, 0.001, 3)); Ep.append(R.u_z_q(q))
        out[nazwa] = (np.array(E), np.array(Y), np.array(Yp), np.array(Ep))
    return out


def jadro(A, B, rzad=1):
    D = A[:, None, :] - B[None]; return np.prod(1 + sum(np.cos(m * D) for m in range(1, rzad + 1)), -1)


def ridge_cv(E, Y, rzad=1, lams=np.logspace(-8, 2, 11), seed=0):
    """Model wieloliniowy p = W'·⊗φ(u) z karą ‖W'‖² = regresja jądrowa z jądrem Π(1 + cos Δu) (rzad=2: baza z cos 2u, sin 2u)."""
    K = jadro(E, E, rzad); f = np.random.default_rng(seed).permutation(len(E)) % 5; bl = []
    for lam in lams:
        e = 0
        for k in range(5):
            a, b = f != k, f == k; al = np.linalg.solve(K[np.ix_(a, a)] + lam * np.eye(a.sum()), Y[a]); e += ((K[np.ix_(b, a)] @ al - Y[b]) ** 2).sum()
        bl.append(e)
    lam = lams[int(np.argmin(bl))]; al = np.linalg.solve(K + lam * np.eye(len(E)), Y); return (lambda X: jadro(X, E, rzad) @ al), float(lam)


def kwadrat(E, Y, rzad=2):
    m = E.mean(0); D = E - m; kol = [np.ones(len(E))] + [D[:, i] for i in range(6)]; ind = []
    for st in range(2, rzad + 1):
        for c in itertools.combinations_with_replacement(range(6), st):
            kol.append(np.prod(D[:, list(c)], 1)); ind.append(c)
    B = np.linalg.lstsq(np.stack(kol, 1), Y, rcond=None)[0]; J = B[1:7]; H = np.zeros((6, 6, 3))
    for c, b in zip(ind, B[7:]):
        if len(c) == 2:
            i, j = c; H[i, j] += b * (2 if i == j else 1); H[j, i] = H[i, j]
    return J, H


def czesc_B():
    import modele as M
    W = {"roboty": []}
    for seed in ZIARNA:
        R = Rob(seed); T = testy(R, seed); w = {"seed": seed}
        bl = lambda P, nazwa, Yk=1: float(1e3 * np.linalg.norm(P - T[nazwa][Yk], axis=1).mean())
        for N in (300, 1000):
            E, Y = dane(R, N, seed); E0, Y0 = dane(R, N, seed, szum=False)
            for nazwa_m, (E_, Y_) in (("szum", (E, Y)), ("bez_szumu", (E0, Y0))):
                J, H = kwadrat(E_, Y_); akt, kol, przed, _ = regula(J, H); w[f"H2_kwadrat_N{N}_{nazwa_m}"] = ocen_regule(R, akt, kol, przed)
                J, H = kwadrat(E_, Y_, 3); akt, kol, przed, _ = regula(J, H); w[f"H2_szescian_N{N}_{nazwa_m}"] = ocen_regule(R, akt, kol, przed)
                akt, kol, przed, _ = regula(J, H, wariant="norma"); w[f"H2_szescian_norma_N{N}_{nazwa_m}"] = ocen_regule(R, akt, kol, przed)
            Es = E[np.random.default_rng(seed).permutation(N)]; J, H = kwadrat(Es, Y); akt, kol, przed, _ = regula(J, H); w[f"H2_pomieszane_N{N}"] = ocen_regule(R, akt, kol, przed)
            if N == 1000:
                f, lam = ridge_cv(E, Y); w["H1_ML"] = dict(lam=lam, **{t: bl(f(T[t][0]), t) for t in ("T0", "T3")}, **{t + "_vs_prawda": bl(f(T[t][0]), t, 2) for t in ("T0", "T3")})
                f2, lam2 = ridge_cv(E, Y, rzad=2); w["H1_ML_rzad2"] = dict(lam=lam2, **{t: bl(f2(T[t][0]), t) for t in ("T0", "T3")})
                W0 = np.linalg.lstsq(cechy(E0), Y0, rcond=None)[0]; w["H1_ML_bez_szumu_mm"] = {t: bl(cechy(T[t][3]) @ W0, t, 2) for t in ("T0", "T3")}  # OLS na danych bez szumu
                w["B0"] = {t: bl(np.array([R.tip(R.q_z_u(e)) for e in T[t][0]]), t) for t in ("T0", "T3")}
                m4 = M.M4(kol=R.kolejnosc(), bootstrap=1).fit(E, Y); w["M4"] = {t: bl(m4.pred(T[t][0])[0], t) for t in ("T0", "T3")}
                u0 = R.u_z_q(R.q_z_c(np.zeros(6))); g = lambda v: f(v[None])[0]  # pochodne z modelu wieloliniowego w środku pudełka
                Rg = type("G", (), {"tip": lambda s_, q: g(R.u_z_q(q)), "q_z_u": R.q_z_u})(); J, H = pochodne(Rg, u0, 1e-4, 1e-3); akt, kol, przed, _ = regula(J, H); w["H2_z_modelu_ML_N1000"] = ocen_regule(R, akt, kol, przed)
        print(seed, {k: (v if not isinstance(v, dict) or "dokladna" not in v else v["dokladna"]) for k, v in w.items()}, flush=True); W["roboty"].append(w)
    rb = W["roboty"]; med = lambda k, t: float(np.median([x[k][t] for x in rb]))
    W["podsumowanie"] = dict(H1={m: {t: med(m, t) for t in ("T0", "T3")} for m in ("H1_ML", "H1_ML_rzad2", "B0", "M4")},
                             H2={k: dict(dokladna=sum(x[k]["dokladna"] for x in rb), dokladna_ramie=sum(x[k]["dokladna_ramie"] for x in rb), pary_zle_ramie=sum(x[k]["pary_zle_ramie"] for x in rb), szczeka_odrzucona=sum(x[k]["szczeka_odrzucona"] for x in rb), pary_zle=sum(x[k]["pary"] - x[k]["pary_dobre"] for x in rb), zle_pary_stawy=sorted({tuple(p) for x in rb for p in x[k]["zle_pary_stawy"]})) for k in rb[0] if k.startswith("H2")})
    print(W["podsumowanie"]); json.dump(W, open(OUT / "B.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); a = sys.argv[1]
    if a == "A":
        czesc_A()
    elif a == "B":
        czesc_B()
    else:
        W = {k: json.load(open(OUT / f"{k}.json")) for k in ("A", "B")}; json.dump(W, open(OUT / "wynik.json", "w"), indent=1); print("zapisano", OUT / "wynik.json")
