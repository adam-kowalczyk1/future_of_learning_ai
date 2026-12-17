"""E25, część druga: czy ogólna przestrzeń ruchu ramienia i chwytaka w ogóle zawiera dziewięć czynności? Bez nauki: planista dostaje PRAWDZIWĄ fizykę (górna granica, nie wynik robota).
Ruch = tor końcówki przez K punktów; każdy punkt to 6 liczb (x, y, z, pochylenie, obrót nadgarstka, rozwarcie szczęk) = wszystkie 6 stawów ramienia.
Jeden planista i jeden koszt dla wszystkich zadań: średnia odległość 8 punktów przedmiotu od miejsc docelowych + 0,1 × odległość chwytaka od przedmiotu. Bez gotowych chwytów, pchnięć i ustawień osobno dla zadania.
  python scripts/E25_ruch.py bieg [--ziarna 0-7] [-P 5] [--kat logs/E25/ruch]"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import mujoco
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E25_swiaty as S  # noqa: E402

PP, HOME = S.PP, S.PP.HOME
SRODEK = np.array([0.0, -0.0975, 0.0])  # punkt między szczękami w układzie nieruchomej szczęki
K, T_SEG, N, ITER, ELITA = 6, 0.4, 1000, 14, 60  # punkty toru, sekundy na odcinek, próbki planisty
LO, HI = np.array([-0.07, -0.07, 0.004, -0.9, -2.7, 0.0]), np.array([0.07, 0.07, 0.15, 0.9, 2.7, 1.2])  # x, y względem przedmiotu; z nad stołem; kąty; szczęki
ROGI = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], float)
ZAD = {"walec": "walec", "piłka": "pilka", "butelka": "butelka", "przewrócenie": "wysoki", "do siebie": "box", "podniesienie": "box", "pokrętło": "pokretlo", "szuflada": "szuflada", "dwa klocki": "dwa klocki"}


def R_(q):
    o = np.zeros(9); mujoco.mju_quat2Mat(o, q); return o.reshape(3, 3)


def ik(w, p, q0):
    """Punkt (x, y, z, pochylenie, obrót, szczęki) → 6 stawów. Pochylenie: odchylenie chwytaka od pionu w płaszczyźnie ramienia."""
    m, d, q = w.m, w._ik, np.array(q0, float); q[4], q[5] = p[4], p[5]; jp, jr = np.zeros((3, m.nv)), np.zeros((3, m.nv)); r = np.hypot(p[0], p[1] + 0.0452)
    kier = np.array([p[0] / r * np.sin(p[3]), (p[1] + 0.0452) / r * np.sin(p[3]), -np.cos(p[3])])
    for _ in range(40):
        d.qpos[:6] = q; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
        X = d.xmat[w.jaw].reshape(3, 3); c = d.xpos[w.jaw] + X @ SRODEK; e, ea = p[:3] - c, np.cross(X @ np.array([0, -1.0, 0]), kier)
        if np.abs(e).max() < 5e-4 and np.abs(ea).max() < 0.02:
            break
        mujoco.mj_jac(m, d, jp, jr, c, w.jaw); J = np.vstack([jp[:, :4], 0.1 * jr[:, :4]])
        q[:4] = np.clip(q[:4] + np.clip(np.linalg.solve(J.T @ J + 1e-5 * np.eye(4), J.T @ np.r_[e, 0.1 * ea]), -0.3, 0.3), m.jnt_range[:4, 0], m.jnt_range[:4, 1])
    return q  # poza zasięgiem: najbliższe osiągalne ustawienie


def rogi(w, poz, M):
    return poz + (ROGI * w.k.half) @ M.T


def wykonaj(w, st, A, slad=None):
    """Cały ruch od pozycji spoczynkowej; na końcu 0,5 s bezruchu. → punkty przedmiotu, odległość chwytaka, przebieg."""
    w.reset(st); w.poczatek()
    cur, o = w.d.ctrl[:6].copy(), w.d.qpos[w.bq : w.bq + 3].copy(); n = int(T_SEG / w.m.opt.timestep)
    for a in np.clip(A, LO, HI):
        q = ik(w, np.r_[o[:2] + a[:2], a[2:]], cur)
        for i in range(n):
            t = (i + 1) / n; w.d.ctrl[:6] = cur + t * t * (3 - 2 * t) * (q - cur); mujoco.mj_step(w.m, w.d)
            if slad is not None and i % 10 == 9:
                slad.append(w.d.qpos.copy())
        cur = q
    mujoco.mj_step(w.m, w.d, 250)
    if slad is not None:
        slad.append(w.d.qpos.copy())
    b = w.d.qpos[w.bq : w.bq + 7]; c = w.d.xpos[w.jaw] + w.d.xmat[w.jaw].reshape(3, 3) @ SRODEK
    return rogi(w, b[:3], R_(b[3:])), float(np.linalg.norm(c - b[:3]))


def zadanie(nm, w, r):
    """Start i punkty docelowe przedmiotu. Tylko opis celu: gdzie mają się znaleźć jego rogi."""
    u, pi = r.uniform, np.pi
    st = np.array([u(-0.05, 0.05), u(-0.215, -0.185), u(-pi, pi)]); w.st2 = None
    if nm == "do siebie":
        st[1] = u(-0.235, -0.225)
    if nm == "szuflada":
        st = np.array([*S.SZAFKA, 0.0])
    if nm == "dwa klocki":
        a = u(0, pi); w.st2 = st[:2] + 0.065 * np.array([np.cos(a), np.sin(a)]) * (1 if u(0, 1) < 0.5 else -1)
    z = w.k.half[2]; poz, M = np.array([st[0], st[1], z]), None; c, s = np.cos(st[2]), np.sin(st[2]); M0 = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]); M = M0
    if nm in ("walec", "piłka", "butelka"):
        a = u(-pi, pi); poz = poz + 0.06 * np.array([np.cos(a), np.sin(a), 0])
    elif nm == "do siebie":
        poz = poz + [0, 0.06, 0]
    elif nm == "podniesienie":
        poz = poz + [0, 0, 0.06]
    elif nm == "pokrętło":
        k = np.radians(75) * r.choice([-1, 1]); M = np.array([[np.cos(k), -np.sin(k), 0], [np.sin(k), np.cos(k), 0], [0, 0, 1.0]]) @ M0
    elif nm == "szuflada":
        poz = poz + [-0.05, 0, 0]
    elif nm == "dwa klocki":
        poz = np.r_[w.st2, 3 * z]
    elif nm == "przewrócenie":  # leży na szerszym boku, obok miejsca, w którym stał
        h, zn = w.k.half, r.choice([-1, 1]); M = M0 @ np.array([[0, 0, zn], [0, 1.0, 0], [-zn, 0, 0]]); poz = np.array([*(st[:2] + zn * (h[2] + h[0]) * M0[:2, 0]), h[0]])
    return st, poz, M


def symetria(nm, X, C, poz, M, w):
    """Średnia odległość rogów; bryły obrotowe: liczy się środek i oś."""
    if nm == "piłka":
        return float(np.linalg.norm(X.mean(0) - poz))
    if nm in ("walec", "butelka"):
        g, d = X[1::2].mean(0), X[::2].mean(0); return float((np.linalg.norm(g - C[1::2].mean(0)) + np.linalg.norm(d - C[::2].mean(0))) / 2)
    Y = [C] + ([rogi(w, poz, M @ np.diag([-1.0, -1, 1]))] if nm in ("pokrętło", "przewrócenie", "podniesienie", "do siebie") else [])
    if nm == "dwa klocki":  # kostka: cztery równoważne obroty
        Y += [rogi(w, poz, M @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])) for c, s in ((0, 1), (-1, 0), (0, -1))]
    return min(float(np.linalg.norm(X - y, axis=1).mean()) for y in Y)


def jednostka(a):
    nm, seed, kat = a; f = Path(kat) / f"{nm.replace(' ', '_')}_{seed}.json"
    if f.exists():
        return f.name
    t0, r = time.time(), np.random.default_rng([272, list(ZAD).index(nm), seed]); w, _ = S.swiat(ZAD[nm], 1.0, 5)
    w.m.geom_conaffinity[mujoco.mj_name2id(w.m, mujoco.mjtObj.mjOBJ_GEOM, "stol")] = 4  # szczęki nie przenikają przez stół
    st, poz, M = zadanie(nm, w, r); C = rogi(w, poz, M)

    def poczatek():
        if w.st2 is not None:
            j = w.m.jnt_qposadr[mujoco.mj_name2id(w.m, mujoco.mjtObj.mjOBJ_JOINT, "klocek2")]; w.d.qpos[j : j + 7] = [*w.st2, 0.015, 1, 0, 0, 0]; mujoco.mj_forward(w.m, w.d)
    w.poczatek = poczatek

    def koszt(A):
        X, g = wykonaj(w, st, A); return 1e3 * (symetria(nm, X, C, poz, M, w) + 0.1 * g)
    J0 = 1e3 * symetria(nm, rogi(w, np.array([st[0], st[1], w.k.half[2]]), np.array([[np.cos(st[2]), -np.sin(st[2]), 0], [np.sin(st[2]), np.cos(st[2]), 0], [0, 0, 1.0]])), C, poz, M, w)
    A = r.uniform(LO, HI, (5 * N, K, 6)); J = np.array([koszt(q) for q in A]); los = float(J.min()); H = []
    for i in range(ITER):
        e = np.argsort(J)[:ELITA]; A, J = A[e], J[e]; H.append(float(J[0]))
        B = A[r.integers(ELITA, size=N - ELITA)].copy(); ma = r.random((N - ELITA, K, 1)) < 0.5  # część punktów toru bez zmian
        B = np.clip(B + ma * r.normal(size=B.shape) * (HI - LO) * 0.22 * 0.85 ** i, LO, HI); A, J = np.concatenate([A, B]), np.concatenate([J, [koszt(q) for q in B]])
    b = A[int(np.argmin(J))]; slad = []; X, _ = wykonaj(w, st, b, slad); bl = 1e3 * symetria(nm, X, C, poz, M, w)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dict(zadanie=nm, seed=seed, blad_na_starcie_mm=J0, blad_mm=bl, sukces=bl < 15, najlepszy_losowy_koszt=los, koszt_w_rundach=H, st=st.tolist(), st2=None if w.st2 is None else w.st2.tolist(), cel=C.tolist(), akcja=b.tolist(), czas_s=time.time() - t0, slad=np.round(slad, 4).tolist())))
    return f"{f.name}: błąd {J0:.0f} → {bl:.1f} mm, {time.time() - t0:.0f} s"


def losowe(a):
    """Co się dzieje, gdy robot porusza się na oślep w ogólnej przestrzeni ruchu (tory losowe wokół przedmiotu)? → [przesunięcie mm, uniesienie mm, przechył °] na końcu."""
    co, nr, n = a; w, _ = S.swiat(co, 1.0, 5); w.st2 = None; w.poczatek = lambda: None; r = np.random.default_rng([273, list(S.BRYLY).index(co) if co in S.BRYLY else 99, nr]); o = []
    w.m.geom_conaffinity[mujoco.mj_name2id(w.m, mujoco.mjtObj.mjOBJ_GEOM, "stol")] = 4
    for _ in range(n):
        st = np.array([r.uniform(-0.05, 0.05), r.uniform(-0.215, -0.185), r.uniform(-np.pi, np.pi)]); wykonaj(w, st, r.uniform(LO, HI, (K, 6))); b = w.d.qpos[w.bq : w.bq + 3]
        o.append([1e3 * np.hypot(*(b[:2] - st[:2])), 1e3 * (b[2] - w.k.half[2]), w.przechyl()])
    return co, o


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("co", choices=["bieg", "losowe"]); ap.add_argument("--ziarna", default="0-7"); ap.add_argument("--kat", default="logs/E25/ruch"); ap.add_argument("--zad"); ap.add_argument("-P", type=int, default=5)
    a = ap.parse_args(); z0, z1 = map(int, a.ziarna.split("-")); L = [(z, s, a.kat) for s in range(z0, z1 + 1) for z in (a.zad.split(",") if a.zad else ZAD)]; t0 = time.time()
    if a.co == "losowe":
        with Pool(min(a.P, 5)) as p:
            W = {}
            for co, o in p.imap_unordered(losowe, [(co, j, 1000) for co in ("box", "wysoki") for j in range(10)]):
                W.setdefault(co, []).extend(o)
        Path(a.kat).mkdir(parents=True, exist_ok=True)
        for co, o in W.items():
            q = np.array(o); W[co] = dict(n=len(q), poruszony_5mm=float(np.mean(q[:, 0] > 5)), uniesiony_20mm=float(np.mean(q[:, 1] > 20)), przewrocony=float(np.mean(q[:, 2] > 60)), dane=q.round(1).tolist()); print(co, {k: v for k, v in W[co].items() if k != "dane"})
        (Path(a.kat) / "losowe.json").write_text(json.dumps(W)); sys.exit()
    with Pool(min(a.P, 5)) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, L), 1):
            print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {f}", flush=True)
